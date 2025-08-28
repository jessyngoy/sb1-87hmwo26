"""
Configuration management for Cadastre API
"""
from typing import Optional
import os
from pathlib import Path

class Settings:
    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Cadastre API - MVP"
    PROJECT_VERSION: str = "0.1.0"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str = "sqlite:///./cadastre.db"
    
    # File Storage (simulating S3)
    UPLOAD_DIR: Path = Path("uploads")
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # CORS
    BACKEND_CORS_ORIGINS: list = ["*"]
    
    def __init__(self):
        self.UPLOAD_DIR.mkdir(exist_ok=True)
        (self.UPLOAD_DIR / "documents").mkdir(exist_ok=True)

settings = Settings()