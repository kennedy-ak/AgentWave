"""Authentication API endpoints."""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.core.config import settings
from app.core.security import verify_password, create_access_token, get_password_hash
from app.models.models import User, Business
from app.schemas.schemas import Token, UserCreate, UserResponse, BusinessResponse
from app.api.dependencies import get_current_user, get_current_business

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    Login endpoint for users.

    Uses OAuth2 password flow - send form data with:
    - username: user email
    - password: user password
    """
    # Find user by email
    result = await db.execute(
        select(User).where(User.email == form_data.username)
    )
    user = result.scalar_one_or_none()

    # Verify user exists and password is correct
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if user and business are active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    business_result = await db.execute(
        select(Business).where(Business.id == user.business_id)
    )
    business = business_result.scalar_one_or_none()

    if not business or not business.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Business account is inactive"
        )

    # Update last login
    user.last_login = datetime.utcnow()
    await db.commit()

    # Create access token
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email},
        expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user)
):
    """Get current user information."""
    return current_user


@router.get("/me/business", response_model=BusinessResponse)
async def get_my_business(
    current_business: Business = Depends(get_current_business)
):
    """Get current user's business information."""
    return current_business


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user and business.
    This is a simplified endpoint for MVP - in production, you'd want
    email verification and business approval flows.
    """
    # Check if email already exists
    result = await db.execute(
        select(User).where(User.email == user_data.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create business if not provided
    if not user_data.business_id:
        business = Business(
            name=f"{user_data.name}'s Business",
            whatsapp_number=""  # Will be configured later
        )
        db.add(business)
        await db.flush()
        business_id = business.id
    else:
        business_id = user_data.business_id

    # Create user - force admin role for first user (business creator), agent for others
    # Never allow user-supplied role during registration
    assigned_role = "admin" if not user_data.business_id else "agent"

    user = User(
        email=user_data.email,
        hashed_password=get_password_hash(user_data.password),
        name=user_data.name,
        role=assigned_role,
        business_id=business_id
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user
