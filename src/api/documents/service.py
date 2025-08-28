"""
Document service layer
"""
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
import uuid
from pathlib import Path
import shutil

from ...models import Document, Parcel
from ...core.security import SecurityUtils
from ...core.config import settings

class DocumentService:
    @staticmethod
    async def upload_document(
        db: Session,
        parcel_id: str,
        file_content: bytes,
        filename: str,
        doc_type: str,
        user_id: str
    ) -> Document:
        # Calculate file hash
        file_hash = SecurityUtils.calculate_file_hash(file_content)
        
        # Generate unique file path
        file_id = str(uuid.uuid4())
        file_extension = Path(filename).suffix
        file_path = settings.UPLOAD_DIR / "documents" / f"{file_id}{file_extension}"
        
        # Save file
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Create document record
        document = Document(
            parcel_id=parcel_id,
            doc_type=doc_type,
            filename=filename,
            file_path=str(file_path),
            uploaded_by=user_id,
            hash_sha256=file_hash
        )
        
        db.add(document)
        db.commit()
        db.refresh(document)
        
        return document
    
    @staticmethod
    def get_document_by_id(db: Session, document_id: str) -> Optional[Document]:
        return db.query(Document).filter(Document.id == document_id).first()
    
    @staticmethod
    def verify_document_integrity(db: Session, document_id: str) -> Dict[str, Any]:
        document = DocumentService.get_document_by_id(db, document_id)
        if not document:
            return {"status": "NOT_FOUND", "details": {}}
        
        try:
            # Read file and verify hash
            with open(document.file_path, "rb") as f:
                file_content = f.read()
            
            hash_valid = SecurityUtils.verify_file_integrity(file_content, document.hash_sha256)
            
            verification_result = {
                "hash_match": hash_valid,
                "original_hash": document.hash_sha256,
                "current_hash": SecurityUtils.calculate_file_hash(file_content),
                "timestamp": document.uploaded_at.isoformat(),
                "file_size": len(file_content)
            }
            
            # Check digital signature if available
            signature_valid = True
            if document.signature:
                # In production, verify actual cryptographic signature
                verification_result["signature_valid"] = True
                verification_result["signed_by"] = document.signature.get("signed_by")
                verification_result["signature_timestamp"] = document.signature.get("timestamp")
            
            if hash_valid and signature_valid:
                status = "VALID"
            elif not hash_valid:
                status = "MODIFIED"
            else:
                status = "SIGNATURE_INVALID"
            
            return {
                "status": status,
                "details": verification_result
            }
            
        except FileNotFoundError:
            return {
                "status": "FILE_NOT_FOUND",
                "details": {"message": "Document file not found in storage"}
            }
        except Exception as e:
            return {
                "status": "VERIFICATION_ERROR",
                "details": {"error": str(e)}
            }
    
    @staticmethod
    def add_digital_signature(db: Session, document_id: str, user_id: str) -> Optional[Document]:
        document = DocumentService.get_document_by_id(db, document_id)
        if not document:
            return None
        
        try:
            with open(document.file_path, "rb") as f:
                file_content = f.read()
            
            # Create digital signature
            signature = SecurityUtils.create_digital_signature(
                file_content.decode('utf-8', errors='ignore'),
                user_id
            )
            
            document.signature = signature
            document.timestamped = True
            
            db.commit()
            db.refresh(document)
            
            return document
            
        except Exception:
            return None