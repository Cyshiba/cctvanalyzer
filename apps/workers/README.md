# Workers (Celery)

Async job execution for long-running video/frame tasks so the API stays
responsive. Job types to implement in Phase 2:

- `tasks/extract_frames.py`     — automatic/manual frame extraction jobs
- `tasks/analyze_frames.py`     — detection + tracking + timeline generation
- `tasks/score_quality.py`      — quality scoring + top-20 selection
- `tasks/enhance_frame.py`      — enhancement pipeline (logged, guarded)
- `tasks/build_composite.py`    — composite face/body generation
- `tasks/run_ocr.py`            — plate/document/signage OCR
- `tasks/generate_report.py`    — PDF/CSV/JSON report generation

All tasks must write to the audit log and preserve original files
untouched (write outputs to storage/enhanced, never overwrite
storage/originals).
