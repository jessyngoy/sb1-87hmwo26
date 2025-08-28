"""
Transfer API controller
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ...core.db import get_db
from ...core.security import get_current_user
from .schema import TransferCreate, TransferResponse, TransferStatusUpdate
from .service import TransferService
from ...models import AuditLog

router = APIRouter(prefix="/transfers", tags=["Transfers"])

@router.post("/", response_model=TransferResponse, status_code=status.HTTP_201_CREATED)
async def create_transfer(
    transfer_data: TransferCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Initiate property transfer workflow
    """
    # Verify the user has permission to initiate this transfer
    if (current_user["sub"] != transfer_data.seller_id and 
        current_user["role"] not in ["agent", "notaire", "superadmin"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Can only initiate transfers for your own parcels"
        )
    
    transfer = TransferService.create_transfer(
        db=db,
        transfer_data=transfer_data.dict(),
        initiator_id=current_user["sub"]
    )
    
    # Audit log
    audit = AuditLog(
        actor_id=current_user["sub"],
        action="CREATE_TRANSFER",
        target_type="transfer",
        target_id=transfer.id,
        details={
            "parcel_id": transfer_data.parcel_id,
            "buyer_id": transfer_data.buyer_id,
            "seller_id": transfer_data.seller_id
        }
    )
    db.add(audit)
    db.commit()
    
    return TransferResponse.from_orm(transfer)

@router.get("/", response_model=List[TransferResponse])
async def get_transfers(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get transfers for current user (or all if agent/notary)
    """
    transfers = TransferService.get_user_transfers(
        db=db,
        user_id=current_user["sub"],
        role=current_user["role"]
    )
    
    return [TransferResponse.from_orm(transfer) for transfer in transfers]

@router.patch("/{transfer_id}/status", response_model=TransferResponse)
async def update_transfer_status(
    transfer_id: str,
    status_update: TransferStatusUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update transfer status (agent/notary required for approval)
    """
    if current_user["role"] not in ["agent", "notaire", "superadmin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions to update transfer status"
        )
    
    transfer = TransferService.update_transfer_status(
        db=db,
        transfer_id=transfer_id,
        new_status=status_update.status,
        actor_id=current_user["sub"],
        notes=status_update.notes
    )
    
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    
    return TransferResponse.from_orm(transfer)

@router.get("/{transfer_id}", response_model=TransferResponse)
async def get_transfer_detail(
    transfer_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get transfer details
    """
    transfer = TransferService.get_transfer_by_id(db, transfer_id)
    if not transfer:
        raise HTTPException(status_code=404, detail="Transfer not found")
    
    # Check permission to view transfer
    if (current_user["role"] not in ["agent", "notaire", "superadmin"] and
        current_user["sub"] not in [transfer.buyer_id, transfer.seller_id]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this transfer"
        )
    
    return TransferResponse.from_orm(transfer)