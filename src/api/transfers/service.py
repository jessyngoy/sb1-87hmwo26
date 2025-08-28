"""
Transfer service layer
"""
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from ...models import Transfer, Parcel, User, Document, OwnershipHistory, AuditLog

class TransferService:
    @staticmethod
    def create_transfer(
        db: Session,
        transfer_data: dict,
        initiator_id: str
    ) -> Transfer:
        transfer = Transfer(**transfer_data)
        db.add(transfer)
        db.flush()
        
        # Update parcel status to indicate transfer in progress
        parcel = db.query(Parcel).filter(Parcel.id == transfer_data["parcel_id"]).first()
        if parcel:
            parcel.status = "transfer_pending"
        
        db.commit()
        db.refresh(transfer)
        return transfer
    
    @staticmethod
    def get_transfer_by_id(db: Session, transfer_id: str) -> Optional[Transfer]:
        return db.query(Transfer).filter(Transfer.id == transfer_id).first()
    
    @staticmethod
    def update_transfer_status(
        db: Session,
        transfer_id: str,
        new_status: str,
        actor_id: str,
        notes: Optional[str] = None
    ) -> Optional[Transfer]:
        transfer = db.query(Transfer).filter(Transfer.id == transfer_id).first()
        if not transfer:
            return None
        
        old_status = transfer.status
        transfer.status = new_status
        transfer.updated_at = datetime.utcnow()
        
        # If transfer is approved, update ownership
        if new_status == "approved":
            TransferService._complete_ownership_transfer(db, transfer)
        elif new_status == "rejected":
            # Reset parcel status
            parcel = db.query(Parcel).filter(Parcel.id == transfer.parcel_id).first()
            if parcel:
                parcel.status = "active"
        
        # Audit log
        audit = AuditLog(
            actor_id=actor_id,
            action="UPDATE_TRANSFER_STATUS",
            target_type="transfer",
            target_id=transfer.id,
            details={
                "old_status": old_status,
                "new_status": new_status,
                "notes": notes
            }
        )
        db.add(audit)
        
        db.commit()
        db.refresh(transfer)
        return transfer
    
    @staticmethod
    def _complete_ownership_transfer(db: Session, transfer: Transfer):
        """Complete the ownership transfer process"""
        parcel = db.query(Parcel).filter(Parcel.id == transfer.parcel_id).first()
        if not parcel:
            return
        
        # Record ownership history
        history = OwnershipHistory(
            parcel_id=transfer.parcel_id,
            previous_owner=transfer.seller_id,
            new_owner=transfer.buyer_id,
            transfer_date=datetime.utcnow(),
            notarized=True  # Assuming approved transfers are notarized
        )
        db.add(history)
        
        # Update parcel ownership
        parcel.owner_id = transfer.buyer_id
        parcel.status = "active"
    
    @staticmethod
    def get_user_transfers(
        db: Session,
        user_id: str,
        role: str
    ) -> List[Transfer]:
        if role in ["agent", "notaire", "superadmin"]:
            # Agents and notaries can see all transfers
            return db.query(Transfer).all()
        else:
            # Users can only see their own transfers
            return db.query(Transfer).filter(
                (Transfer.buyer_id == user_id) | (Transfer.seller_id == user_id)
            ).all()