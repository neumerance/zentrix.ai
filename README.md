# Zentrix AI

AI-Powered CCTV Monitoring System with real-time person detection, face recognition, vehicle tracking, licence plate OCR, and behavioural analysis.

## Architecture

Two-process monolithic architecture running on-premise:

- **Django Application** — REST API (Django Ninja), WebSocket (Channels), admin panel, Celery task workers
- **AI Inference Pipeline** — GPU-bound process handling RTSP stream ingestion, detection, tracking, and recognition

Both processes share PostgreSQL (+ pgvector) and Redis.

```mermaid
flowchart TD
    subgraph CLIENTS["Client Layer"]
        BR["Web Browser<br/>Vue 3 SPA"]
        MOB["Mobile Device<br/>FCM Push"]
    end

    subgraph DOCKER["Docker Compose — On-Premise Server"]
        NG["Nginx<br/>:80 / :443"]

        subgraph DJANGO["Django Application"]
            API["Django Ninja<br/>REST API"]
            WS["Django Channels<br/>WebSocket"]
            CEL["Celery Workers<br/>Alerts · Clips · Retention"]
            BEAT["Celery Beat<br/>Scheduler"]
        end

        subgraph AI["AI Inference Pipeline"]
            ING["Stream Ingestion<br/>PyAV · FFmpeg · NVDEC"]
            DET["Detection<br/>YOLOv8 · InsightFace<br/>PaddleOCR · BoT-SORT"]
        end

        PG[("PostgreSQL 16<br/>+ pgvector")]
        RD[("Redis 7+<br/>Cache · Broker · Streams")]
        GF["Grafana<br/>Dashboards"]
    end

    subgraph CAMERAS["Camera Network"]
        C1["Camera 1<br/>RTSP"]
        CN["Camera N<br/>RTSP"]
    end

    BR --> NG
    MOB --> NG
    NG --> API
    NG --> WS
    NG --> GF

    API --> PG
    API --> RD
    WS --> RD
    CEL --> PG
    CEL --> RD
    BEAT --> CEL

    C1 --> ING
    CN --> ING
    ING --> DET

    DET -->|Events| RD
    DET -->|Results| PG
    RD -->|Event Stream| CEL
    RD -->|Live Data| WS
```

## Tech Stack

| Layer | Technologies |
|---|---|
| Backend | Django 5, Django Ninja, Channels, Celery, PostgreSQL 16, pgvector, Redis 7 |
| Frontend | Vue 3, TypeScript, Vite 6, Pinia, Tailwind CSS 4, PrimeVue 4 |
| AI / ML | YOLOv8, InsightFace (SCRFD + ArcFace), PaddleOCR, BoT-SORT, ONNX Runtime |
| Infrastructure | Docker Compose, Nginx, NVIDIA Container Toolkit, Grafana, Prometheus |

## Prerequisites

- Docker Engine 24+
- Docker Compose v2 (plugin)
- NVIDIA Driver 535+ (for GPU inference)
- NVIDIA Container Toolkit (for GPU passthrough to Docker)

For development without a GPU, the AI pipeline runs in CPU-only mode.

## Quick Start

```bash
# Clone the repository
git clone <repo-url> zentrix
cd zentrix

# Copy environment template and fill in secrets
cp .env.example .env
# Edit .env — at minimum set POSTGRES_PASSWORD and DJANGO_SECRET_KEY

# Start all services (development mode)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build

# In a separate terminal, run migrations and create a superuser
docker compose exec django python manage.py migrate
docker compose exec django python manage.py createsuperuser
```

Once running:

| Service | URL |
|---|---|
| Vue frontend (Vite dev server) | http://localhost:5173 |
| Django API docs (OpenAPI) | http://localhost:8000/api/v1/docs |
| Django Admin | http://localhost:8000/admin/ |
| Grafana | http://localhost:3000 |

## Project Structure

```
zentrix/
├── zentrix/                 # Django project configuration
│   ├── settings/            # Split settings (base / dev / prod)
│   ├── urls.py              # API routing (Django Ninja)
│   ├── asgi.py              # ASGI app (Channels)
│   └── celery.py            # Celery configuration
├── apps/                    # Django applications
│   ├── cameras/             # Camera CRUD, RTSP config, health
│   ├── faces/               # Face enrollment, embeddings, matching
│   ├── vehicles/            # Plate watchlist, vehicle events
│   ├── behaviour/           # ROI zones, behaviour rules
│   ├── events/              # Event correlation, dedup, WebSocket
│   ├── alerts/              # SMS, push, webhook dispatch
│   ├── compliance/          # Audit logs, retention, RA 10173
│   └── users/               # Auth, RBAC (admin/operator/viewer/dpo)
├── ai/                      # AI inference pipeline (separate process)
│   ├── pipeline.py          # Main orchestrator
│   ├── ingestion.py         # PyAV RTSP stream reader
│   ├── preprocessing.py     # Motion detection, frame filtering
│   ├── detectors.py         # ONNX model inference
│   ├── trackers.py          # BoT-SORT object tracking
│   └── events.py            # Redis Stream event publisher
├── frontend/                # Vue 3 SPA
│   └── src/
│       ├── views/           # Page components
│       ├── components/      # Reusable UI components
│       ├── stores/          # Pinia state management
│       ├── api/             # Axios API client
│       ├── composables/     # Vue composables (WebSocket, auth)
│       └── i18n/            # English + Filipino translations
├── docker/                  # Dockerfiles and config
│   ├── web/                 # Django + Vue image
│   ├── ai/                  # CUDA + ML image
│   ├── postgres/            # PostgreSQL + pgvector
│   └── nginx/               # Reverse proxy config
├── storage/                 # Persistent data (volume mounts)
│   ├── media/               # Event snapshots, clips
│   ├── models/              # ONNX model files
│   ├── hls/                 # HLS stream segments
│   └── logs/                # Application logs
├── requirements/            # Python dependencies
├── docker-compose.yml       # Production composition
├── docker-compose.dev.yml   # Development overrides
└── .env.example             # Environment variable template
```

## Development

### Frontend (standalone)

```bash
cd frontend
npm install
npm run dev
```

The Vite dev server proxies `/api` and `/ws` requests to the Django backend.

### Backend (without Docker)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements/development.txt

# Set environment variables or use .env
export DJANGO_SETTINGS_MODULE=zentrix.settings.development

python manage.py migrate
python manage.py runserver
```

### Running Tests

```bash
# Django tests
docker compose exec django pytest

# Type checking (frontend)
cd frontend && npm run type-check
```

### Code Quality

```bash
# Python linting
ruff check .

# Python type checking
mypy .

# Frontend type checking
cd frontend && npm run type-check
```

## Docker Services

| Service | Image | Purpose |
|---|---|---|
| `django` | zentrix-web | API server (Gunicorn + Uvicorn) |
| `channels` | zentrix-web | WebSocket server (Daphne) |
| `celery-worker` | zentrix-web | Async task processing |
| `celery-beat` | zentrix-web | Periodic task scheduler |
| `ai-pipeline` | zentrix-ai | GPU inference pipeline |
| `postgres` | postgres:16 + pgvector | Primary database |
| `redis` | redis:7-alpine | Cache, broker, Channels layer |
| `nginx` | nginx:stable-alpine | Reverse proxy |
| `grafana` | grafana/grafana | Monitoring dashboards |

## Environment Variables

See [`.env.example`](.env.example) for the full list. Key variables:

| Variable | Required | Description |
|---|---|---|
| `DJANGO_SECRET_KEY` | Yes | Django secret key |
| `POSTGRES_PASSWORD` | Yes | Database password |
| `FACE_ENCRYPTION_KEY` | Yes (prod) | AES-256 key for face embedding encryption |
| `TWILIO_ACCOUNT_SID` | No | Twilio SMS alert integration |
| `FCM_CREDENTIALS_PATH` | No | Firebase push notification credentials |

## API Documentation

With the Django server running, visit `/api/v1/docs` for the interactive OpenAPI documentation. All endpoints are grouped by app:

- `/api/v1/cameras/` — Camera management
- `/api/v1/faces/` — Face enrollment and profiles
- `/api/v1/vehicles/` — Vehicle watchlist and events
- `/api/v1/behaviour/` — ROI zones and behaviour rules
- `/api/v1/events/` — Detection events
- `/api/v1/alerts/` — Alert configuration and history
- `/api/v1/compliance/` — Retention policies and audit logs
- `/api/v1/users/` — Authentication and user management

## Event Flow

```mermaid
sequenceDiagram
    participant CAM as IP Camera
    participant AI as AI Pipeline
    participant RD as Redis
    participant CEL as Celery Worker
    participant DB as PostgreSQL
    participant WS as Django Channels
    participant UI as Vue Dashboard

    CAM->>AI: RTSP stream
    AI->>AI: Detect · Track · Recognise
    AI->>RD: Publish event (Redis Stream)
    RD->>CEL: Consume event
    CEL->>CEL: Threshold · Cooldown · Dedup
    CEL->>DB: Persist event record
    CEL->>RD: Publish alert (Channels)
    RD->>WS: Forward to WebSocket
    WS->>UI: Push alert to dashboard

    alt High Priority
        CEL->>UI: SMS (Twilio) + Push (FCM)
    else Medium Priority
        CEL->>UI: Push (FCM)
    end
```

## Compliance

This system is designed for compliance with the **Data Privacy Act of 2012 (RA 10173)**:

- Face embeddings encrypted at rest (AES-256)
- Role-based access control with object-level permissions
- Immutable audit logging via `django-auditlog`
- Configurable data retention policies with automated enforcement
- Network isolation for biometric data (no outbound internet in production)

## License

Proprietary. All rights reserved.
