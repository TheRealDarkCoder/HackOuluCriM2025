from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ChatSession, GameState, GamePhase, ChatMessage, UserRole
from app.dependencies import get_current_user, require_admin
import random

router = APIRouter(prefix="/session")

@router.get("/")
async def list_sessions(db: Session = Depends(get_db), user=Depends(get_current_user)):
    state = db.query(GameState).first()
    phase = state.current_phase if state else GamePhase.RECEPTIONIST
    sessions = db.query(ChatSession).filter_by(user_id=user.id, phase=phase).all()
    if not sessions:
        state = db.query(GameState).first()
        phase = state.current_phase if state else GamePhase.RECEPTIONIST
        title = f"Session #{random.randint(10000,99999)}"
        session = ChatSession(user_id=user.id, phase=phase, title=title)
        db.add(session)
        db.commit()
        db.refresh(session)
    sessions = db.query(ChatSession).filter_by(user_id=user.id, phase=phase).all()
    return [{"id": s.id, "title": s.title, "created_at": s.created_at} for s in sessions]

@router.post("/new")
async def new_session(db: Session = Depends(get_db), user=Depends(get_current_user)):
    state = db.query(GameState).first()
    phase = state.current_phase if state else GamePhase.RECEPTIONIST
    title = f"Session #{random.randint(10000,99999)}"
    session = ChatSession(user_id=user.id, phase=phase, title=title)
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"session_id": session.id}

@router.get("/history/{session_id}")
async def get_chat_history(session_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    # Ensure session belongs to current user
    session = db.query(ChatSession).filter_by(id=session_id, user_id=user.id).first()
    print(session)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found or access denied.")
    
    # Fetch messages for this session, ordered by creation time
    messages = (
        db.query(ChatMessage)
        .filter_by(session_id=session.id)
        .order_by(ChatMessage.timestamp.asc())
        .all()
    )

    # Format as JSON-friendly list
    return {
        "messages": [
            {"role": msg.sender, "content": msg.content}
            for msg in messages
        ]
    }

@router.get("/latest")
async def get_latest_chats(db: Session = Depends(get_db), user=Depends(require_admin)):
    # Get latest 10 messages across all sessions, ordered by timestamp
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.sender != 'ai')
        .order_by(ChatMessage.timestamp.desc())
        .limit(15)
        .all()
    )
    
    # Reverse to show oldest first (chronological order)
    messages.reverse()
    
    # Format response
    return {
        "messages": [
            {
                "session_id": msg.session_id,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat(),
            }
            for msg in messages
        ]
    }
