# AI Service (FastAPI)

All AI/CV processing lives here, isolated from business logic in api-gateway.

- `app/providers/`        — AIProvider interface + concrete providers
                             (OpenRouter, Groq, Gemini, OpenAI now;
                             Ollama/vLLM/LocalAI/LM Studio future-ready)
- `app/modules/frame_extraction/`  — automatic + manual extraction
- `app/modules/frame_analysis/`    — detection, person tracking, timeline
- `app/modules/quality_scoring/`   — blur/brightness/contrast/... ranking
- `app/modules/enhancement/`       — super-res/deblur/denoise/... (logged,
                                      non-fabrication guardrails enforced here)
- `app/modules/composite/`         — composite face/body builder
- `app/modules/ocr/`               — plates, signage, documents, overlays
- `app/modules/chat/`              — AI chat-with-case
- `app/modules/reports/`           — PDF/CSV/JSON report generation
- `app/core/`                      — config, logging, forensic-integrity guards
- `app/api/`                       — FastAPI routers exposed to api-gateway/workers
