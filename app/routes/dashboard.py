from fastapi import APIRouter, Request, Depends, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User, GameState, GamePhase, UserRole
from datetime import datetime, timezone, timedelta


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

@router.get("/project", response_class=HTMLResponse)
async def project(request: Request, db: Session = Depends(get_db)):
    """Render the projected page."""
    user = get_current_user(request, db)
    
    if not user:
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    
    if user.role is not UserRole.ADMIN:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    
    state = db.query(GameState).first()
    phase = state.current_phase if state else GamePhase.RECEPTIONIST
    HELSINKI_TZ = timezone(timedelta(hours=2))
    if state and state.end_at:
    # make aware in Helsinki time if naive
        if state.end_at.tzinfo is None:
            end_at = state.end_at.replace(tzinfo=HELSINKI_TZ)
        else:
            end_at = state.end_at.astimezone(HELSINKI_TZ)
    else:
        end_at = datetime.now(HELSINKI_TZ) + timedelta(minutes=15)

    remaining_seconds = int((end_at - datetime.now(HELSINKI_TZ)).total_seconds())
    phase_images = {
        GamePhase.RECEPTIONIST: "/static/phase1project.png",
        GamePhase.ARCHIVER: "/static/phase2project.png",
        GamePhase.DIAGNOSIS: "/static/phase3project.png",
    }

    avatar_image = phase_images.get(phase, "/static/phase1project.png")

    template_name = "admin_project.html"
    return templates.TemplateResponse(template_name, {"request": request, "user": user, "avatar_image": avatar_image, "remaining_seconds": remaining_seconds})

@router.get("/control", response_class=HTMLResponse)
async def project(request: Request, db: Session = Depends(get_db)):
    """Render the Control page."""
    user = get_current_user(request, db)
    
    if not user:
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    
    if user.role is not UserRole.ADMIN:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    

    template_name = "admin_control.html"
    return templates.TemplateResponse(template_name, {"request": request, "user": user})
