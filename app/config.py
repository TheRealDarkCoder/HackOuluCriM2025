import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    database_url: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://user:password@localhost/hackoulu_db"
    )
    
    # Security
    secret_key: str = os.getenv(
        "SECRET_KEY", 
        "your-secret-key-change-in-production"
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24 hours
    
    class Config:
        env_file = ".env"

settings = Settings()