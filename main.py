"""
FastAPI main application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Import models to ensure they're created
from src.models import Base
from src.core.db import engine, connect_db, disconnect_db
from src.core.config import settings

# Import routers
from src.api.auth.controller import router as auth_router
from src.api.parcels.controller import router as parcels_router
from src.api.documents.controller import router as documents_router, documents_router
from src.api.transfers.controller import router as transfers_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_db()
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create default admin user for development
    from sqlalchemy.orm import Session
    from src.api.auth.service import AuthService
    from src.core.db import SessionLocal
    
    db = SessionLocal()
    try:
        if not AuthService.get_user_by_username(db, "admin"):
            AuthService.create_user(
                db=db,
                username="admin",
                password="admin123",
                fullname="System Administrator",
                email="admin@cadastre.system",
                role="superadmin"
            )
            print("✓ Default admin user created (username: admin, password: admin123)")
        
        if not AuthService.get_user_by_username(db, "agent"):
            AuthService.create_user(
                db=db,
                username="agent",
                password="agent123",
                fullname="Cadastre Agent",
                email="agent@cadastre.system",
                role="agent"
            )
            print("✓ Default agent user created (username: agent, password: agent123)")
            
        if not AuthService.get_user_by_username(db, "citizen"):
            AuthService.create_user(
                db=db,
                username="citizen",
                password="citizen123",
                fullname="Test Citizen",
                email="citizen@example.com",
                role="citizen"
            )
            print("✓ Default citizen user created (username: citizen, password: citizen123)")
    finally:
        db.close()
    
    yield
    
    # Shutdown
    await disconnect_db()

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="API backend REST + DB PostGIS + stockage d'objets pour gérer parcelles, documents, transferts et vérification d'authenticité",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix=settings.API_V1_STR)
app.include_router(parcels_router, prefix=settings.API_V1_STR)
app.include_router(documents_router, prefix=settings.API_V1_STR)
app.include_router(documents_router, prefix=settings.API_V1_STR)
app.include_router(transfers_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {
        "message": "Cadastre API - MVP",
        "version": settings.PROJECT_VERSION,
        "docs": "/docs",
        "openapi": "/openapi.json"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "cadastre-api"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0", 
        port=8000, 
        reload=True,
        log_level="info"
    )