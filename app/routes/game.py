from fastapi import APIRouter, Depends, Request, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ChatSession, ChatMessage, GameState, GamePhase
from app.dependencies import get_current_user
from app.services import ai_receptionist, ai_archiver, ai_diagnosis, ai_license
from app.limiter import limiter
from slowapi.errors import RateLimitExceeded

router = APIRouter()

@router.post("/chat/{session_id}")
@limiter.limit("5/minute")  # 5 messages per minute per user
async def chat_with_ai(session_id: int, request: Request, db: Session = Depends(get_db), user=Depends(get_current_user)):
    data = await request.json()
    user_message = data.get("message")

    # Ensure session belongs to user
    session = db.query(ChatSession).filter_by(id=session_id, user_id=user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Log user message
    db.add(ChatMessage(session_id=session.id, sender="user", content=user_message))
    db.commit()

    # Route to AI depending on session.phase (not global)
    phase = session.phase

    if phase == GamePhase.RECEPTIONIST:
        ai_response = await ai_receptionist.handle_message(user_message, user, db, session.id)
    elif phase == GamePhase.ARCHIVER:
        ai_response = await ai_archiver.handle_message(user_message, user, db, session.id)
    elif phase == GamePhase.DIAGNOSIS:
        ai_response = await ai_diagnosis.handle_message(user_message, user, db, session.id)
    elif phase == GamePhase.LICENSE_TEST:
        ai_response = await ai_license.handle_message(user_message, user, db, session.id)
    else:
        ai_response = "Game over. Please wait for next phase."

    # Save AI response
    db.add(ChatMessage(session_id=session.id, sender="ai", content=ai_response))
    db.commit()

    return {"response": ai_response}
