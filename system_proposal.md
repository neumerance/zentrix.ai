# AI-Powered CCTV Monitoring System
## System Proposal

**Version:** 1.0
**Country:** Philippines
**Classification:** Internal / Confidential

---

## 1. Executive Summary

This proposal outlines the design and deployment of an on-premise AI-powered CCTV monitoring system tailored for use in the Philippines. The system leverages specialized artificial intelligence to perform real-time face recognition, behavioural analysis, and vehicle monitoring — all processed locally without dependency on cloud infrastructure. It is designed to operate continuously across multiple camera feeds, generate intelligent alerts, and maintain an auditable record of events.

---

## 2. Objectives

- Monitor and identify persons of interest through on-premise facial recognition
- Detect behavioural threats including aggression, unauthorized intrusion, and mischievous activity
- Identify and log vehicles by type, make/model, and Philippine license plate number
- Generate real-time alerts to security personnel via push notification, SMS, or webhook
- Store all events, snapshots, and clips in a structured local database
- Comply with the **Data Privacy Act of 2012 (Republic Act No. 10173)**

---

## 3. Scope

| Item | Details |
|---|---|
| Deployment region | Philippines (nationwide applicable) |
| Environment | On-premise — no cloud dependency |
| Camera support | IP cameras via RTSP / ONVIF protocol |
| Face engine | On-premise (FaceInsight / InsightFace) |
| Vehicle plate format | Philippine LTO standard (e.g. `ABC 1234`, motorcycle `AB 1234`) |
| Languages | Filipino / English interface |
| Regulatory reference | RA 10173 — Data Privacy Act of 2012 |

---

## 4. System Architecture

### 4.1 Full Pipeline Overview

```mermaid
flowchart TD
    A1[Camera 1] --> ING
    A2[Camera 2] --> ING
    A3[Camera 3] --> ING
    AN[Camera N ...] --> ING

    ING[Stream Ingestion\nRTSP / ONVIF — FFmpeg]
    ING --> FE[Frame Extraction\nDecode · Resize · Queue]

    FE --> PD[Person Detection\nYOLOv8]
    FE --> VD[Vehicle Detection\nYOLOv8]

    PD --> FR[Face Recognition\nFaceInsight / InsightFace]
    PD --> BA[Behaviour Analysis\nYOLOv8-pose + Classifier]

    VD --> LPR[License Plate Recognition\nYOLOv8n + PaddleOCR]
    VD --> VMC[Vehicle Make/Model\nEfficientNet-B3]

    FR --> EE[Event Correlation Engine\nThreshold · Dedup · Cooldown]
    BA --> EE
    LPR --> EE
    VMC --> EE

    EE --> DB[(Event + Face\nDatabase)]
    EE --> DASH[Monitoring Dashboard\nLive Feed · History]
    EE --> ALT[Alert Gateway\nSMS · Push · Webhook]
```

---

### 4.2 Person Analysis Pipeline

```mermaid
flowchart TD
    PD[Person Detected\nBounding Box Crop]
    PD --> FA[Face Alignment\nRetinaFace / SCRFD]
    PD --> PE[Pose Estimation\nYOLOv8-pose — 17 keypoints]

    FA --> EMB[Embedding Extraction\n512-d vector]
    EMB --> FDBQ{Face DB Match?}
    FDBQ -->|Known| KP[Tag — Known Person]
    FDBQ -->|Unknown| UP[Tag — Unknown / Cluster]

    PE --> RBA{Behaviour Rules}
    RBA --> INT[Zone Intrusion\nROI polygon check]
    RBA --> AGG[Aggression Detection\nJoint velocity + proximity]
    RBA --> LOI[Loitering Detection\nPresence timer]
    RBA --> ACT[Action Classifier\nMoViNet-A2 — optional]

    KP --> EE[Event Engine]
    UP --> EE
    INT --> EE
    AGG --> EE
    LOI --> EE
    ACT --> EE
```

---

### 4.3 Vehicle Analysis Pipeline

```mermaid
flowchart TD
    VD[Vehicle Detected\nBounding Box Crop]
    VD --> TRK[DeepSORT Tracking\nPersistent Vehicle ID]

    TRK --> PLT[Plate Detector\nYOLOv8n fine-tuned]
    TRK --> VMC[Vehicle Classifier\nEfficientNet-B3 on VMMRdb]

    PLT --> CROP[Plate Region Crop]
    CROP --> OCR[OCR Engine\nPaddleOCR — PP-OCRv4]
    OCR --> PSTR[Plate String\ne.g. ABC 1234]
    PSTR --> WLST{Watchlist\nLookup}
    WLST -->|Match| ALP[Alert — Plate on Watchlist]
    WLST -->|Clear| LOG[Log Entry]

    VMC --> MMT[Make · Model · Type\ne.g. Toyota Vios · Sedan]

    PSTR --> REC[Vehicle Event Record]
    MMT --> REC
    TRK --> REC
```

---

### 4.4 Alert and Event Workflow

```mermaid
flowchart LR
    DET[Detection Event] --> THR{Confidence\n≥ threshold?}
    THR -->|No| DISC[Discard]
    THR -->|Yes| COOL{Cooldown\nactive?}
    COOL -->|Yes| DISC
    COOL -->|No| DEDUP{Duplicate\ncheck}
    DEDUP -->|Duplicate| DISC
    DEDUP -->|New| EVT[Create Event Record\nSnapshot + Clip]
    EVT --> PRI{Priority\nLevel}
    PRI -->|High| IMMED[Immediate Alert\nSMS + Push + Dashboard]
    PRI -->|Medium| PUSH[Push Notification\n+ Dashboard]
    PRI -->|Low| DLOG[Dashboard Log Only]
    IMMED --> STORE[(Event Store)]
    PUSH --> STORE
    DLOG --> STORE
```

---

## 5. AI Components

### 5.1 Face Recognition

| Item | Details |
|---|---|
| Engine | InsightFace (`buffalo_l` model) or FaceInsight |
| Detection model | RetinaFace / SCRFD |
| Embedding size | 512-dimensional vector |
| Face DB | pgvector (PostgreSQL) or Milvus |
| Similarity metric | Cosine similarity |
| Match threshold | ≥ 0.65 recommended |
| Enrolment | Manual (admin uploads photo) or auto-capture |

### 5.2 Behavioural Analysis

| Behaviour | Detection Method | Trigger Condition |
|---|---|---|
| Intrusion | ROI polygon + centroid check | Person enters restricted zone |
| Loitering | Presence timer per zone | Person stays > N seconds |
| Aggression | Pose keypoint velocity + inter-person distance | Rapid arm motion + < 1 m proximity |
| Mischief | Object interaction + motion anomaly | Unusual zone activity |
| Advanced action | MoViNet-A2 action classifier (optional) | Clip-based prediction ≥ 0.75 confidence |

### 5.3 Vehicle Monitoring

| Capability | Model | Notes |
|---|---|---|
| Vehicle type | YOLOv8 (COCO) | car, truck, bus, motorcycle |
| Plate detection | YOLOv8n fine-tuned | Trained on Philippine LTO plate samples |
| Plate OCR | PaddleOCR PP-OCRv4 | Handles standard white/black PH plates |
| Make/model | EfficientNet-B3 on VMMRdb | ~9,000 vehicle models; 85–92% top-1 accuracy |
| Tracking | DeepSORT | Persistent vehicle ID per transit |

**Philippine plate formats supported:**

| Type | Format | Example |
|---|---|---|
| Standard private | 3 letters + 4 digits | `ABC 1234` |
| Motorcycle | 2 letters + 4 digits | `AB 1234` |
| Government | `SG` prefix, red plate | `SG 1234` |
| Diplomatic | `CC` prefix | `CC 1234` |
| New format (2021+) | 7-character alphanumeric | `ABC D123` |

---

## 6. Pre-processing Optimisation

To maximise performance on commodity hardware, the following techniques are applied before GPU inference:

- **Motion pre-filter** — OpenCV `BackgroundSubtractorMOG2` on CPU. Only frames with detected motion are forwarded to the GPU pipeline. Reduces GPU load by 70–90% in static scenes.
- **Frame decimation** — AI inference runs at 5–10 fps per camera, not full video frame rate. Sufficient for all detection tasks.
- **Batching** — Frames from multiple cameras are batched together for a single GPU forward pass, improving throughput.
- **fp16 inference** — All models run at half-precision, halving VRAM usage with negligible accuracy loss.
- **Event-triggered recording** — Full-resolution clips are saved only on event detection. Continuous low-res thumbnails (1 frame/sec JPEG) are kept for audit.

---

## 7. Data Privacy Compliance (RA 10173)

The system is designed with the following controls to comply with the Data Privacy Act of 2012:

- All biometric data (face embeddings) is stored **on-premise only** — no cloud transmission
- Face data is encrypted at rest using AES-256
- Access to the face database is restricted to authorised administrators
- Data retention policies are configurable (default: 30-day rolling deletion for non-event footage)
- Consent notices and CCTV signage are the responsibility of the deploying entity
- A Data Privacy Officer (DPO) designation is recommended for organisations deploying this system under RA 10173 Section 21

---

## 8. Software Stack

| Layer | Technology |
|---|---|
| Stream ingestion | FFmpeg with NVDEC hardware decoding |
| Frame processing | Python + OpenCV |
| Person detection | Ultralytics YOLOv8 |
| Face recognition | InsightFace (`buffalo_l`) |
| Pose estimation | YOLOv8-pose |
| Action classification | MoViNet-A2 (PyTorch) |
| Plate OCR | PaddleOCR PP-OCRv4 |
| Vehicle classification | EfficientNet-B3 (PyTorch) |
| Tracking | DeepSORT |
| Vector database | pgvector (PostgreSQL 15+) |
| Event database | PostgreSQL |
| Backend API | FastAPI (Python) |
| Dashboard | React + Grafana panels |
| Alert gateway | Twilio (SMS) + FCM (push) + webhook |
| Model runtime | ONNX Runtime / TensorRT (CUDA) |
| OS | Ubuntu 22.04 LTS |

---

## 9. Limitations and Considerations

- **Plate recognition accuracy** is highly dependent on camera placement angle (≤30° from straight-on), distance (3–5 m ideal), and lighting conditions. Dedicated LPR cameras are recommended at entry/exit points.
- **Vehicle make/model accuracy** drops for older or less common Philippine models not well-represented in VMMRdb. Fine-tuning with local vehicle data is recommended.
- **Night-time performance** requires IR-illuminated cameras. Standard cameras without IR will degrade face and plate accuracy in low light.
- **Aggression detection** is probabilistic — high physical activity (e.g. sports, manual labour) can generate false positives. Confidence thresholds and cooldown windows should be tuned per deployment site.
- The system does **not** perform real-time cloud lookup of plates against LTO or PNP databases. A local watchlist must be maintained manually.

---

*End of System Proposal v1.0*
