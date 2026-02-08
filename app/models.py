from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Enum, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone, timedelta
import enum

from app.database import Base

HELSINKI_TZ = timezone(timedelta(hours=2))

class UserRole(enum.Enum):
    PLAYER = "player"
    ADMIN = "admin"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    sessions = relationship("ChatSession", back_populates="user")
    role = Column(Enum(UserRole), default=UserRole.PLAYER)
    license_exam = relationship("LicenseExam", back_populates="user", uselist=False)
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"

class GamePhase(enum.Enum):
    NOTSTARTED = "not_started"
    RECEPTIONIST = "receptionist"
    ARCHIVER = "archiver"
    DIAGNOSIS = "diagnosis"
    LICENSE_TEST = "license_test"
    ENDING = "ending"

class GameState(Base):
    __tablename__ = "game_state"

    id = Column(Integer, primary_key=True, index=True)
    current_phase = Column(Enum(GamePhase), default=GamePhase.RECEPTIONIST)
    end_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_login_allowed = Column(Boolean, default=False)
    is_registration_allowed = Column(Boolean, default=False)

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    phase = Column(Enum(GamePhase))
    title = Column(String, default="New Chat")   # For UI listing
    created_at = Column(DateTime, default=datetime.utcnow)
    active = Column(Boolean, default=True)

    user = relationship("User", back_populates="sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"))
    sender = Column(String)  # 'user' or 'ai'
    content = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

    session = relationship("ChatSession", back_populates="messages")

class LicenseExam(Base):
    __tablename__ = "license_exam"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    correct_count = Column(Integer, default=0)
    current_question = Column(Text, nullable=True)
    question_issued_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.now(HELSINKI_TZ))
    updated_at = Column(DateTime(timezone=True), default=datetime.now(HELSINKI_TZ), onupdate=datetime.now(HELSINKI_TZ))

    user = relationship("User", back_populates="license_exam")
