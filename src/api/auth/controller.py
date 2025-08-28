"""
Authentication API controller
"""
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ...core.db import get_db
from ...core.security import SecurityUtils
from ...core.config import settings
from .schema import TokenRequest, Token, UserCreate, UserResponse
from .service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/token", response_model=Token)
async def login_for_access_token(
    token_request: TokenRequest,
    db: Session = Depends(get_db)
):
    """
    OAuth2 compatible token endpoint - MVP uses password flow
    """
    user = AuthService.authenticate_user(db, token_request.username, token_request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = SecurityUtils.create_access_token(
        data={"sub": user.id, "username": user.username, "role": user.role},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/register", response_model=UserResponse)
async def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new user (for MVP development)
    """
    # Check if user already exists
    if AuthService.get_user_by_username(db, user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    user = AuthService.create_user(
        db=db,
        username=user_data.username,
        password=user_data.password,
        fullname=user_data.fullname,
        email=user_data.email,
        role=user_data.role,
        phone=user_data.phone
    )
    
    return UserResponse.from_orm(user)

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: dict = Depends(SecurityUtils.verify_token),
    db: Session = Depends(get_db)
):
    """
    Get current user information
    """
    user = AuthService.get_user_by_id(db, current_user["sub"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse.from_orm(user)