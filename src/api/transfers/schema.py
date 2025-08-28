"""
Pydantic schemas for transfers
"""
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class TransferCreate(BaseModel):
    parcel_id: str
    buyer_id: str
    seller_id: str
    documents: List[str]  # List of document IDs

class TransferResponse(BaseModel):
    id: str
    parcel_id: str
    buyer_id: str
    seller_id: str
    status: str
    documents: List[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class TransferStatusUpdate(BaseModel):
    status: str
    notes: Optional[str] = None