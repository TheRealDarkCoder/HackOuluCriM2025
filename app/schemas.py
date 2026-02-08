from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str
    confirm_password: Optional[str] = None

class UserLogin(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class GameStateUpdate(BaseModel):
    current_phase: str
    is_login_allowed: bool
    is_registration_allowed: bool
    end_at: Optional[datetime] = None

class GameStateResponse(BaseModel):
    id: int
    current_phase: str
    end_at: Optional[datetime]
    updated_at: datetime
    is_login_allowed: bool
    is_registration_allowed: bool

    class Config:
        from_attributes = True
