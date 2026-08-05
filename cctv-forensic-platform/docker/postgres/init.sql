-- Initialize CCTV Forensic Platform Database

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_cases_owner_id ON cases(owner_id);
CREATE INDEX IF NOT EXISTS idx_cases_status ON cases(status);
CREATE INDEX IF NOT EXISTS idx_evidence_case_id ON evidence(case_id);
CREATE INDEX IF NOT EXISTS idx_evidence_type ON evidence(evidence_type);
CREATE INDEX IF NOT EXISTS idx_frames_evidence_id ON frames(evidence_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);

-- Insert default admin user (password: Admin@12345678)
-- In production, change this immediately!
INSERT INTO users (email, username, password_hash, role, is_active, is_verified)
VALUES (
    'admin@cctv-forensic.local',
    'admin',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYzS3MebAJu',
    'super_admin',
    true,
    true
) ON CONFLICT (email) DO NOTHING;

-- Insert default AI provider configurations
INSERT INTO ai_provider_configs (provider_name, api_url, model, temperature, max_tokens, timeout, max_retries, is_enabled)
VALUES 
    ('openrouter', 'https://openrouter.ai/api/v1/chat/completions', 'mistralai/mistral-large', 0.3, 4096, 60, 3, true),
    ('groq', 'https://api.groq.com/openai/v1/chat/completions', 'mixtral-8x7b-32768', 0.3, 4096, 60, 3, false),
    ('gemini', 'https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent', 'gemini-pro', 0.3, 4096, 60, 3, false),
    ('openai', 'https://api.openai.com/v1/chat/completions', 'gpt-4-turbo-preview', 0.3, 4096, 60, 3, false),
    ('ollama', 'http://ollama:11434/api/generate', 'llama2', 0.3, 4096, 60, 3, false)
ON CONFLICT (provider_name) DO NOTHING;
