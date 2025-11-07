from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ChatSession, GameState, GamePhase
from app.dependencies import get_current_user

router = APIRouter(prefix="/session")

@router.get("/")
async def list_sessions(db: Session = Depends(get_db), user=Depends(get_current_user)):
    state = db.query(GameState).first()
    phase = state.current_phase if state else GamePhase.RECEPTIONIST
    sessions = db.query(ChatSession).filter_by(user_id=user.id, phase=phase).all()
    if not sessions:
        state = db.query(GameState).first()
        phase = state.current_phase if state else GamePhase.RECEPTIONIST
        session = ChatSession(user_id=user.id, phase=phase)
        db.add(session)
        db.commit()
        db.refresh(session)
    sessions = db.query(ChatSession).filter_by(user_id=user.id, phase=phase).all()
    return [{"id": s.id, "title": s.title, "created_at": s.created_at} for s in sessions]

@router.post("/new")
async def new_session(db: Session = Depends(get_db), user=Depends(get_current_user)):
    state = db.query(GameState).first()
    phase = state.current_phase if state else GamePhase.RECEPTIONIST
    session = ChatSession(user_id=user.id, phase=phase)
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"session_id": session.id}