from fastapi import APIRouter, Request, Form, Depends, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from datetime import timedelta

from app.database import get_db
from app.dependencies import get_current_user
from app.services.user_service import UserService
from app.schemas import UserCreate
from app.security import create_access_token
from app.config import settings
from app.models import GameState, GamePhase

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def get_index(request: Request, db: Session = Depends(get_db)):
    """Render the login/register page."""
    user = get_current_user(request, db)
    
    if user:
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    
    return templates.TemplateResponse(request=request, name="index.html")

@router.post("/register")
async def register(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    state = db.query(GameState).first()
    phase = state.current_phase if state else GamePhase.NOTSTARTED
    if(phase == GamePhase.NOTSTARTED):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "message": "ERROR: Registration is not allowed at this phase."
            }
        )
    """Handle user registration."""
    # Validate passwords match
    if password != confirm_password:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "message": "ERROR: ACCESS_CODE mismatch. Please ensure both codes match."
            }
        )
    
    # Check if user already exists
    if UserService.user_exists(db, email):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "message": "ERROR: User with this EMAIL_ID already exists in the system."
            }
        )
    
    try:
        # Create new user
        user_data = UserCreate(
            email=email,
            password=password,
            confirm_password=confirm_password
        )
        new_user = UserService.create_user(db, user_data)
        
        # Create access token
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": new_user.email},
            expires_delta=access_token_expires
        )
        
        response = JSONResponse(
            content={
                "success": True,
                "message": "Registration successful! Access granted.",
                "redirect": "/dashboard"
            }
        )
        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            max_age=settings.access_token_expire_minutes * 60,
            samesite="lax"
        )
        
        return response
        
    except Exception as e:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "success": False,
                "message": "ERROR: System failure. Please try again."
            }
        )

@router.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    state = db.query(GameState).first()
    phase = state.current_phase if state else GamePhase.NOTSTARTED
    if(phase == GamePhase.NOTSTARTED and email not in ["admin@hackoulu.fi", "player@hackoulu.fi"]):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "success": False,
                "message": "ERROR: Login is not allowed at this phase."
            }
        )
    """Handle user login."""
    # Authenticate user
    user = UserService.authenticate_user(db, email, password)
    
    if not user:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "success": False,
                "message": "ERROR: Invalid EMAIL_ID or ACCESS_CODE. Access denied."
            }
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=access_token_expires
    )
    
    response = JSONResponse(
        content={
            "success": True,
            "message": "Authentication successful! Access granted.",
            "redirect": "/dashboard"
        }
    )
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=settings.access_token_expire_minutes * 60,
        samesite="lax"
    )
    
    return response

@router.get("/logout")
async def logout(request: Request):
    """Handle user logout."""
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(key="access_token")
    return response