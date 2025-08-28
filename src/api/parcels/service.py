"""
Parcel service layer
"""
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime

from ...models import Parcel, ParcelGeometry, User, Document, OwnershipHistory
from ...core.security import SecurityUtils

class ParcelService:
    @staticmethod
    def create_parcel(
        db: Session, 
        parcel_data: dict, 
        geom_data: Optional[Dict[str, Any]] = None,
        user_id: str = None
    ) -> Parcel:
        # Generate cadastre_ref if not provided
        if not parcel_data.get("cadastre_ref"):
            year = datetime.now().year
            # Simple sequential numbering - in production, use proper cadastre reference system
            count = db.query(Parcel).count()
            parcel_data["cadastre_ref"] = f"LUA-{year}-{count+1:06d}"
        
        parcel = Parcel(**parcel_data)
        db.add(parcel)
        db.flush()  # Get the parcel ID
        
        # Add geometry if provided
        if geom_data:
            geometry = ParcelGeometry(
                parcel_id=parcel.id,
                geom=geom_data,
                uploaded_by=user_id,
                source="user_input"
            )
            db.add(geometry)
        
        db.commit()
        db.refresh(parcel)
        return parcel
    
    @staticmethod
    def get_parcel_by_id(db: Session, parcel_id: str) -> Optional[Parcel]:
        return db.query(Parcel).filter(Parcel.id == parcel_id).first()
    
    @staticmethod
    def search_parcels(
        db: Session, 
        query: Optional[str] = None, 
        bbox: Optional[str] = None,
        page: int = 1,
        per_page: int = 20
    ) -> Dict[str, Any]:
        parcels_query = db.query(Parcel)
        
        # Text search
        if query:
            parcels_query = parcels_query.filter(
                Parcel.cadastre_ref.contains(query) |
                Parcel.use_type.contains(query)
            )
        
        # Spatial filter (bbox) - simplified for SQLite
        # In production with PostGIS, use ST_Intersects
        if bbox:
            # bbox format: "minx,miny,maxx,maxy"
            # For now, just a placeholder - would need proper spatial indexing
            pass
        
        total = parcels_query.count()
        parcels = parcels_query.offset((page - 1) * per_page).limit(per_page).all()
        
        return {
            "parcels": parcels,
            "total": total,
            "page": page,
            "per_page": per_page
        }
    
    @staticmethod
    def get_parcel_detail(db: Session, parcel_id: str) -> Optional[Dict[str, Any]]:
        parcel = db.query(Parcel).filter(Parcel.id == parcel_id).first()
        if not parcel:
            return None
        
        # Get geometry
        geometry = db.query(ParcelGeometry).filter(
            ParcelGeometry.parcel_id == parcel_id
        ).first()
        
        # Get ownership history
        history = db.query(OwnershipHistory).filter(
            OwnershipHistory.parcel_id == parcel_id
        ).all()
        
        # Get documents
        documents = db.query(Document).filter(
            Document.parcel_id == parcel_id
        ).all()
        
        return {
            "parcel": parcel,
            "geometry": geometry.geom if geometry else None,
            "ownership_history": history,
            "documents": documents,
            "owner": parcel.owner
        }
    
    @staticmethod
    def update_parcel_status(db: Session, parcel_id: str, status: str) -> Optional[Parcel]:
        parcel = db.query(Parcel).filter(Parcel.id == parcel_id).first()
        if parcel:
            parcel.status = status
            db.commit()
            db.refresh(parcel)
        return parcel