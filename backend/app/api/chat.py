"""
Chat API Routes
"""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func

from app.db.database import get_db
from app.models.models import Conversation, Message
from app.api.auth import get_current_active_user
from app.agents.master_agent import master_agent
from app.schemas.schemas import (
    SendMessageRequest, ChatResponse, ResponseBase,
    ChatMessageSchema, SessionListItem
)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: SendMessageRequest,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Send a chat message and get AI response"""

    # Get or create session
    session_id = request.session_id or str(uuid.uuid4())

    # Get or create conversation
    result = await db.execute(
        select(Conversation).where(Conversation.session_id == session_id)
    )
    conversation = result.scalar_one_or_none()

    if not conversation:
        conversation = Conversation(
            session_id=session_id,
            user_id=current_user.id,
            title=request.message[:30] + "..." if len(request.message) > 30 else request.message,
            message_count=0
        )
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)

    # Save user message
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
        message_type="text"
    )
    db.add(user_message)

    # Update conversation
    conversation.message_count += 1

    # Process with Master Agent
    agent_response = await master_agent.process_message(
        message=request.message,
        user_id=current_user.id,
        session_id=session_id,
        context=request.context
    )

    # Save AI response
    ai_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=agent_response.get("content", ""),
        message_type=agent_response.get("type", "text"),
        metadata={
            "suggested_actions": agent_response.get("suggested_actions", []),
            "intent": agent_response.get("intent"),
        }
    )
    db.add(ai_message)

    conversation.message_count += 1
    await db.commit()

    return ChatResponse(
        data={
            "message_id": f"msg_{ai_message.id}",
            "session_id": session_id,
            "type": agent_response.get("type", "text"),
            "content": agent_response.get("content", ""),
            "movies": agent_response.get("movies", []),
            "suggested_actions": agent_response.get("suggested_actions", []),
            "intent": agent_response.get("intent"),
            "created_at": ai_message.created_at.isoformat() if ai_message.created_at else None
        }
    )


@router.get("/sessions", response_model=ResponseBase)
async def get_sessions(
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get list of chat sessions"""
    result = await db.execute(
        select(Conversation)
        .where(Conversation.user_id == current_user.id)
        .order_by(desc(Conversation.updated_at))
    )
    conversations = result.scalars().all()

    sessions = []
    for conv in conversations:
        # Get last message
        msg_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == conv.id)
            .order_by(desc(Message.created_at))
            .limit(1)
        )
        last_msg = msg_result.scalar_one_or_none()

        sessions.append({
            "id": conv.session_id,
            "title": conv.title,
            "last_message": last_msg.content if last_msg else None,
            "last_message_time": last_msg.created_at.isoformat() if last_msg else None,
            "message_count": conv.message_count,
            "created_at": conv.created_at.isoformat() if conv.created_at else None
        })

    return ResponseBase(data={"sessions": sessions})


@router.get("/sessions/{session_id}/messages", response_model=ResponseBase)
async def get_session_messages(
    session_id: str,
    page: int = 1,
    page_size: int = 20,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get messages for a specific session"""
    result = await db.execute(
        select(Conversation).where(Conversation.session_id == session_id)
    )
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(status_code=404, detail="Session not found")

    # Get messages with pagination
    offset = (page - 1) * page_size
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation.id)
        .order_by(Message.created_at)
        .offset(offset)
        .limit(page_size)
    )
    messages = result.scalars().all()

    # Get total count
    count_result = await db.execute(
        select(func.count(Message.id)).where(Message.conversation_id == conversation.id)
    )
    total = count_result.scalar()

    message_list = []
    for msg in messages:
        message_list.append({
            "id": f"msg_{msg.id}",
            "role": msg.role,
            "content": msg.content,
            "type": msg.message_type,
            "metadata": msg.metadata,
            "created_at": msg.created_at.isoformat() if msg.created_at else None
        })

    return ResponseBase(
        data={"messages": message_list},
        pagination={
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    )


@router.delete("/sessions/{session_id}", response_model=ResponseBase)
async def delete_session(
    session_id: str,
    current_user = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a chat session"""
    result = await db.execute(
        select(Conversation).where(Conversation.session_id == session_id)
    )
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(status_code=404, detail="Session not found")

    await db.delete(conversation)
    await db.commit()

    return ResponseBase(message="Session deleted")


# WebSocket for real-time chat
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Process WebSocket message
            await websocket.send_text(f"Echo: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
