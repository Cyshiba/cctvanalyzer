# CCTV Forensic Investigation Platform

A production-ready AI-powered CCTV Forensic Investigation SaaS platform for Law Enforcement, Cyber Crime Units, Digital Forensics Labs, Private Investigators, and Enterprise Security Teams.

## Features

- **Video Frame Extraction**: Automatic and manual frame extraction with professional video player
- **Frame Analysis**: Person, face, vehicle, number plate detection with tracking
- **Frame Quality Analysis**: Blur, brightness, contrast, noise analysis with automatic best frame selection
- **Forensic Image Enhancement**: Super resolution, deblur, sharpen, denoise without fabricating evidence
- **Forensic Composite Images**: Multi-frame composite generation preserving evidence integrity
- **OCR**: Vehicle number plates, sign boards, documents, ID cards
- **AI Chat**: Natural language investigation queries
- **Evidence Management**: Chain of custody, hash verification, audit logs
- **RBAC & 2FA**: Role-based access control with two-factor authentication
- **Multi-Provider AI**: OpenRouter, Groq, Gemini, OpenAI, Ollama support

## Tech Stack

### Frontend
- Next.js 14
- React 18
- TypeScript
- Tailwind CSS
- ShadCN UI

### Backend
- Python FastAPI (AI Processing)
- Node.js Express (API Gateway)
- PostgreSQL
- Redis
- Celery Workers

### Storage
- Local Storage
- Amazon S3 Compatible

### Authentication
- JWT with Refresh Tokens
- RBAC
- Two-Factor Authentication

### Payments
- Razorpay
- Stripe

## Quick Start

```bash
# Clone repository
git clone <repository-url>
cd cctv-forensic-platform

# Start all services with Docker
docker-compose up -d

# Access services
# Frontend: http://localhost:3000
# API Gateway: http://localhost:8000
# AI Processing: http://localhost:8001
# Admin Panel: http://localhost:3000/admin
```

## Project Structure

```
cctv-forensic-platform/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Core configuration
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   ├── providers/      # AI provider implementations
│   │   └── workers/        # Celery background workers
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # Next.js frontend
│   ├── src/
│   │   ├── app/           # Next.js app router
│   │   ├── components/    # React components
│   │   ├── lib/          # Utilities
│   │   └── stores/       # State management
│   ├── package.json
│   └── Dockerfile
├── docker/                # Docker configurations
├── docker-compose.yml
└── README.md
```

## AI Providers

The platform supports multiple AI providers with a modular interface:

- **OpenRouter**: Multi-model access
- **Groq**: Fast inference
- **Gemini**: Google's multimodal AI
- **OpenAI**: GPT models
- **Ollama**: Local offline AI (future)

Admin can enable/disable providers and configure:
- API URL
- API Key
- Default Model
- Temperature
- Max Tokens
- Timeout
- Retry attempts
- Health Check

## Forensic Integrity

**IMPORTANT**: This platform follows strict forensic best practices:

- Never fabricate evidence
- Never create fake faces or details
- Never identify persons from blurry footage
- Never replace original evidence
- Always preserve original files
- Maintain chain of custody
- Store original and enhanced versions separately
- Log every enhancement operation
- Clearly mark AI-enhanced images

## Subscription Plans

- **Free**: Limited video length, storage, and AI credits
- **Basic**: Standard features for small investigations
- **Professional**: Advanced features for professional investigators
- **Enterprise**: Full features for organizations

## Security

- HTTPS encryption
- JWT authentication with refresh tokens
- Two-factor authentication
- Role-based access control
- Encrypted storage
- Encrypted backups
- Comprehensive audit logging

## Documentation

See individual module documentation in the `docs/` folder.

## License

Proprietary - All rights reserved
