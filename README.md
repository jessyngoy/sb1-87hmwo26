# Cadastre API - MVP Backend System

## Overview

Production-ready FastAPI backend for a cadastral management system featuring:

- **REST API** with comprehensive OpenAPI documentation
- **Authentication & Authorization** (JWT + RBAC)  
- **Parcel Management** with spatial data support
- **Document Management** with integrity verification (SHA256)
- **Digital Signature Framework** for document authentication
- **Transfer Workflow** for property ownership changes
- **Comprehensive Audit Logging** for all operations

## Features

### 🔐 Security & Authentication
- JWT-based authentication with configurable expiration
- Role-based access control (RBAC): `citizen`, `agent`, `notaire`, `surveyor`, `superadmin`
- Password hashing with bcrypt
- Digital signature simulation framework
- Comprehensive audit logging

### 🗺️ Parcel Management  
- CRUD operations for cadastral parcels
- Automatic cadastre reference generation (`LUA-YYYY-NNNNNN`)
- Spatial data support (GeoJSON format)
- Status management: `draft`, `active`, `transfer_pending`, `under_dispute`
- Ownership history tracking

### 📄 Document Management
- Multi-format file upload with size limits
- SHA256 hash calculation for integrity verification  
- Document categorization (`acte_vente`, `titre_propriete`, etc.)
- Digital signature support with timestamp
- Verification endpoint for authenticity checking

### 🔄 Transfer Workflow
- Property transfer initiation and management
- Multi-party approval process (buyer, seller, notary)
- Status tracking: `pending_verification`, `approved`, `rejected`, `completed`
- Automatic ownership updates upon approval
- Document requirement validation

## Quick Start

### Development Setup (Local)

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Run the Application**
```bash
python main.py
```

3. **Access the API**
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- OpenAPI spec: http://localhost:8000/openapi.json

### Default Users (Development)

| Username | Password | Role | Description |
|----------|----------|------|-------------|
| `admin` | `admin123` | `superadmin` | Full system access |
| `agent` | `agent123` | `agent` | Cadastre operations |
| `citizen` | `citizen123` | `citizen` | Basic user access |

## API Endpoints

### Authentication
- `POST /api/v1/auth/token` - Get JWT token
- `POST /api/v1/auth/register` - Register new user  
- `GET /api/v1/auth/me` - Get current user info

### Parcels
- `POST /api/v1/parcels` - Create parcel
- `GET /api/v1/parcels` - Search parcels (text + spatial)
- `GET /api/v1/parcels/{id}` - Get parcel details

### Documents  
- `POST /api/v1/parcels/{id}/documents` - Upload document
- `GET /api/v1/documents/{id}/verify` - Verify document integrity
- `POST /api/v1/documents/{id}/sign` - Digital signature (notary)

### Transfers
- `POST /api/v1/transfers` - Initiate transfer
- `GET /api/v1/transfers` - List user transfers
- `PATCH /api/v1/transfers/{id}/status` - Update status (agent/notary)

## Usage Examples

### 1. Authentication
```bash
curl -X POST "http://localhost:8000/api/v1/auth/token" \
  -H "Content-Type: application/json" \
  -d '{"username": "citizen", "password": "citizen123"}'
```

### 2. Create Parcel
```bash
curl -X POST "http://localhost:8000/api/v1/parcels" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "area_m2": 1500.5,
    "use_type": "residential",
    "geom": {
      "type": "Polygon", 
      "coordinates": [[[27.443, -10.717], [27.444, -10.717], [27.444, -10.718], [27.443, -10.718], [27.443, -10.717]]]
    }
  }'
```

### 3. Upload Document
```bash
curl -X POST "http://localhost:8000/api/v1/parcels/PARCEL_ID/documents" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "file=@document.pdf" \
  -F "doc_type=acte_vente"
```

### 4. Verify Document
```bash
curl -X GET "http://localhost:8000/api/v1/documents/DOCUMENT_ID/verify"
```

## Architecture

```
src/
├── api/                    # API layer
│   ├── auth/              # Authentication endpoints
│   ├── parcels/           # Parcel management  
│   ├── documents/         # Document handling
│   └── transfers/         # Transfer workflow
├── core/                  # Core utilities
│   ├── config.py          # Configuration
│   ├── db.py             # Database setup
│   └── security.py       # Security utilities
└── models/               # SQLAlchemy models
```

## Security Features

### File Integrity
- SHA256 hash calculation on upload
- Verification endpoint for integrity checking
- Protection against file tampering

### Digital Signatures
- Signature metadata storage (JSONB)
- Timestamp support (RFC 3161 ready)
- Certificate chain verification framework
- Notary-only signing permissions

### Access Control
- JWT token-based authentication
- Role-based permissions (RBAC)
- Resource-level authorization
- Audit trail for all operations

## Production Deployment

### Docker Compose
```bash
cd docker
docker-compose up -d
```

### Environment Variables
```bash
SECRET_KEY=your-production-secret-key
DATABASE_URL=postgresql://user:pass@db:5432/cadastre
UPLOAD_DIR=/secure/uploads
MAX_FILE_SIZE=52428800  # 50MB
```

### Database Migration
The system uses SQLite for development. For production:

1. Switch to PostgreSQL + PostGIS
2. Update spatial queries to use PostGIS functions
3. Implement proper spatial indexing
4. Configure backup strategy

## API Documentation

Complete OpenAPI 3.0 specification available at `/docs` with:
- Interactive API explorer
- Request/response schemas
- Authentication flow
- Error codes and examples

## Development Roadmap

### Sprint 1 ✅
- [x] FastAPI application structure
- [x] JWT authentication + RBAC
- [x] Parcel CRUD operations
- [x] Document upload with hash verification
- [x] Basic transfer workflow

### Sprint 2 (Next)
- [ ] PostgreSQL + PostGIS integration
- [ ] Advanced spatial queries
- [ ] Real S3/MinIO integration
- [ ] Enhanced digital signatures
- [ ] Notification system

### Sprint 3 (Future)
- [ ] Multi-factor authentication (MFA)
- [ ] Hardware Security Module (HSM) integration
- [ ] Advanced workflow management
- [ ] OCR document processing
- [ ] Blockchain anchoring

## Contributing

1. Follow the modular architecture pattern
2. Add comprehensive tests for new features
3. Update OpenAPI documentation
4. Maintain audit logging for all operations
5. Ensure proper error handling and validation

## License

This project is designed for cadastral systems and follows best practices for government and land management applications.