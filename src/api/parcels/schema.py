"""
Pydantic schemas for parcels
"""
from pydantic import BaseModel
from typing import Optional, Any, Dict, List
from datetime import datetime

class ParcelBase(BaseModel):
    cadastre_ref: Optional[str] = None
    owner_id: Optional[str] = None
    area_m2: Optional[float] = None
    use_type: Optional[str] = None
    status: Optional[str] = "draft"

class ParcelCreate(ParcelBase):
    geom: Optional[Dict[str, Any]] = None  # GeoJSON

class ParcelUpdate(ParcelBase):
    pass

class ParcelGeometry(BaseModel):
    type: str
    coordinates: List[Any]

class ParcelResponse(ParcelBase):
    id: str
    created_at: datetime
    geom: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True

class ParcelDetailResponse(ParcelResponse):
    owner: Optional[Dict[str, Any]] = None
    ownership_history: List[Dict[str, Any]] = []
    documents: List[Dict[str, Any]] = []

class ParcelSearchResponse(BaseModel):
    parcels: List[ParcelResponse]
    total: int
    page: int
    per_page: int