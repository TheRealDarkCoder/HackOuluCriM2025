from fastapi import APIRouter, Request, Depends, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User, GameState, GamePhase

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    """Render the dashboard page (protected route)."""
    user = get_current_user(request, db)
    
    if not user:
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    
    state = db.query(GameState).first()
    phase = state.current_phase if state else GamePhase.RECEPTIONIST

    # Render phase-specific dashboard
    template_name = f"dashboard_{phase.value}.html"
    return templates.TemplateResponse(template_name, {"request": request, "user": user, "phase": phase.value})
