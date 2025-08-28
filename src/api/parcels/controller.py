"""
Parcel API controller
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from ...core.db import get_db
from ...core.security import get_current_user
from .schema import ParcelCreate, ParcelResponse, ParcelDetailResponse, ParcelSearchResponse
from .service import ParcelService
from ...models import AuditLog

router = APIRouter(prefix="/parcels", tags=["Parcels"])

@router.post("/", response_model=ParcelResponse, status_code=status.HTTP_201_CREATED)
async def create_parcel(
    parcel_data: ParcelCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new parcel (draft status)
    """
    # Extract geometry data
    geom_data = parcel_data.geom
    parcel_dict = parcel_data.dict(exclude={'geom'})
    
    # Set owner if not specified and user is creating for themselves
    if not parcel_dict.get("owner_id") and current_user["role"] == "citizen":
        parcel_dict["owner_id"] = current_user["sub"]
    
    parcel = ParcelService.create_parcel(
        db=db,
        parcel_data=parcel_dict,
        geom_data=geom_data,
        user_id=current_user["sub"]
    )
    
    # Audit log
    audit = AuditLog(
        actor_id=current_user["sub"],
        action="CREATE_PARCEL",
        target_type="parcel",
        target_id=parcel.id,
        details={"cadastre_ref": parcel.cadastre_ref}
    )
    db.add(audit)
    db.commit()
    
    return ParcelResponse.from_orm(parcel)

@router.get("/", response_model=ParcelSearchResponse)
async def search_parcels(
    q: Optional[str] = Query(None, description="Search query"),
    bbox: Optional[str] = Query(None, description="Bounding box: minx,miny,maxx,maxy"),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Search parcels with text and spatial filters
    """
    result = ParcelService.search_parcels(
        db=db,
        query=q,
        bbox=bbox,
        page=page,
        per_page=per_page
    )
    
    return ParcelSearchResponse(
        parcels=[ParcelResponse.from_orm(p) for p in result["parcels"]],
        total=result["total"],
        page=result["page"],
        per_page=result["per_page"]
    )

@router.get("/{parcel_id}", response_model=ParcelDetailResponse)
async def get_parcel_detail(
    parcel_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed parcel information including geometry and history
    """
    detail = ParcelService.get_parcel_detail(db, parcel_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Parcel not found")
    
    parcel = detail["parcel"]
    
    # Build response
    response_data = {
        "id": parcel.id,
        "cadastre_ref": parcel.cadastre_ref,
        "owner_id": parcel.owner_id,
        "area_m2": parcel.area_m2,
        "use_type": parcel.use_type,
        "status": parcel.status,
        "created_at": parcel.created_at,
        "geom": detail["geometry"],
        "owner": {
            "id": parcel.owner.id,
            "username": parcel.owner.username,
            "fullname": parcel.owner.fullname
        } if parcel.owner else None,
        "ownership_history": [
            {
                "id": h.id,
                "previous_owner": h.previous_owner,
                "new_owner": h.new_owner,
                "transfer_date": h.transfer_date,
                "notarized": h.notarized
            } for h in detail["ownership_history"]
        ],
        "documents": [
            {
                "id": d.id,
                "doc_type": d.doc_type,
                "filename": d.filename,
                "uploaded_at": d.uploaded_at,
                "hash_sha256": d.hash_sha256
            } for d in detail["documents"]
        ]
    }
    
    return response_data