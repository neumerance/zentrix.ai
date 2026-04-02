# AI-Powered CCTV Monitoring System
## Technical Stack Specification

**Version:** 1.1
**Architecture:** Monolithic (Django + Vue)
**Classification:** Internal / Confidential

---

## 1. Architecture Overview

The system follows a monolithic architecture with two runtime processes: the **Django application** (web, API, business logic, task workers) and the **AI inference pipeline** (GPU-bound, runs as a standalone process). Both share PostgreSQL and Redis.

```mermaid
flowchart TD
    subgraph CLIENTS["Client Layer"]
        BR[Web Browser\nVue 3 SPA]
        MOB[Mobile Device\nFCM Push]
        EXT[External System\nWebhook Consumer]
    end

    subgraph PROXY["Reverse Proxy"]
        NG[Nginx\nSSL · Static · WebSocket]
    end

    subgraph DJANGO["Django Monolith"]
        API[Django Ninja\nREST API]
        WS[Django Channels\nWebSocket]
        ADMIN[Django Admin\nCamera · Faces · Watchlist]
        CEL[Celery Workers\nAlerts · Clips · Retention]
        BEAT[Celery Beat\nScheduled Jobs]
    end

    subgraph AI["AI Inference Pipeline — Separate Process"]
        ING[Stream Ingestion\nPyAV · FFmpeg · NVDEC]
        FP[Frame Processing\nOpenCV · MOG2 · Batching]
        DET[Detection\nYOLOv8 · InsightFace\nPaddleOCR · BoT-SORT]
    end

    subgraph DATA["Data Layer"]
        PG[(PostgreSQL 16\n+ pgvector)]
        RD[(Redis 7+\nCache · Broker\nChannels · Streams)]
        FS[(Local Filesystem\nSnapshots · Clips\nThumbnails)]
    end

    subgraph CAMERAS["Camera Network"]
        C1[Camera 1\nRTSP]
        C2[Camera 2\nRTSP]
        CN[Camera N\nRTSP]
    end

    BR --> NG
    MOB --> NG
    EXT --> NG
    NG --> API
    NG --> WS
    NG --> ADMIN

    API --> PG
    API --> RD
    WS --> RD
    CEL --> PG
    CEL --> RD
    CEL --> FS
    BEAT --> CEL

    C1 --> ING
    C2 --> ING
    CN --> ING
    ING --> FP
    FP --> DET

    DET -->|Events| RD
    DET -->|Results| PG
    DET -->|Media| FS
    RD -->|Event Stream| CEL
    RD -->|Live Data| WS
```

---

## 2. Process Architecture

The system runs as two separate OS-level processes sharing the same data stores. This separation ensures GPU inference never blocks web requests, and vice versa.

```mermaid
flowchart LR
    subgraph PROC1["Process 1 — Django Application"]
        direction TB
        GUN[Gunicorn + Uvicorn\nASGI Server]
        GUN --> DJ[Django\nHTTP + WebSocket]
        DJ --> CW[Celery Workers\nx4 processes]
        DJ --> CB[Celery Beat\nScheduler]
    end

    subgraph PROC2["Process 2 — AI Pipeline"]
        direction TB
        PM[Pipeline Manager\nPython Process]
        PM --> SI[Stream Ingestion\nN camera threads]
        PM --> FE[Frame Processing\nCPU pre-filter]
        PM --> INF[GPU Inference\nONNX Runtime]
    end

    subgraph SHARED["Shared Infrastructure"]
        PG[(PostgreSQL 16\n+ pgvector)]
        RD[(Redis 7+)]
    end

    PROC1 <--> PG
    PROC1 <--> RD
    PROC2 <--> PG
    PROC2 <--> RD
```

---

## 3. Backend Stack

### 3.1 Framework & Core

| Component | Technology | Purpose |
|---|---|---|
| Framework | Django 5.x | Web framework, ORM, admin, auth, migrations |
| API layer | Django Ninja 1.x | REST API with Pydantic validation, auto-generated OpenAPI docs |
| ASGI server | Uvicorn + Gunicorn | Production server — `gunicorn -k uvicorn.workers.UvicornWorker` |
| WebSocket | Django Channels 4.x | Real-time alert push, live feed overlay data |
| Task queue | Celery 5.x | Async task processing — alert dispatch, clip extraction, retention |
| Scheduler | Celery Beat | Periodic tasks — data cleanup, health checks, reports |
| Cache / broker | Redis 7+ (`django-redis`) | Celery broker, Channels layer, cooldown timers, dedup, rate limiting |

### 3.2 Database & Storage

| Component | Technology | Purpose |
|---|---|---|
| Primary database | PostgreSQL 16 | Event records, camera config, user management, audit logs |
| Vector search | pgvector (`django-pgvector`) | 512-d face embedding storage and cosine similarity search |
| Media storage | Local filesystem | Event snapshots, video clips, continuous thumbnails |
| Encryption at rest | Application-level AES-256 | Face embeddings encrypted before storage (RA 10173) |

### 3.3 Auth & Compliance

| Component | Technology | Purpose |
|---|---|---|
| Authentication | Django auth + JWT | Built-in user model, session management, API token auth |
| RBAC | Django permissions + `django-guardian` | Role-based and object-level permissions |
| Audit logging | `django-auditlog` | Immutable model change tracking for RA 10173 compliance |
| CORS | `django-cors-headers` | Cross-origin requests from Vue frontend |

### 3.4 Django Application Structure

```
zentrix/
├── manage.py
├── zentrix/                     # Project configuration
│   ├── settings/
│   │   ├── base.py              # Shared settings
│   │   ├── development.py       # Dev overrides
│   │   └── production.py        # Production overrides
│   ├── urls.py                  # Root URL configuration
│   ├── asgi.py                  # ASGI application (Channels)
│   └── celery.py                # Celery configuration
├── apps/
│   ├── cameras/                 # Camera CRUD, RTSP config, health monitoring
│   ├── faces/                   # Face enrollment, embedding storage, matching
│   ├── vehicles/                # Plate watchlist, vehicle event records
│   ├── behaviour/               # ROI zones, behaviour rules configuration
│   ├── events/                  # Event correlation, dedup, cooldown, priority
│   ├── alerts/                  # SMS (Twilio), push (FCM), webhook dispatch
│   ├── compliance/              # Audit logs, retention policies, DPO reports
│   └── users/                   # User management, RBAC, authentication
├── ai/                          # AI inference pipeline (separate process)
│   ├── pipeline.py              # Main pipeline orchestrator
│   ├── ingestion.py             # PyAV/FFmpeg stream handling
│   ├── preprocessing.py         # Motion filter, decimation, batching
│   ├── detectors.py             # YOLOv8, InsightFace, PaddleOCR wrappers
│   ├── trackers.py              # BoT-SORT integration
│   ├── events.py                # Event emission to Redis Streams
│   └── models/                  # ONNX model files
├── frontend/                    # Vue 3 SPA (see Section 4)
├── docker/                      # Docker build contexts (see Section 6.2)
│   ├── web/
│   │   └── Dockerfile           # zentrix-web image (Django + Vue)
│   ├── ai/
│   │   └── Dockerfile           # zentrix-ai image (CUDA + ML)
│   ├── postgres/
│   │   ├── Dockerfile           # PostgreSQL 16 + pgvector
│   │   └── init.sql             # DB init + pgvector extension
│   └── nginx/
│       ├── nginx.conf           # Main Nginx config
│       └── conf.d/
│           └── default.conf     # Site config (proxy, WS, HLS, static)
├── storage/                     # Persistent data (Docker volume mounts)
│   ├── media/                   # Event snapshots, clips, thumbnails
│   ├── models/                  # ONNX model files
│   ├── hls/                     # HLS stream segments
│   └── logs/                    # Application logs
├── requirements/
│   ├── base.txt                 # Shared Python dependencies
│   ├── production.txt           # Production-only
│   └── development.txt          # Dev-only (linting, testing)
├── docker-compose.yml           # Production composition
├── docker-compose.dev.yml       # Development overrides
├── .dockerignore
├── .env.example                 # Environment variable template
└── .gitignore
```

### 3.5 Key Python Dependencies

```
# Framework
django>=5.1
django-ninja>=1.3
channels>=4.1
channels-redis>=4.2

# Database
psycopg[binary]>=3.2
django-pgvector>=0.3

# Task Queue
celery>=5.4
redis>=5.0

# Auth & Security
django-guardian>=2.4
django-cors-headers>=4.4
PyJWT>=2.9
cryptography>=43.0
bcrypt>=4.2

# Compliance
django-auditlog>=3.0

# Cache
django-redis>=5.4

# Server
uvicorn>=0.30
gunicorn>=22.0

# AI Pipeline
ultralytics>=8.2
insightface>=0.7
paddleocr>=2.8
onnxruntime-gpu>=1.19
opencv-python-headless>=4.10
av>=12.0
numpy>=1.26
scikit-learn>=1.5

# Alerting
twilio>=9.3
firebase-admin>=6.5
httpx>=0.27

# Camera
python-onvif-zeep>=3.1

# Utilities
structlog>=24.4
Pillow>=10.4
python-dotenv>=1.0
```

---

## 4. Frontend Stack

### 4.1 Core Technologies

| Component | Technology | Purpose |
|---|---|---|
| Framework | Vue 3 (Composition API) | SPA with TypeScript |
| Build tool | Vite 6 | Fast builds, HMR, ESM-native |
| State management | Pinia | Official Vue state management |
| Router | Vue Router 4 | Client-side routing with auth guards |
| HTTP client | Axios | API requests with interceptors for auth |
| i18n | vue-i18n | Filipino / English bilingual support |
| CSS framework | Tailwind CSS 4 | Utility-first styling |

### 4.2 UI & Visualisation

| Component | Technology | Purpose |
|---|---|---|
| Component library | PrimeVue 4 | DataTable, Calendar, Dialog, Toast — 90+ components |
| Video playback | HLS.js | Live RTSP → HLS stream playback |
| AI overlay | HTML5 Canvas | Bounding box and label overlay on video feeds |
| ROI editor | vue-konva (Konva.js) | Polygon drawing/editing for restricted zones |
| Charts / analytics | Grafana (embedded) | Event trends, detection stats, system metrics |
| Data fetching | TanStack Query for Vue | Caching, pagination, background refetching |

### 4.3 Frontend Structure

```
frontend/
├── index.html
├── vite.config.ts
├── tsconfig.json
├── tailwind.config.ts
├── package.json
└── src/
    ├── main.ts                  # App entry point
    ├── App.vue                  # Root component
    ├── router/
    │   └── index.ts             # Route definitions + guards
    ├── stores/
    │   ├── auth.ts              # Authentication state
    │   ├── cameras.ts           # Camera list and status
    │   ├── events.ts            # Event timeline state
    │   └── alerts.ts            # Active alerts state
    ├── api/
    │   ├── client.ts            # Axios instance + interceptors
    │   ├── cameras.ts           # Camera API calls
    │   ├── events.ts            # Event API calls
    │   ├── faces.ts             # Face enrollment API calls
    │   └── vehicles.ts          # Watchlist API calls
    ├── composables/
    │   ├── useWebSocket.ts      # WebSocket connection for live alerts
    │   ├── useAuth.ts           # Auth logic
    │   └── useI18n.ts           # Language toggle helper
    ├── views/
    │   ├── LiveFeed.vue         # Multi-camera grid with AI overlay
    │   ├── EventTimeline.vue    # Searchable/filterable event history
    │   ├── EventDetail.vue      # Snapshot, clip playback, metadata
    │   ├── AlertPanel.vue       # Alert management (ack, escalate, dismiss)
    │   ├── FaceDatabase.vue     # Face enrollment and management
    │   ├── Watchlist.vue        # Vehicle plate watchlist
    │   ├── ROIEditor.vue        # Zone polygon editor
    │   ├── SystemHealth.vue     # Camera, GPU, pipeline metrics
    │   ├── Settings.vue         # System configuration
    │   └── Login.vue            # Authentication
    ├── components/
    │   ├── CameraGrid.vue       # N×N camera tile layout
    │   ├── VideoPlayer.vue      # HLS player with canvas overlay
    │   ├── EventCard.vue        # Event summary card
    │   ├── AlertBadge.vue       # Priority-coloured alert indicator
    │   └── PolygonDrawer.vue    # Konva-based polygon tool
    └── i18n/
        ├── en.json              # English translations
        └── fil.json             # Filipino translations
```

---

## 5. AI / ML Stack

### 5.1 Model Inventory

| Model | Task | Framework | Runtime | Precision |
|---|---|---|---|---|
| YOLOv8m | Person detection | Ultralytics | ONNX Runtime (CUDA) | fp16 |
| YOLOv8m | Vehicle detection | Ultralytics | ONNX Runtime (CUDA) | fp16 |
| SCRFD | Face detection + alignment | InsightFace | ONNX Runtime (CUDA) | fp16 |
| ArcFace (`buffalo_l`) | Face embedding (512-d) | InsightFace | ONNX Runtime (CUDA) | fp16 |
| YOLOv8m-pose | Pose estimation (17 keypoints) | Ultralytics | ONNX Runtime (CUDA) | fp16 |
| MoViNet-A2 | Action classification (optional) | PyTorch | ONNX Runtime (CUDA) | fp16 |
| YOLOv8n (fine-tuned) | PH plate detection | Ultralytics | ONNX Runtime (CUDA) | fp16 |
| PP-OCRv4 | Plate text extraction | PaddleOCR | ONNX Runtime (CUDA) | fp16 |
| EfficientNet-B3 | Vehicle make/model | PyTorch (VMMRdb) | ONNX Runtime (CUDA) | fp16 |

### 5.2 Inference Pipeline Flow

```mermaid
flowchart TD
    CAM[IP Cameras\nRTSP Streams] --> ING[Stream Ingestion\nPyAV + FFmpeg NVDEC]

    ING --> MOT{Motion\nDetected?}
    MOT -->|No| SKIP[Skip Frame\nCPU-only — saves GPU]
    MOT -->|Yes| DEC[Frame Decimation\n5–10 fps target]

    DEC --> BATCH[Batch Frames\nN cameras → single GPU pass]

    BATCH --> YOLO[YOLOv8\nPerson + Vehicle Detection]

    YOLO --> PDET[Person Crops]
    YOLO --> VDET[Vehicle Crops]

    PDET --> FACE[SCRFD → ArcFace\nDetect · Align · Embed]
    PDET --> POSE[YOLOv8-pose\n17 Keypoints]

    FACE --> MATCH{pgvector\nCosine Search}
    MATCH -->|≥ 0.65| KNOWN[Known Person Tag]
    MATCH -->|< 0.65| UNKNOWN[Unknown · Cluster]

    POSE --> RULES[Behaviour Rules\nIntrusion · Loitering\nAggression]

    VDET --> TRACK[BoT-SORT\nPersistent Track ID]
    TRACK --> PLATE[YOLOv8n → PP-OCRv4\nPlate Detection + OCR]
    TRACK --> VMAKE[EfficientNet-B3\nMake · Model · Type]

    PLATE --> WLST{Watchlist\nMatch?}
    WLST -->|Yes| WALERT[High Priority Event]
    WLST -->|No| VLOG[Vehicle Log Entry]

    KNOWN --> RS[Redis Stream\nEvent Emission]
    UNKNOWN --> RS
    RULES --> RS
    WALERT --> RS
    VLOG --> RS
    VMAKE --> RS
```

### 5.3 Tracking — BoT-SORT

The system uses **BoT-SORT** instead of DeepSORT for object tracking.

| Aspect | DeepSORT (Original Proposal) | BoT-SORT (Recommended) |
|---|---|---|
| Motion model | Kalman filter | Kalman filter + camera motion compensation |
| Appearance | Separate Re-ID CNN (extra GPU load) | Fused Re-ID with lower overhead |
| Accuracy | MOTA ~60% on MOT17 | MOTA ~77% on MOT17 |
| Integration | Standalone library | Built into Ultralytics — zero extra setup |
| GPU overhead | High (Re-ID per detection per frame) | Lower (shared feature extraction) |

### 5.4 Model Runtime Strategy

```mermaid
flowchart LR
    MODELS[AI Models\nPyTorch · PaddlePaddle] --> EXPORT[ONNX Export\nStandardised format]

    EXPORT --> PRIMARY[ONNX Runtime\nCUDA Execution Provider]
    EXPORT --> OPTIONAL[TensorRT\nOptional — GPU-specific]

    PRIMARY --> DEPLOY[Production Deployment\nAll GPU architectures]
    OPTIONAL --> DEPLOY

    style PRIMARY fill:#2d6a4f,color:#fff
    style OPTIONAL fill:#6c757d,color:#fff
```

**ONNX Runtime** is the primary inference runtime. All models are exported to ONNX format and run via the CUDA execution provider. **TensorRT** is an optional optimisation applied only to the hottest models (YOLOv8 person/vehicle detection) where the 20–30% speedup justifies the added complexity of GPU-architecture-specific engine builds.

---

## 6. Infrastructure Stack

### 6.1 Server Components

| Component | Technology | Purpose |
|---|---|---|
| Operating system | Ubuntu 22.04 LTS | Proven NVIDIA driver compatibility |
| GPU drivers | NVIDIA 535+ (stable) | Required for NVDEC and CUDA inference |
| CUDA toolkit | CUDA 12.x | GPU compute runtime |
| Reverse proxy | Nginx | SSL termination, static assets, WebSocket proxy |
| Containerisation | Docker + Docker Compose | Reproducible deployment with NVIDIA Container Toolkit |

### 6.2 Docker & Containerisation

Docker Compose is the deployment standard for this system. It solves the hardest operational problem — reproducing a working NVIDIA + CUDA + FFmpeg + Python ML + PostgreSQL + pgvector environment reliably across deployment sites.

#### 6.2.1 Why Docker

| Concern | Without Docker | With Docker |
|---|---|---|
| NVIDIA + CUDA + cuDNN + FFmpeg setup | Full day of manual install, version conflict debugging | `docker compose up` — pre-built, tested images |
| Multi-site deployment | Each server provisioned manually, drift inevitable | Same images everywhere — only GPU model and camera config change per site |
| Dependency isolation | Python ML packages conflict with Django packages | AI pipeline and Django run in separate containers with independent dependencies |
| Reproducibility | "Works on my machine" risk | Identical environment from dev to production |
| GPU access | Native only | NVIDIA Container Toolkit — native CUDA performance, zero overhead |

#### 6.2.2 Container Architecture

The system uses **two Docker images** reused across **eight services**. This keeps the build simple while allowing independent scaling of each concern.

```mermaid
flowchart TD
    subgraph IMAGES["Docker Images — Built Once"]
        IMG_WEB["zentrix-web\nDjango + Python deps\nVue static assets"]
        IMG_AI["zentrix-ai\nCUDA base image\nAI/ML Python deps\nONNX models"]
        IMG_PG["postgres:16\nOfficial + pgvector"]
        IMG_RD["redis:7-alpine\nOfficial"]
        IMG_NG["nginx:stable-alpine\nOfficial"]
        IMG_GF["grafana/grafana:latest\nOfficial"]
    end

    subgraph SERVICES["Docker Compose Services"]
        direction TB
        S_NG["nginx\n↳ nginx:stable-alpine"]
        S_DJ["django\n↳ zentrix-web"]
        S_CH["channels\n↳ zentrix-web"]
        S_CW["celery-worker\n↳ zentrix-web"]
        S_CB["celery-beat\n↳ zentrix-web"]
        S_AI["ai-pipeline\n↳ zentrix-ai\n⚡ GPU access"]
        S_PG["postgres\n↳ postgres:16"]
        S_RD["redis\n↳ redis:7-alpine"]
        S_GF["grafana\n↳ grafana/grafana"]
    end

    IMG_WEB --> S_DJ
    IMG_WEB --> S_CH
    IMG_WEB --> S_CW
    IMG_WEB --> S_CB
    IMG_AI --> S_AI
    IMG_PG --> S_PG
    IMG_RD --> S_RD
    IMG_NG --> S_NG
    IMG_GF --> S_GF
```

#### 6.2.3 Service Definitions

| Service | Image | Replicas | GPU | Ports | Purpose |
|---|---|---|---|---|---|
| `nginx` | `nginx:stable-alpine` | 1 | No | 80, 443 | Reverse proxy, SSL, static assets, WebSocket, HLS |
| `django` | `zentrix-web` | 1 | No | 8000 (internal) | Django API + admin via Gunicorn/Uvicorn |
| `channels` | `zentrix-web` | 1 | No | — | Django Channels ASGI worker for WebSocket |
| `celery-worker` | `zentrix-web` | 1 (4 concurrency) | No | — | Async tasks — alerts, clips, retention |
| `celery-beat` | `zentrix-web` | 1 | No | — | Periodic task scheduler |
| `ai-pipeline` | `zentrix-ai` | 1 | **Yes** | — | AI inference — stream ingestion, detection, tracking |
| `postgres` | `postgres:16` + pgvector | 1 | No | 5432 (internal) | Primary database + vector search |
| `redis` | `redis:7-alpine` | 1 | No | 6379 (internal) | Cache, broker, Channels layer, Streams |
| `grafana` | `grafana/grafana` | 1 | No | 3000 (internal) | Analytics dashboards, system monitoring |

#### 6.2.4 GPU Passthrough

The AI pipeline container requires full NVIDIA GPU access via the **NVIDIA Container Toolkit** (`nvidia-container-toolkit`). This provides native CUDA performance with zero overhead.

```yaml
# ai-pipeline service GPU configuration
ai-pipeline:
  image: zentrix-ai
  runtime: nvidia
  shm_size: '4g'
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: all
            capabilities: [gpu, video]
  environment:
    - NVIDIA_VISIBLE_DEVICES=all
    - NVIDIA_DRIVER_CAPABILITIES=compute,utility,video
```

**Key configuration:**

| Setting | Value | Reason |
|---|---|---|
| `runtime` | `nvidia` | Enables NVIDIA Container Toolkit GPU passthrough |
| `shm_size` | `4g` | FFmpeg NVDEC and multi-camera frame buffering require large shared memory (default 64MB is insufficient) |
| `capabilities` | `[gpu, video]` | `gpu` for CUDA compute, `video` for NVDEC hardware decoding |
| `NVIDIA_DRIVER_CAPABILITIES` | `compute,utility,video` | `compute` for ONNX Runtime, `utility` for nvidia-smi, `video` for NVDEC |

#### 6.2.5 Volume Mounts

Persistent data is stored on the host filesystem via Docker volumes. Container destruction does not result in data loss.

| Volume | Host Path | Container Mount | Service | Purpose |
|---|---|---|---|---|
| `pg_data` | Named volume | `/var/lib/postgresql/data` | postgres | Database files |
| `redis_data` | Named volume | `/data` | redis | Redis persistence (AOF) |
| `media` | `./storage/media` | `/app/media` | django, celery-worker, ai-pipeline | Event snapshots, clips, thumbnails |
| `models` | `./storage/models` | `/app/models` | ai-pipeline | ONNX model files |
| `hls` | `./storage/hls` | `/app/hls` | ai-pipeline, nginx | HLS stream segments |
| `logs` | `./storage/logs` | `/app/logs` | All services | Application logs |
| `grafana_data` | Named volume | `/var/lib/grafana` | grafana | Grafana dashboards and config |
| `nginx_certs` | `./certs` | `/etc/nginx/certs` | nginx | SSL certificates |

#### 6.2.6 Networking

All services communicate over a single Docker bridge network. Only Nginx exposes ports to the host.

```mermaid
flowchart LR
    subgraph HOST["Host Network"]
        P80["Port 80 / 443"]
    end

    subgraph DOCKER_NET["Docker Bridge Network — zentrix-net"]
        NG["nginx\n:80 :443 → host"]
        DJ["django\n:8000"]
        CH["channels\n:8001"]
        AI["ai-pipeline"]
        PG["postgres\n:5432"]
        RD["redis\n:6379"]
        GF["grafana\n:3000"]
        CW["celery-worker"]
        CB["celery-beat"]
    end

    subgraph CAM_NET["Camera VLAN"]
        C1["Camera 1"]
        C2["Camera N"]
    end

    P80 <--> NG
    NG --> DJ
    NG --> CH
    NG --> GF
    DJ --> PG
    DJ --> RD
    CH --> RD
    CW --> PG
    CW --> RD
    CB --> RD
    AI --> PG
    AI --> RD
    C1 --> AI
    C2 --> AI
```

**Network rules:**

- Only `nginx` binds to host ports (80, 443)
- All inter-service communication uses Docker DNS (service names as hostnames)
- The `ai-pipeline` container needs access to the camera VLAN — use `network_mode: host` or add the camera subnet to the Docker network
- No containers have outbound internet access in production (RA 10173 biometric data isolation)

#### 6.2.7 Docker Image Strategy

**`zentrix-web`** — Django application image:

```dockerfile
# Multi-stage build
FROM python:3.12-slim AS builder
# Install Python deps, build Vue frontend

FROM python:3.12-slim AS runtime
# Copy deps + built frontend assets
# Entrypoint: gunicorn / celery / daphne (per service)
```

**`zentrix-ai`** — AI inference pipeline image:

```dockerfile
# Based on NVIDIA CUDA image for GPU support
FROM nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04 AS runtime
# Install Python 3.12, FFmpeg (NVDEC-enabled), AI/ML deps
# Copy ONNX models
# Entrypoint: python -m ai.pipeline
```

**`postgres:16` + pgvector** — Custom PostgreSQL image:

```dockerfile
FROM postgres:16
# Compile and install pgvector extension
RUN apt-get update && apt-get install -y postgresql-16-pgvector
```

#### 6.2.8 Docker Files in Project

```
zentrix/
├── docker/
│   ├── web/
│   │   └── Dockerfile           # zentrix-web image (Django + Vue)
│   ├── ai/
│   │   └── Dockerfile           # zentrix-ai image (CUDA + ML)
│   ├── postgres/
│   │   ├── Dockerfile           # PostgreSQL 16 + pgvector
│   │   └── init.sql             # Initial DB setup + pgvector extension
│   └── nginx/
│       ├── nginx.conf           # Main Nginx config
│       └── conf.d/
│           └── default.conf     # Site config (proxy, WebSocket, HLS, static)
├── docker-compose.yml           # Production composition
├── docker-compose.dev.yml       # Development overrides (hot reload, debug)
├── .dockerignore
└── .env.example                 # Environment variable template
```

#### 6.2.9 Environment Configuration

All service configuration is via environment variables (`.env` file). Secrets are never baked into images.

```
# .env.example — Template for deployment

# Django
DJANGO_SECRET_KEY=
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=zentrix.local

# Database
POSTGRES_DB=zentrix
POSTGRES_USER=zentrix
POSTGRES_PASSWORD=
POSTGRES_HOST=postgres
POSTGRES_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/1
CHANNELS_REDIS_URL=redis://redis:6379/2

# AI Pipeline
AI_INFERENCE_FPS=10
AI_MOTION_THRESHOLD=0.02
AI_BATCH_SIZE=8
AI_MODEL_PATH=/app/models

# Alerting
TWILIO_ACCOUNT_SID=
TWILIO_AUTH_TOKEN=
TWILIO_FROM_NUMBER=
FCM_CREDENTIALS_PATH=/app/config/fcm.json

# Encryption (RA 10173)
FACE_ENCRYPTION_KEY=

# Media storage
MEDIA_ROOT=/app/media
HLS_ROOT=/app/hls
```

#### 6.2.10 What NOT to Use

| Technology | Why Not |
|---|---|
| **Kubernetes** | Single-server on-premise deployment. K8s adds massive complexity for zero benefit. Docker Compose is the right orchestration level. |
| **Docker Swarm** | No multi-node requirement. Single `docker-compose.yml` is sufficient. |
| **Bare metal (no containers)** | Dependency chain (CUDA + FFmpeg + Python ML + pgvector) is too fragile to reproduce manually across sites. |

### 6.3 Deployment Architecture

```mermaid
flowchart TD
    subgraph SERVER["On-Premise Server — Ubuntu 22.04 LTS"]
        subgraph HOST_DEPS["Host-Level Dependencies — Installed on Bare Metal"]
            DRIVER[NVIDIA Driver 535+]
            NCT[NVIDIA Container Toolkit]
            DOCK[Docker Engine + Compose]
        end

        subgraph DOCKER["Docker Compose — zentrix-net"]
            NG[nginx\nPort 443 / 80\n↳ nginx:stable-alpine]
            DJ[django\nPort 8000\n↳ zentrix-web]
            CH[channels\nWebSocket\n↳ zentrix-web]
            CW[celery-worker\nx4 concurrency\n↳ zentrix-web]
            CB[celery-beat\nScheduler\n↳ zentrix-web]
            AI[ai-pipeline\n⚡ GPU · shm 4G\n↳ zentrix-ai]
            PG[postgres\n+ pgvector\n↳ postgres:16]
            RD[redis\n↳ redis:7-alpine]
            GF[grafana\n↳ grafana/grafana]
        end

        GPU[NVIDIA GPU\nCUDA 12.x · NVDEC]
        DISK[Local Storage\nVolume Mounts\nMedia · Models · Logs]
    end

    subgraph NET["Camera Network — VLAN Isolated"]
        C1[Camera 1]
        C2[Camera 2]
        CN[Camera N]
    end

    DRIVER --> NCT
    NCT --> AI

    NG --> DJ
    NG --> CH
    NG --> GF
    DJ --> PG
    DJ --> RD
    CH --> RD
    CW --> PG
    CW --> RD
    CW --> DISK
    CB --> CW
    AI --> PG
    AI --> RD
    AI --> GPU
    AI --> DISK

    C1 --> AI
    C2 --> AI
    CN --> AI
```

**Host-level requirements (bare metal only — everything else is containerised):**

| Dependency | Version | Notes |
|---|---|---|
| Ubuntu | 22.04 LTS | Base operating system |
| NVIDIA Driver | 535+ | GPU driver — must match GPU hardware |
| NVIDIA Container Toolkit | Latest | Enables GPU passthrough to Docker containers |
| Docker Engine | 24+ | Container runtime |
| Docker Compose | v2 (plugin) | Multi-container orchestration |

Three packages on the host. Everything else lives inside containers.

### 6.4 Monitoring & Observability

| Component | Technology | Purpose |
|---|---|---|
| Metrics collection | Prometheus + node_exporter | CPU, memory, disk metrics |
| GPU monitoring | DCGM Exporter | GPU utilisation, VRAM, temperature via NVML |
| Custom metrics | Prometheus Python client | Pipeline fps, queue depth, inference latency |
| Dashboards | Grafana | Operational dashboards — reused for analytics panels |
| Logging | structlog → stdout → journald | Structured JSON logging, queryable via `journalctl` |

---

## 7. Communication Flow

### 7.1 Real-Time Event Flow

```mermaid
sequenceDiagram
    participant CAM as IP Camera
    participant AI as AI Pipeline
    participant RD as Redis
    participant CEL as Celery Worker
    participant DB as PostgreSQL
    participant WS as Django Channels
    participant VUE as Vue Dashboard
    participant SMS as Twilio SMS
    participant FCM as Firebase Push

    CAM->>AI: RTSP stream
    AI->>AI: Detect · Track · Recognise
    AI->>RD: Publish event (Redis Stream)
    RD->>CEL: Consume event

    CEL->>CEL: Threshold check
    CEL->>RD: Cooldown check (TTL key)
    CEL->>CEL: Dedup check
    CEL->>CEL: Priority classification

    CEL->>DB: Persist event record
    CEL->>RD: Publish alert (Channels)
    RD->>WS: Forward to WebSocket
    WS->>VUE: Push alert to dashboard

    alt High Priority
        CEL->>SMS: Send SMS (Twilio)
        CEL->>FCM: Send push notification
    else Medium Priority
        CEL->>FCM: Send push notification
    end
```

### 7.2 Live Feed Data Flow

```mermaid
sequenceDiagram
    participant CAM as IP Camera
    participant AI as AI Pipeline
    participant FFM as FFmpeg (HLS)
    participant NG as Nginx
    participant VUE as Vue Dashboard
    participant RD as Redis
    participant WS as Django Channels

    CAM->>AI: RTSP stream
    AI->>AI: Run detection models
    AI->>RD: Publish overlay data\n(bounding boxes, labels)

    CAM->>FFM: RTSP stream (parallel)
    FFM->>NG: HLS segments (.m3u8 + .ts)
    NG->>VUE: Serve HLS stream

    RD->>WS: Forward overlay data
    WS->>VUE: WebSocket push

    VUE->>VUE: Render HLS video\n+ Canvas overlay
```

---

## 8. Alerting Stack

### 8.1 Alert Channels

| Channel | Technology | Trigger | Notes |
|---|---|---|---|
| SMS | Twilio SDK | High priority events | PH phone number support, delivery status tracking |
| Push notification | Firebase Cloud Messaging (FCM) | High + Medium priority | Requires companion mobile app or PWA |
| Webhook | httpx (async) | Configurable per event type | Supports API key, Bearer token, HMAC auth |
| Dashboard | Django Channels WebSocket | All events | Real-time push — no polling |

### 8.2 Alert Routing

```mermaid
flowchart LR
    EVT[Detection Event] --> THR{Confidence\n≥ threshold?}
    THR -->|No| DROP[Discard]
    THR -->|Yes| COOL{Cooldown\nactive?}
    COOL -->|Yes| DROP
    COOL -->|No| DUP{Duplicate?}
    DUP -->|Yes| DROP
    DUP -->|No| PRI{Priority}

    PRI -->|High| H[SMS + Push + Dashboard]
    PRI -->|Medium| M[Push + Dashboard]
    PRI -->|Low| L[Dashboard Log Only]

    H --> CELERY[Celery Task Queue]
    M --> CELERY
    L --> DB[(PostgreSQL)]

    CELERY --> TWILIO[Twilio SMS]
    CELERY --> FCM[Firebase Push]
    CELERY --> HOOK[Webhook]
    CELERY --> CHANN[Django Channels\nWebSocket Push]
    CELERY --> DB
```

---

## 9. Data Flow Summary

```mermaid
flowchart TD
    subgraph INPUT["Data Sources"]
        CAMS[IP Cameras\nRTSP / ONVIF]
        ADMIN_IN[Admin Input\nFace photos · Watchlist\nROI zones · Config]
    end

    subgraph PROCESS["Processing"]
        AI[AI Inference Pipeline\nDetection · Recognition\nTracking · OCR]
        DJANGO[Django Application\nEvent correlation\nBusiness logic · API]
        CELERY[Celery Workers\nAlert dispatch\nClip extraction\nData retention]
    end

    subgraph STORE["Storage"]
        PG[(PostgreSQL 16\npgvector\nEvents · Faces\nConfig · Audit)]
        RD[(Redis 7+\nCache · Broker\nCooldowns · Streams)]
        FS[(Filesystem\nSnapshots · Clips\nThumbnails)]
    end

    subgraph OUTPUT["Outputs"]
        DASH[Vue Dashboard\nLive feeds · Events\nAlerts · Analytics]
        SMS_OUT[SMS Alerts\nTwilio]
        PUSH_OUT[Push Notifications\nFirebase FCM]
        HOOK_OUT[Webhooks\nThird-party systems]
        GRAFANA[Grafana\nAnalytics panels]
    end

    CAMS --> AI
    ADMIN_IN --> DJANGO
    AI --> RD
    AI --> PG
    AI --> FS
    RD --> DJANGO
    DJANGO --> PG
    DJANGO --> RD
    DJANGO --> CELERY
    CELERY --> PG
    CELERY --> FS
    CELERY --> SMS_OUT
    CELERY --> PUSH_OUT
    CELERY --> HOOK_OUT
    DJANGO --> DASH
    PG --> GRAFANA
    RD --> DASH
```

---

## 10. Stack Divergences from System Proposal v1.0

The following changes were made from the original System Proposal to optimise for the monolithic Django + Vue architecture.

| Area | System Proposal v1.0 | This Specification | Rationale |
|---|---|---|---|
| Backend framework | FastAPI | **Django 5.x + Django Ninja** | Monolithic approach — Django provides ORM, migrations, admin, auth, RBAC as built-in features |
| Frontend framework | React + Grafana | **Vue 3 + Grafana** | Vue's Composition API is lighter for dashboard UIs; better single-file component model |
| Stream ingestion | OpenCV VideoCapture | **PyAV (FFmpeg wrapper)** | Direct FFmpeg API access — better NVDEC control, reconnection logic, codec selection |
| Object tracking | DeepSORT | **BoT-SORT** | Higher accuracy, lower GPU overhead, built into Ultralytics |
| Face detection | RetinaFace / SCRFD | **SCRFD (preferred)** | Faster than RetinaFace with comparable accuracy; bundled with InsightFace |
| Caching layer | Not specified | **Redis 7+** | Required for cooldown timers, dedup, rate limiting, Celery broker, Channels layer |
| Message bus | Not specified | **Redis Streams** | Decouples AI pipeline from Django event processing |
| Task queue | Not specified | **Celery + Redis** | Async alert dispatch, clip extraction, scheduled retention jobs |
| PostgreSQL version | 15+ | **16** | Better query planner, improved pgvector performance, BRIN indexes for time-series |
| Database migrations | Not specified (Alembic implied) | **Django migrations** | Built-in, cohesive with ORM — no external tool needed |
| Audit logging | Not specified | **`django-auditlog`** | Automatic model change tracking for RA 10173 compliance |
| Deployment | systemd services | **Docker Compose + NVIDIA Container Toolkit** | Reproducible CUDA + FFmpeg + ML environment across deployment sites; 3 host packages only |
| Process management | systemd | **Docker Compose `restart: unless-stopped`** | Container lifecycle management; no manual systemd unit files needed |
| Monitoring | Not specified | **Prometheus + Grafana + DCGM Exporter** | Full-stack observability — host, GPU, pipeline metrics with dashboards |

---

*End of Technical Stack Specification v1.1*
