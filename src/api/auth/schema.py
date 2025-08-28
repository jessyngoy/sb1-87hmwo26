"""
Pydantic schemas for authentication
"""
from pydantic import BaseModel
from typing import Optional

class TokenRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserCreate(BaseModel):
    username: str
    password: str
    fullname: Optional[str] = None
    email: Optional[str] = None
    role: str = "citizen"
    phone: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    username: str
    fullname: Optional[str]
    role: str
    
    class Config:
        from_attributes = True