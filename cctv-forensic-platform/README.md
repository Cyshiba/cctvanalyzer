# CCTV Forensic Investigation Platform

AI-powered CCTV Forensic Investigation SaaS for Law Enforcement, Cyber Crime Units, Digital Forensics Labs, Private Investigators, and Enterprise Security Teams.

## ⚠️ Important Forensic Rules

- **Never fabricate evidence**
- **Never create fake faces from blurry footage**
- **Never identify a person from blurry footage**
- **Never replace original evidence**
- **Always preserve original files**
- **Maintain chain of custody**
- **Store original and enhanced versions separately**
- **Log every enhancement operation**
- **Clearly mark AI-enhanced images**

## Tech Stack

### Frontend
- Next.js 15
- React 18
- TypeScript
- Tailwind CSS
- ShadCN UI (ready)
- Dark/Light Mode

### Backend
- Python FastAPI (AI Processing)
- Node.js NestJS (API Gateway)
- PostgreSQL 15
- Redis 7
- Celery Background Workers

### AI Providers
- OpenRouter ✓
- Groq ✓
- Gemini ✓
- OpenAI ✓
- Ollama (offline support) ✓

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Node.js 20+ (for local development)
- Python 3.11+ (for local development)

### Installation

1. **Clone and Setup**
```bash
cd cctv-forensic-platform
cp .env.example .env
```

2. **Configure Environment**
Edit `.env` file and add your API keys:
```env
OPENROUTER_API_KEY=your_key
GROQ_API_KEY=your_key
GEMINI_API_KEY=your_key
OPENAI_API_KEY=your_key
```

3. **Start All Services**
```bash
docker compose up -d
```

4. **Access Points**
- Frontend: http://localhost:3000
- API Gateway: http://localhost:8000
- AI Service: http://localhost:8001
- Swagger Docs: http://localhost:8001/docs
- API Gateway Health: http://localhost:8000/health

5. **Default Admin Credentials**
- Email: admin@cctv-forensic.local
- Password: Admin@12345678
- **⚠️ Change immediately after first login!**

## Project Structure

```
cctv-forensic-platform/
├── backend/                 # Python FastAPI AI Service
│   ├── app/
│   │   ├── api/            # REST API endpoints
│   │   ├── core/           # Configuration & security
│   │   ├── db/             # Database connection
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   ├── tasks/          # Celery tasks
│   │   └── utils/          # Utilities
│   ├── init-db.sql         # Database initialization
│   ├── requirements.txt
│   └── Dockerfile
├── api-gateway/            # Node.js NestJS API Gateway
│   ├── src/
│   │   ├── health/         # Health check endpoint
│   │   ├── main.ts         # Application entry
│   │   └── app.module.ts   # Main module
│   ├── package.json
│   ├── tsconfig.json
│   └── Dockerfile
├── frontend/               # Next.js Frontend
│   ├── src/
│   │   ├── app/            # App router pages
│   │   └── components/     # Reusable components
│   ├── package.json
│   ├── next.config.js
│   ├── tailwind.config.js
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Features

### Video Frame Extractor
- **Automatic Mode**: Extract by FPS, time interval, motion, person/vehicle detection
- **Manual Mode**: Professional video player with frame-by-frame control
- Remove duplicates, blurry frames
- Favorite frames, notes, tags

### Frame Analyzer
- Detect: Person, Face, Vehicle, Number Plate, Helmet, Bag, Weapon
- Auto-tracking (Person_001, Person_002, etc.)
- Timeline generation

### Frame Quality Analysis
- Blur, Brightness, Contrast, Noise scoring
- Pose, Occlusion, Face Visibility
- Auto-rank and select Top 20 best frames

### Forensic Image Enhancement
- Super Resolution, Deblur, Sharpen, Denoise
- Low-light Enhancement
- **Never hallucinate details**
- Full audit logging

### Forensic Composite Image
- Combine multiple frames of same person
- Align face/body
- Use ONLY visible information
- Quality & confidence scores

### OCR
- Vehicle Number Plates
- Sign Boards, Documents, ID Cards
- Timestamp extraction

### AI Chat
- Natural language investigation queries
- "Find person wearing white shirt"
- "Show best face of Person_003"
- "Generate report"

### Reports
- PDF, CSV, JSON export
- Timeline, Evidence, Best Frames
- Metadata, Enhancement logs

### Evidence Management
- SHA256/MD5 hash verification
- Chain of custody tracking
- Audit logging
- Secure storage

### Security
- JWT Authentication
- Refresh Tokens
- Two-Factor Authentication (TOTP)
- Role-Based Access Control (RBAC)
- Encrypted storage

### Subscription Plans
- Free, Basic, Professional, Enterprise
- Usage limits: Video length, Storage, AI Credits

## API Endpoints

### Authentication
- POST /api/v1/auth/register
- POST /api/v1/auth/login
- POST /api/v1/auth/refresh
- POST /api/v1/auth/logout
- POST /api/v1/auth/2fa/enable

### Cases
- GET /api/v1/cases
- POST /api/v1/cases
- GET /api/v1/cases/{id}
- PUT /api/v1/cases/{id}
- DELETE /api/v1/cases/{id}

### Evidence
- POST /api/v1/evidence/upload
- GET /api/v1/evidence
- GET /api/v1/evidence/{id}
- DELETE /api/v1/evidence/{id}

### Frames
- POST /api/v1/frames/extract
- GET /api/v1/frames/{evidence_id}
- POST /api/v1/frames/{id}/enhance

### Analysis
- POST /api/v1/analysis/detect
- POST /api/v1/analysis/track
- GET /api/v1/analysis/timeline/{case_id}

### Enhancement
- POST /api/v1/enhancement/super-resolution
- POST /api/v1/enhancement/deblur
- POST /api/v1/enhancement/composite

### AI Chat
- POST /api/v1/chat/message

### Reports
- POST /api/v1/reports/generate
- GET /api/v1/reports/{id}/download

### Admin
- GET /api/v1/admin/users
- GET /api/v1/admin/providers
- PUT /api/v1/admin/providers/{id}
- GET /api/v1/admin/analytics

## Development

### Local Backend Development
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### Local API Gateway Development
```bash
cd api-gateway
npm install
npm run start:dev
```

### Local Frontend Development
```bash
cd frontend
npm install
npm run dev
```

## Offline Support (Ollama)

Enable offline AI processing:
```bash
docker compose --profile ollama up -d
```

Supported models:
- Llama 3.1
- DeepSeek
- Gemma
- Qwen
- Mistral
- Phi

## Troubleshooting

### Database Connection Error
Ensure PostgreSQL is running:
```bash
docker compose ps postgres
```

Check logs:
```bash
docker compose logs postgres
```

### API Gateway Not Starting
Install dependencies:
```bash
cd api-gateway
npm install
```

### Frontend Build Error
Clear cache:
```bash
cd frontend
rm -rf node_modules .next
npm install
```

## License

Proprietary - All rights reserved

## Support

For support, contact: support@cctv-forensic.local
