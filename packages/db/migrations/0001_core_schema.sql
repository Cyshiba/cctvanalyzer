-- ============================================================
-- CCTV Forensic Investigation SaaS — Core Schema (Phase 1 outline)
-- This is a structural outline, not the final migration. Full
-- column-level detail, indexes, and constraints added in Phase 1
-- build-out. Written to be forward-compatible with TypeORM/Alembic.
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ---------- Identity & Access ----------

CREATE TABLE IF NOT EXISTS organizations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    plan TEXT NOT NULL DEFAULT 'free',   -- free | basic | professional | enterprise
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organizations(id),
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT,
    is_active BOOLEAN NOT NULL DEFAULT true,
    two_factor_enabled BOOLEAN NOT NULL DEFAULT false,
    two_factor_secret TEXT,               -- encrypted at rest
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS roles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT UNIQUE NOT NULL,             -- super_admin | org_admin | investigator | analyst | viewer
    description TEXT
);

CREATE TABLE IF NOT EXISTS permissions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code TEXT UNIQUE NOT NULL,             -- e.g. 'evidence:enhance', 'case:delete'
    description TEXT
);

CREATE TABLE IF NOT EXISTS role_permissions (
    role_id UUID REFERENCES roles(id) ON DELETE CASCADE,
    permission_id UUID REFERENCES permissions(id) ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);

CREATE TABLE IF NOT EXISTS user_roles (
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    role_id UUID REFERENCES roles(id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, role_id)
);

CREATE TABLE IF NOT EXISTS refresh_tokens (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    token_hash TEXT NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    revoked BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- Case & Evidence Management ----------

CREATE TABLE IF NOT EXISTS cases (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organizations(id),
    case_number TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',   -- open | in_review | closed | archived
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS evidence_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES cases(id) ON DELETE CASCADE,
    type TEXT NOT NULL,                    -- video | image
    original_storage_key TEXT NOT NULL,    -- immutable, never overwritten
    sha256_hash TEXT NOT NULL,
    md5_hash TEXT NOT NULL,
    uploaded_by UUID REFERENCES users(id),
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS chain_of_custody_events (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    evidence_id UUID REFERENCES evidence_items(id) ON DELETE CASCADE,
    action TEXT NOT NULL,                  -- uploaded | accessed | exported | enhanced | hash_verified
    performed_by UUID REFERENCES users(id),
    notes TEXT,
    occurred_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- Frames ----------

CREATE TABLE IF NOT EXISTS frames (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    evidence_id UUID REFERENCES evidence_items(id) ON DELETE CASCADE,
    frame_number INTEGER NOT NULL,
    timestamp_ms BIGINT NOT NULL,
    storage_key TEXT NOT NULL,             -- original extracted frame, immutable
    is_favorite BOOLEAN NOT NULL DEFAULT false,
    is_locked BOOLEAN NOT NULL DEFAULT false,
    notes TEXT,
    tags TEXT[],
    -- quality scoring
    blur_score REAL,
    brightness REAL,
    contrast REAL,
    noise_score REAL,
    sharpness REAL,
    face_visibility REAL,
    confidence REAL,
    quality_rank INTEGER
);

CREATE TABLE IF NOT EXISTS detections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    frame_id UUID REFERENCES frames(id) ON DELETE CASCADE,
    object_type TEXT NOT NULL,             -- person | face | vehicle | plate | helmet | bag | weapon | animal | object
    tracked_entity_id TEXT,                -- e.g. 'Person_001'
    bounding_box JSONB NOT NULL,           -- {x, y, w, h}
    confidence REAL NOT NULL,
    ai_provider_used TEXT,
    model_used TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- Enhancement & Composite (forensic-integrity critical) ----------

CREATE TABLE IF NOT EXISTS enhancement_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    frame_id UUID REFERENCES frames(id) ON DELETE CASCADE,
    operation TEXT NOT NULL,               -- super_resolution | deblur | sharpen | denoise | color_correction | ...
    parameters JSONB,
    output_storage_key TEXT NOT NULL,      -- stored separately from original, always
    performed_by UUID REFERENCES users(id),
    ai_provider_used TEXT,
    model_used TEXT,
    watermark_applied BOOLEAN NOT NULL DEFAULT true,  -- must clearly mark AI-enhanced images
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS composite_images (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    case_id UUID REFERENCES cases(id) ON DELETE CASCADE,
    tracked_entity_id TEXT NOT NULL,       -- e.g. 'Person_001'
    output_storage_key TEXT NOT NULL,
    source_frame_ids UUID[] NOT NULL,      -- frames actually used, no fabrication
    quality_score REAL,
    confidence_score REAL,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- AI Providers (admin-managed) ----------

CREATE TABLE IF NOT EXISTS ai_providers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT UNIQUE NOT NULL,             -- openrouter | groq | gemini | openai | ollama | vllm | localai | lmstudio
    api_url TEXT NOT NULL,
    api_key_encrypted TEXT,
    default_model TEXT,
    temperature REAL DEFAULT 0.2,
    max_tokens INTEGER DEFAULT 2048,
    timeout_seconds INTEGER DEFAULT 30,
    max_retries INTEGER DEFAULT 2,
    enabled BOOLEAN NOT NULL DEFAULT false,
    last_health_status TEXT,
    last_health_check_at TIMESTAMPTZ
);

-- ---------- Billing ----------

CREATE TABLE IF NOT EXISTS subscription_plans (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT UNIQUE NOT NULL,             -- free | basic | professional | enterprise
    max_video_length_seconds INTEGER,
    max_storage_gb INTEGER,
    ai_credits_per_month INTEGER,
    max_concurrent_jobs INTEGER,
    price_monthly NUMERIC(10,2)
);

CREATE TABLE IF NOT EXISTS ai_credit_ledger (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organizations(id),
    delta INTEGER NOT NULL,                -- negative = consumed, positive = granted
    reason TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- Audit & System Logs ----------

CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id),
    action TEXT NOT NULL,
    resource_type TEXT,
    resource_id UUID,
    metadata JSONB,
    ip_address INET,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS system_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    service TEXT NOT NULL,                 -- api-gateway | ai-service | worker | web
    level TEXT NOT NULL,                   -- info | warn | error
    message TEXT NOT NULL,
    context JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ---------- Indexes (baseline, expanded in Phase 1 build-out) ----------

CREATE INDEX IF NOT EXISTS idx_frames_evidence_id ON frames(evidence_id);
CREATE INDEX IF NOT EXISTS idx_detections_frame_id ON detections(frame_id);
CREATE INDEX IF NOT EXISTS idx_detections_tracked_entity ON detections(tracked_entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_evidence_case_id ON evidence_items(case_id);
CREATE INDEX IF NOT EXISTS idx_coc_evidence_id ON chain_of_custody_events(evidence_id);
