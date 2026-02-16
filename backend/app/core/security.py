"""Security utilities for authentication and password hashing."""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
import bcrypt
import base64
import hashlib
from app.core.config import settings


def get_password_hash(password: str) -> str:
    """Hash a password using bcrypt with proper handling of long passwords."""
    # bcrypt has a 72-byte limit, so we hash longer passwords first with SHA-256
    if len(password.encode('utf-8')) > 72:
        # Hash the password with SHA-256 first, then use bcrypt
        password_hash = hashlib.sha256(password.encode('utf-8')).hexdigest()
        password_bytes = password_hash.encode('utf-8')
    else:
        password_bytes = password.encode('utf-8')

    # Generate salt and hash
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    # Return as string
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash."""
    try:
        # Handle the same 72-byte limit during verification
        if len(plain_password.encode('utf-8')) > 72:
            password_hash = hashlib.sha256(plain_password.encode('utf-8')).hexdigest()
            password_bytes = password_hash.encode('utf-8')
        else:
            password_bytes = plain_password.encode('utf-8')

        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """Decode and verify a JWT access token."""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None
