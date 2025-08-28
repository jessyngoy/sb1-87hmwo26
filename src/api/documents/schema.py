"""
Pydantic schemas for documents
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime

class DocumentUploadResponse(BaseModel):
    id: str
    hash_sha256: str
    filename: str
    doc_type: str
    uploaded_at: datetime

class DocumentVerificationResult(BaseModel):
    status: str  # VALID, MODIFIED, SIGNATURE_INVALID
    details: Dict[str, Any]

class DocumentResponse(BaseModel):
    id: str
    parcel_id: Optional[str]
    doc_type: str
    filename: str
    uploaded_at: datetime
    hash_sha256: str
    timestamped: bool
    
    class Config:
        from_attributes = True