"""
Database models for the cadastre system
"""
from sqlalchemy import Column, String, DateTime, Boolean, Text, Numeric, ForeignKey, JSON, BigInteger
from sqlalchemy.dialects.sqlite import BLOB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from datetime import datetime

from ..core.db import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, nullable=False, index=True)
    fullname = Column(String)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, default="citizen")
    phone = Column(String)
    public_key = Column(Text)
    mfa_enabled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    owned_parcels = relationship("Parcel", back_populates="owner")
    uploaded_documents = relationship("Document", back_populates="uploaded_by_user")

class Parcel(Base):
    __tablename__ = "parcels"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    cadastre_ref = Column(String, unique=True, index=True)
    owner_id = Column(String, ForeignKey("users.id"))
    area_m2 = Column(Numeric)
    use_type = Column(String)
    status = Column(String, default="draft")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    owner = relationship("User", back_populates="owned_parcels")
    geometries = relationship("ParcelGeometry", back_populates="parcel", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="parcel")
    ownership_history = relationship("OwnershipHistory", back_populates="parcel")

class ParcelGeometry(Base):
    __tablename__ = "parcel_geom"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    parcel_id = Column(String, ForeignKey("parcels.id", ondelete="CASCADE"))
    # Simulating PostGIS geometry as JSON for WebContainer compatibility
    geom = Column(JSON)  # GeoJSON format
    source = Column(String)
    accuracy_m = Column(Numeric)
    version = Column(Numeric, default=1)
    uploaded_by = Column(String, ForeignKey("users.id"))
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    parcel = relationship("Parcel", back_populates="geometries")

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    parcel_id = Column(String, ForeignKey("parcels.id"))
    doc_type = Column(String)
    filename = Column(String)
    file_path = Column(String)  # Local file path (simulating S3 key)
    uploaded_by = Column(String, ForeignKey("users.id"))
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    hash_sha256 = Column(String)
    signature = Column(JSON)
    timestamped = Column(Boolean, default=False)
    
    # Relationships
    parcel = relationship("Parcel", back_populates="documents")
    uploaded_by_user = relationship("User", back_populates="uploaded_documents")

class OwnershipHistory(Base):
    __tablename__ = "ownership_history"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    parcel_id = Column(String, ForeignKey("parcels.id"))
    previous_owner = Column(String, ForeignKey("users.id"))
    new_owner = Column(String, ForeignKey("users.id"))
    transfer_date = Column(DateTime)
    notarized = Column(Boolean, default=False)
    doc_id = Column(String, ForeignKey("documents.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    parcel = relationship("Parcel", back_populates="ownership_history")

class Transfer(Base):
    __tablename__ = "transfers"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    parcel_id = Column(String, ForeignKey("parcels.id"))
    buyer_id = Column(String, ForeignKey("users.id"))
    seller_id = Column(String, ForeignKey("users.id"))
    status = Column(String, default="pending_verification")
    documents = Column(JSON)  # List of document IDs
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    actor_id = Column(String, ForeignKey("users.id"))
    action = Column(String)
    target_type = Column(String)
    target_id = Column(String)
    details = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)