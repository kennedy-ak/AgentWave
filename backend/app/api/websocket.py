"""WebSocket endpoint for real-time dashboard updates."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from typing import Dict, Set
import json
import logging

from app.core.security import decode_access_token

logger = logging.getLogger(__name__)
router = APIRouter()

# Store active WebSocket connections by conversation ID
# In production, use Redis for multi-server support
active_connections: Dict[str, Set[WebSocket]] = {}
# Store connections by user for targeted notifications
user_connections: Dict[str, Set[WebSocket]] = {}


@router.websocket("/conversations")
async def conversation_websocket(
    websocket: WebSocket,
    token: str = Query(...),
    conversation_id: str = Query(None)
):
    """
    WebSocket endpoint for real-time conversation updates.

    Query params:
    - token: JWT access token
    - conversation_id: Optional specific conversation to subscribe to
    """
    # Verify token
    payload = decode_access_token(token)
    if not payload:
        await websocket.close(code=1008, reason="Invalid token")
        return

    user_id = payload.get("sub")
    if not user_id:
        await websocket.close(code=1008, reason="Invalid token")
        return

    # Accept connection
    await websocket.accept()

    # Store connection
    if user_id not in user_connections:
        user_connections[user_id] = set()
    user_connections[user_id].add(websocket)

    # Subscribe to conversation if specified
    if conversation_id:
        if conversation_id not in active_connections:
            active_connections[conversation_id] = set()
        active_connections[conversation_id].add(websocket)
        logger.info(f"User {user_id} subscribed to conversation {conversation_id}")

    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            message = json.loads(data)

            # Handle different message types
            if message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
            elif message.get("type") == "subscribe":
                # Subscribe to a new conversation
                conv_id = message.get("conversation_id")
                if conv_id:
                    if conv_id not in active_connections:
                        active_connections[conv_id] = set()
                    active_connections[conv_id].add(websocket)

    except WebSocketDisconnect:
        # Clean up connections
        if user_id in user_connections:
            user_connections[user_id].discard(websocket)
            if not user_connections[user_id]:
                del user_connections[user_id]

        # Remove from conversation subscriptions
        if conversation_id and conversation_id in active_connections:
            active_connections[conversation_id].discard(websocket)
            if not active_connections[conversation_id]:
                del active_connections[conversation_id]

        logger.info(f"User {user_id} disconnected")

    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close()


async def broadcast_to_conversation(conversation_id: str, message: dict):
    """Broadcast a message to all subscribers of a conversation."""
    if conversation_id in active_connections:
        dead_connections = set()
        for connection in active_connections[conversation_id]:
            try:
                await connection.send_text(json.dumps(message))
            except Exception:
                dead_connections.add(connection)

        # Clean up dead connections
        for conn in dead_connections:
            active_connections[conversation_id].discard(conn)


async def broadcast_to_user(user_id: str, message: dict):
    """Send a message to all connections for a specific user."""
    if user_id in user_connections:
        dead_connections = set()
        for connection in user_connections[user_id]:
            try:
                await connection.send_text(json.dumps(message))
            except Exception:
                dead_connections.add(connection)

        # Clean up dead connections
        for conn in dead_connections:
            user_connections[user_id].discard(conn)


async def broadcast_new_message(conversation_id: str, message_data: dict):
    """Broadcast a new message to conversation subscribers."""
    await broadcast_to_conversation(conversation_id, {
        "type": "new_message",
        "conversation_id": conversation_id,
        "data": message_data
    })


async def broadcast_conversation_update(conversation_id: str, conversation_data: dict):
    """Broadcast a conversation update."""
    await broadcast_to_conversation(conversation_id, {
        "type": "conversation_updated",
        "conversation_id": conversation_id,
        "data": conversation_data
    })
