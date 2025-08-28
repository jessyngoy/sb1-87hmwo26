"""
Document API controller
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Path as PathParam
from sqlalchemy.orm import Session
from typing import Optional

from ...core.db import get_db
from ...core.security import get_current_user
from ...core.config import settings
from .schema import DocumentUploadResponse, DocumentVerificationResult, DocumentResponse
from .service import DocumentService
from ...models import AuditLog

router = APIRouter(prefix="/parcels", tags=["Documents"])

@router.post("/{parcel_id}/documents", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    parcel_id: str = PathParam(..., description="Parcel ID"),
    file: UploadFile = File(...),
    doc_type: str = Form(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload document linked to a parcel
    """
    # Check file size
    if file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum size: {settings.MAX_FILE_SIZE} bytes"
        )
    
    # Read file content
    file_content = await file.read()
    
    document = await DocumentService.upload_document(
        db=db,
        parcel_id=parcel_id,
        file_content=file_content,
        filename=file.filename,
        doc_type=doc_type,
        user_id=current_user["sub"]
    )
    
    # Audit log
    audit = AuditLog(
        actor_id=current_user["sub"],
        action="UPLOAD_DOCUMENT",
        target_type="document",
        target_id=document.id,
        details={
            "parcel_id": parcel_id,
            "filename": file.filename,
            "doc_type": doc_type,
            "file_size": len(file_content)
        }
    )
    db.add(audit)
    db.commit()
    
    return DocumentUploadResponse(
        id=document.id,
        hash_sha256=document.hash_sha256,
        filename=document.filename,
        doc_type=document.doc_type,
        uploaded_at=document.uploaded_at
    )

# Move document verification to separate router for documents
documents_router = APIRouter(prefix="/documents", tags=["Documents"])

@documents_router.get("/{document_id}/verify", response_model=DocumentVerificationResult)
async def verify_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    Verify document authenticity (hash + signature check)
    """
    verification_result = DocumentService.verify_document_integrity(db, document_id)
    
    return DocumentVerificationResult(
        status=verification_result["status"],
        details=verification_result["details"]
    )

@documents_router.post("/{document_id}/sign")
async def sign_document(
    document_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Add digital signature to document (notary role required)
    """
    if current_user["role"] not in ["notaire", "agent", "superadmin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions for signing documents"
        )
    
    document = DocumentService.add_digital_signature(db, document_id, current_user["sub"])
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Audit log
    audit = AuditLog(
        actor_id=current_user["sub"],
        action="SIGN_DOCUMENT",
        target_type="document",
        target_id=document.id,
        details={"signature_added": True}
    )
    db.add(audit)
    db.commit()
    
    return {"message": "Document signed successfully", "document_id": document.id}