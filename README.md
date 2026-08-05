# CCTV Forensic Investigation SaaS Platform

AI-powered CCTV forensic investigation platform for law enforcement, cyber
crime units, digital forensics labs, private investigators, and enterprise
security teams.

## Forensic Integrity Rules (non-negotiable, enforced in code, not just docs)

- Never fabricate evidence or invent facial/body details not present in
  source footage.
- Never identify a person from footage too degraded to support it.
- Original evidence files are immutable — enhancements always write to a
  separate `storage/enhanced` location; `storage/originals` is never touched.
- Every enhancement operation is logged (`enhancement_logs` table) with
  operation type, parameters, model used, and performer.
- AI-enhanced images are always clearly watermarked/labeled as such.
- Every evidence access, export, and modification is chain-of-custody logged.
- SHA256 + MD5 hashes recorded at upload and re-verified on demand.

## Architecture

```
apps/
  web/            Next.js — user dashboard + admin panel
  api-gateway/     NestJS — auth, RBAC, cases, evidence, billing, admin API
  ai-service/      FastAPI — all AI/CV processing (frame extraction,
                   analysis, enhancement, OCR, chat, reports)
  workers/         Celery — async execution of long-running AI jobs
packages/
  db/              SQL schema/migrations shared across services
  shared-types/     TypeScript types shared between web and api-gateway
infra/             nginx, deploy scripts, docker helpers
storage/           local dev storage (originals/enhanced/thumbnails) —
                   swap for S3-compatible storage (see .env STORAGE_DRIVER)
```

Business logic in `api-gateway` and `ai-service` depends only on the
`AIProvider` interface (`apps/ai-service/app/providers/base.py`), never on a
specific vendor SDK — so providers can be swapped, disabled, or run locally
(Ollama/vLLM/LocalAI/LM Studio) without touching business logic.

## Build Phases

1. **Foundation** (current) — infra scaffold, DB schema, auth, AI provider
   interface
2. **Core forensic pipeline** — frame extractor, frame analyzer, quality
   scoring/top-20 selection
3. **Enhancement & composite** — super-res/deblur/denoise pipeline with
   integrity guardrails, composite image builder
4. **Investigation layer** — OCR, search, AI chat-with-case, reports
5. **SaaS/admin shell** — billing, subscription tiers, full admin panel,
   backup/restore, health monitoring
6. **Offline-ready** — Ollama/vLLM/LocalAI providers, cloud→local fallback

## Getting Started (once Phase 1 code lands)

```bash
cp .env.example .env      # fill in real secrets
docker compose up --build
```

- Web: http://localhost:3000
- API Gateway: http://localhost:4000
- AI Service: http://localhost:8000
- MinIO Console: http://localhost:9001
