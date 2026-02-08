from fastapi import APIRouter, Depends, Request, HTTPException, status
from fastapi.responses import JSONResponse
from datetime import datetime
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ChatSession, ChatMessage, GameState, GamePhase
from app.dependencies import get_current_user
from app.services import ai_receptionist, ai_archiver, ai_diagnosis, ai_license
from app.limiter import limiter
from slowapi.errors import RateLimitExceeded
from app.schemas import GameStateResponse, GameStateUpdate
from app.dependencies import require_admin

router = APIRouter()

@router.post("/chat/{session_id}")
@limiter.limit("10/minute")  # 5 messages per minute per user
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

@router.post("/license-exam/chat")
@limiter.limit("15/minute")
async def chat_license_exam(
    request: Request,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    """
    Direct chat endpoint for the License Exam phase.
    No chat sessions required.
    """
    data = await request.json()

    # Use your LicenseExam logic directly
    ai_response = await ai_license.handle_message(data, user, db)

    # return AI response directly for frontend
    return {"response": ai_response}

@router.get("/game-state", response_model=GameStateResponse)
async def get_game_state(
    db: Session = Depends(get_db),
    user=Depends(require_admin)
):
    """Get current game state"""
    state = db.query(GameState).first()

    if not state:
        # Create default state if none exists
        state = GameState(
            current_phase=GamePhase.NOTSTARTED,
            end_at=None
        )
        db.add(state)
        db.commit()
        db.refresh(state)

    return {
        "id": state.id,
        "current_phase": state.current_phase.value,
        "end_at": state.end_at,
        "updated_at": state.updated_at,
        "is_login_allowed": state.is_login_allowed,
        "is_registration_allowed": state.is_registration_allowed
    }


@router.put("/game-state", response_model=GameStateResponse)
async def update_game_state(
    state_update: GameStateUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_admin)
):
    """Update game state (admin only)"""
    state = db.query(GameState).first()

    if not state:
        state = GameState()
        db.add(state)

    # Validate phase
    try:
        phase_value = state_update.current_phase.upper()
        new_phase = GamePhase[phase_value]
    except KeyError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid phase: {state_update.current_phase}"
        )

    state.current_phase = new_phase
    state.end_at = state_update.end_at
    state.updated_at = datetime.utcnow()
    state.is_login_allowed = state_update.is_login_allowed
    state.is_registration_allowed = state_update.is_registration_allowed

    db.commit()
    db.refresh(state)

    return {
        "id": state.id,
        "current_phase": state.current_phase.value,
        "end_at": state.end_at,
        "updated_at": state.updated_at,
        "is_login_allowed": state.is_login_allowed,
        "is_registration_allowed": state.is_registration_allowed
    }


@router.post("/game-state/reset")
async def reset_game_state(
    db: Session = Depends(get_db),
    user=Depends(require_admin)
):
    """Reset game to initial state (admin only)"""
    state = db.query(GameState).first()

    if not state:
        state = GameState()
        db.add(state)

    state.current_phase = GamePhase.NOTSTARTED
    state.end_at = None
    state.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(state)

    return {
        "message": "Game state reset successfully",
        "current_phase": state.current_phase.value,
        "end_at": state.end_at
    }


@router.get("/stats")
async def get_game_stats(
    db: Session = Depends(get_db),
    user=Depends(require_admin)
):
    """Get game statistics (admin only)"""
    from app.models import ChatSession, User

    state = db.query(GameState).first()
    total_users = db.query(User).count()
    total_sessions = db.query(ChatSession).count()
    active_sessions = db.query(ChatSession).filter(
        ChatSession.phase != GamePhase.ENDING
    ).count()

    return {
        "current_phase": state.current_phase.value if state else "not_started",
        "end_at": state.end_at if state else None,
        "total_users": total_users,
        "total_sessions": total_sessions,
        "active_sessions": active_sessions,
        "updated_at": state.updated_at if state else None
    }
