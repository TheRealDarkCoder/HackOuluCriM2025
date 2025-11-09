from sqlalchemy.orm import Session
from typing import Optional

from app.models import User, UserRole
from app.schemas import UserCreate
from app.security import get_password_hash, verify_password
from app.config import settings
class UserService:
    """Service for user-related operations."""
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """Get a user by email."""
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """Create a new user."""
        hashed_password = get_password_hash(user_data.password)
        
        new_user = User(
            email=user_data.email,
            hashed_password=hashed_password
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        return new_user
    
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
        """Authenticate a user with email and password."""
        user = UserService.get_user_by_email(db, email)
        
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        return user
    
    @staticmethod
    def user_exists(db: Session, email: str) -> bool:
        """Check if a user with the given email exists."""
        return UserService.get_user_by_email(db, email) is not None
    
    @staticmethod
    def create_admin_if_not_exists(
        db: Session,
        admin_email: str = "admin@hackoulu.fi",
        admin_password: str = settings.admin_password
    ):
        """Create an admin user directly if it does not exist."""
        existing_user = db.query(User).filter(User.email == admin_email).first()
        if existing_user:
            return existing_user

        admin_user = User(
            email=admin_email,
            hashed_password=get_password_hash(admin_password),
            role=UserRole.ADMIN,
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        return admin_user

    @staticmethod
    def create_example_user_if_not_exists(db: Session, user_email: str = "player@hackoulu.fi", user_password: str = settings.user_password):
        """Create an example user if it does not exist."""
        if not UserService.user_exists(db, user_email):
            user_data = UserCreate(
                email=user_email,
                password=user_password
            )
            UserService.create_user(db, user_data) 