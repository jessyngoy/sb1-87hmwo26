-- Cadastre Database Schema - MVP
-- PostGIS extension simulation for SQLite environment

-- Note: This script is for reference. 
-- In production, use PostgreSQL with PostGIS extension:
-- CREATE EXTENSION IF NOT EXISTS postgis;

-- Users table with authentication and RBAC
CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  username TEXT UNIQUE NOT NULL,
  fullname TEXT,
  email TEXT UNIQUE,
  hashed_password TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'citizen', -- citizen, agent, notaire, surveyor, superadmin
  phone TEXT,
  public_key TEXT,
  mfa_enabled BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Parcels table - core cadastral data
CREATE TABLE IF NOT EXISTS parcels (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  cadastre_ref TEXT UNIQUE, -- Auto-generated if empty: LUA-YYYY-NNNNNN
  owner_id UUID REFERENCES users(id),
  area_m2 NUMERIC,
  use_type TEXT, -- residential, commercial, agricultural, industrial, etc.
  status TEXT DEFAULT 'draft', -- draft, active, transfer_pending, under_dispute, archived
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Spatial geometry table (separate for performance)
-- In production with PostGIS: GEOMETRY(POLYGON, 4326)
CREATE TABLE IF NOT EXISTS parcel_geom (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  parcel_id UUID REFERENCES parcels(id) ON DELETE CASCADE,
  geom JSON, -- GeoJSON format for SQLite compatibility
  source TEXT, -- survey, gps, digitized, etc.
  accuracy_m NUMERIC, -- Geometric accuracy in meters
  version INTEGER DEFAULT 1,
  uploaded_by UUID REFERENCES users(id),
  uploaded_at TIMESTAMPTZ DEFAULT now()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS parcels_owner_idx ON parcels(owner_id);
CREATE INDEX IF NOT EXISTS parcels_status_idx ON parcels(status);
CREATE INDEX IF NOT EXISTS parcels_cadastre_ref_idx ON parcels(cadastre_ref);
-- PostGIS spatial index: CREATE INDEX parcel_geom_gix ON parcel_geom USING GIST(geom);

-- Documents table with hash-based integrity
CREATE TABLE IF NOT EXISTS documents (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  parcel_id UUID REFERENCES parcels(id),
  doc_type TEXT, -- acte_vente, titre_propriete, permis_construire, arpentage
  filename TEXT,
  file_path TEXT, -- Local path (simulating S3 key)
  uploaded_by UUID REFERENCES users(id),
  uploaded_at TIMESTAMPTZ DEFAULT now(),
  hash_sha256 TEXT, -- File integrity verification
  signature JSONB, -- Digital signature metadata
  timestamped BOOLEAN DEFAULT FALSE -- RFC 3161 timestamp
);

-- Ownership history for audit trail
CREATE TABLE IF NOT EXISTS ownership_history (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  parcel_id UUID REFERENCES parcels(id),
  previous_owner UUID REFERENCES users(id),
  new_owner UUID REFERENCES users(id),
  transfer_date TIMESTAMPTZ,
  notarized BOOLEAN DEFAULT FALSE,
  doc_id UUID REFERENCES documents(id),
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Transfer workflow management
CREATE TABLE IF NOT EXISTS transfers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  parcel_id UUID REFERENCES parcels(id),
  buyer_id UUID REFERENCES users(id),
  seller_id UUID REFERENCES users(id),
  status TEXT DEFAULT 'pending_verification', -- pending_verification, approved, rejected, completed
  documents JSON, -- Array of document IDs
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- Comprehensive audit logging (immutable)
CREATE TABLE IF NOT EXISTS audit_logs (
  id BIGSERIAL PRIMARY KEY,
  actor_id UUID REFERENCES users(id),
  action TEXT, -- CREATE_PARCEL, UPLOAD_DOCUMENT, SIGN_DOCUMENT, etc.
  target_type TEXT, -- parcel, document, transfer, user
  target_id UUID,
  details JSONB,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Additional indexes for performance
CREATE INDEX IF NOT EXISTS documents_parcel_idx ON documents(parcel_id);
CREATE INDEX IF NOT EXISTS documents_hash_idx ON documents(hash_sha256);
CREATE INDEX IF NOT EXISTS ownership_history_parcel_idx ON ownership_history(parcel_id);
CREATE INDEX IF NOT EXISTS transfers_buyer_idx ON transfers(buyer_id);
CREATE INDEX IF NOT EXISTS transfers_seller_idx ON transfers(seller_id);
CREATE INDEX IF NOT EXISTS audit_logs_actor_idx ON audit_logs(actor_id);
CREATE INDEX IF NOT EXISTS audit_logs_target_idx ON audit_logs(target_type, target_id);
CREATE INDEX IF NOT EXISTS audit_logs_created_idx ON audit_logs(created_at);

-- Sample data for development
INSERT INTO users (username, hashed_password, fullname, role, email) VALUES 
('admin', '$2b$12$hashed_password_here', 'System Administrator', 'superadmin', 'admin@cadastre.system'),
('agent', '$2b$12$hashed_password_here', 'Cadastre Agent', 'agent', 'agent@cadastre.system'),
('notaire', '$2b$12$hashed_password_here', 'Notaire Public', 'notaire', 'notaire@cadastre.system')
ON CONFLICT (username) DO NOTHING;