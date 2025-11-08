from fastapi import Request, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.models import User, UserRole
from app.security import decode_access_token

def get_current_user(
    request: Request, 
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Get the current authenticated user from the request cookies."""
    token = request.cookies.get("access_token")
    
    if not token:
        return None
    
    email = decode_access_token(token)
    if email is None:
        return None
    
    user = db.query(User).filter(User.email == email).first()
    return user

def require_auth(
    request: Request,
    db: Session = Depends(get_db)
) -> User:
    """Require authentication, raise exception if not authenticated."""
    user = get_current_user(request, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    return user

def require_admin(
    request: Request,
    db: Session = Depends(get_db)
) -> User:
    """Require admin, raise exception if not authenticated."""
    user = get_current_user(request, db)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    return user