# AI-Powered CCTV Monitoring System
## Hardware Proposal

**Version:** 1.0
**Country:** Philippines
**Classification:** Internal / Confidential

---

## 1. Executive Summary

This document details the hardware requirements for deploying the AI-powered CCTV monitoring system. Three deployment tiers are defined — Starter, Balanced, and Enterprise — to accommodate different site sizes and budgets. Recommended components are sourced from vendors available in the Philippines (Octagon, PC Express, Lazada, Shopee, or authorised distributors). Prices are estimates in Philippine Peso (₱) as of 2025.

---

## 2. Physical Infrastructure Diagram

```mermaid
flowchart TD
    subgraph CAMERAS["IP Cameras — PoE"]
        C1[Camera 1\n4MP IR Fixed]
        C2[Camera 2\n4MP IR Fixed]
        C3[Camera 3\n4MP IR Dome]
        CN[Camera N...\nLPR Dedicated]
    end

    subgraph NETWORK["Network Layer"]
        SW[PoE+ Switch\nUnifi / TP-Link\n8–24 port]
    end

    subgraph SERVER["AI Server — On-Premise"]
        CPU[CPU\nRyzen 5/7/9]
        GPU[GPU\nRTX 3050 / 4060 / 4090]
        RAM[RAM\n16–64 GB DDR4/5]
        SSD[OS Drive\nNVMe SSD]
        HDD[Recording Drive\nHDD 2–20 TB]
    end

    subgraph OUTPUT["Output Layer"]
        DASH[Dashboard Monitor]
        ALT[Alert Gateway\nSMS / Push]
    end

    UPS[UPS\n1500–3000 VA] --> SW
    UPS --> SERVER

    C1 -- Cat 6 PoE --> SW
    C2 -- Cat 6 PoE --> SW
    C3 -- Cat 6 PoE --> SW
    CN -- Cat 6 PoE --> SW

    SW -- Gigabit --> SERVER
    SERVER --> DASH
    SERVER --> ALT
```

---

## 3. Deployment Tiers

### Tier 1 — Starter (Current Setup)

Suitable for small offices, sari-sari stores, residential compounds, or as a proof-of-concept deployment.

```mermaid
flowchart LR
    A[4–6 IP Cameras\n4MP PoE] --> B[8-port PoE Switch]
    B --> C[AI Server\nRTX 3050 6GB\nRyzen 5 · 16GB RAM]
    C --> D[2TB HDD\nRecording]
    C --> E[Dashboard\nLocal Monitor]
    F[UPS 1500VA] --> B
    F --> C
```

| Component | Specification | Est. Price (₱) |
|---|---|---|
| GPU | NVIDIA RTX 3050 6GB | ₱15,000–20,000 |
| CPU | AMD Ryzen 5 5600 / Intel i5-12400 | ₱7,500–9,000 |
| Motherboard | B550 / B660 ATX | ₱5,000–7,000 |
| RAM | 16 GB DDR4 3200 MHz | ₱3,500–5,000 |
| OS Drive | 256 GB NVMe SSD | ₱1,500–2,500 |
| Recording Drive | 2 TB HDD 7200 RPM | ₱3,000–4,000 |
| Power Supply | 550W 80+ Bronze | ₱2,500–3,500 |
| Case | Mid-tower ATX | ₱2,000–3,500 |
| UPS | APC BX1500G 1500VA | ₱5,000–7,000 |
| PoE Switch | TP-Link TL-SG1008P 8-port | ₱3,000–4,500 |
| **Server total** | | **₱48,500–65,000** |

**Cameras (per unit):**

| Camera Type | Model | Est. Price |
|---|---|---|
| General surveillance | Hikvision DS-2CD2143G2-I 4MP | ₱3,500–5,000 |
| LPR / entry-exit | Hikvision DS-2CD2T47G2-L 4MP | ₱5,000–7,000 |
| Dome indoor | Dahua IPC-HDW2849H 4MP | ₱3,000–4,500 |

**Tier 1 capacity:**

| Metric | Value |
|---|---|
| Max cameras | 4–6 |
| Inference FPS per camera | 5–10 fps |
| Face recognition | Yes (fp16) |
| Behaviour detection | Yes (pose heuristics) |
| Action classifier | Not recommended — insufficient throughput |
| Plate recognition | Yes (dedicated entry camera required) |
| Make/model classifier | Yes (fp16) |

> **Note:** This tier corresponds to the currently available hardware (RTX 3050 6GB). All AI models run at fp16 precision with motion pre-filtering enabled to stay within GPU budget.

---

### Tier 2 — Balanced (Recommended)

Suitable for medium businesses, school campuses, barangay monitoring stations, parking lots, and commercial establishments.

```mermaid
flowchart LR
    A[8–12 IP Cameras\n4MP PoE] --> B[16-port Managed\nPoE Switch]
    B --> C[AI Server\nRTX 4060 8GB\nRyzen 7 · 32GB RAM]
    C --> D[4–8TB HDD RAID\nRecording]
    C --> E[Dashboard\nLocal + Remote]
    C --> F[Alert Gateway\nSMS + Push]
    G[UPS 2000VA] --> B
    G --> C
```

| Component | Specification | Est. Price (₱) |
|---|---|---|
| GPU | NVIDIA RTX 4060 8GB | ₱20,000–25,000 |
| CPU | AMD Ryzen 7 7700 / Intel i7-13700 | ₱14,000–18,000 |
| Motherboard | B650 / Z790 ATX | ₱8,000–12,000 |
| RAM | 32 GB DDR5 5200 MHz | ₱8,000–11,000 |
| OS Drive | 512 GB NVMe SSD Gen4 | ₱2,500–4,000 |
| Recording Drive | 2× 4 TB HDD (RAID 1 mirror) | ₱8,000–12,000 |
| Power Supply | 650W 80+ Gold | ₱4,000–5,500 |
| Case | Mid-tower ATX | ₱3,000–5,000 |
| UPS | APC SMT2000I 2000VA | ₱12,000–16,000 |
| PoE Switch | Unifi USW-Pro-24-PoE 24-port | ₱18,000–22,000 |
| **Server total** | | **₱97,500–130,500** |

**Tier 2 capacity:**

| Metric | Value |
|---|---|
| Max cameras | 8–12 |
| Inference FPS per camera | 10–15 fps |
| Face recognition | Yes — full precision |
| Behaviour detection | Yes — full classifier (MoViNet-A2) |
| Action classifier | Yes |
| Plate recognition | Yes — multiple lanes |
| Make/model classifier | Yes — full precision |

---

### Tier 3 — Enterprise

Suitable for malls, airports, large industrial facilities, gated subdivisions, government monitoring centres, and multi-site deployments.

```mermaid
flowchart LR
    A[16–32 IP Cameras\n4–8MP PoE] --> B[24-port Managed\nPoE+ Switch\n2.5 Gbps uplink]
    B --> C[AI Server\nRTX 4090 24GB\nRyzen 9 · 64GB RAM]
    C --> D[20+ TB NAS\nRAID-6]
    C --> E[Multi-screen\nDashboard]
    C --> F[Alert Gateway\nSMS + Push + Email]
    G[Online UPS\n3000VA] --> B
    G --> C
    C --> H[Backup Server\nOptional HA failover]
```

| Component | Specification | Est. Price (₱) |
|---|---|---|
| GPU | NVIDIA RTX 4090 24GB | ₱90,000–110,000 |
| CPU | AMD Ryzen 9 7950X / Intel i9-13900K | ₱28,000–35,000 |
| Motherboard | X670E / Z790 ATX | ₱15,000–22,000 |
| RAM | 64 GB DDR5 6000 MHz | ₱18,000–24,000 |
| OS Drive | 1 TB NVMe SSD Gen4 | ₱5,000–8,000 |
| Recording Drive | NAS — 4× 6 TB HDD (RAID-6) | ₱28,000–40,000 |
| Power Supply | 1000W 80+ Platinum | ₱9,000–13,000 |
| Case | Full-tower ATX | ₱6,000–10,000 |
| UPS | Online UPS 3000VA | ₱25,000–35,000 |
| PoE Switch | Unifi USW-Pro-Max-24-PoE | ₱28,000–35,000 |
| **Server total** | | **₱252,000–332,000** |

**Tier 3 capacity:**

| Metric | Value |
|---|---|
| Max cameras | 16–32+ |
| Inference FPS per camera | 15–25 fps |
| Face recognition | Yes — full precision, multiple models |
| Behaviour detection | Yes — full stack |
| Action classifier | Yes |
| Plate recognition | Yes — multi-lane, high volume |
| Make/model classifier | Yes — full precision |
| Redundancy | Optional second GPU / failover server |

---

## 4. GPU Comparison

```mermaid
graph LR
    subgraph VRAM["VRAM Capacity"]
        G1[RTX 3050\n6 GB]
        G2[RTX 4060\n8 GB]
        G3[RTX 4070\n12 GB]
        G4[RTX 4090\n24 GB]
    end

    subgraph CAMS["Est. Camera Capacity @ 10fps"]
        C1[4–6 cameras]
        C2[8–12 cameras]
        C3[12–18 cameras]
        C4[24–32 cameras]
    end

    G1 --> C1
    G2 --> C2
    G3 --> C3
    G4 --> C4
```

| GPU | VRAM | CUDA Cores | TDP | Est. Cameras @ 10fps | Philippines Price |
|---|---|---|---|---|---|
| RTX 3050 6GB | 6 GB | 2,560 | 70W | 4–6 | ₱15,000–20,000 |
| RTX 4060 8GB | 8 GB | 3,072 | 115W | 8–12 | ₱20,000–25,000 |
| RTX 4060 Ti 16GB | 16 GB | 4,352 | 165W | 12–20 | ₱35,000–45,000 |
| RTX 4070 12GB | 12 GB | 5,888 | 200W | 12–18 | ₱50,000–65,000 |
| RTX 4090 24GB | 24 GB | 16,384 | 450W | 24–32+ | ₱90,000–110,000 |

---

## 5. VRAM Budget (Full AI Stack — fp16)

Applicable to all tiers when running the complete pipeline (face + behaviour + vehicle):

| Model | VRAM Usage (fp16) |
|---|---|
| InsightFace buffalo_l (face recognition) | ~500 MB |
| YOLOv8s-pose (person + pose) | ~300 MB |
| YOLOv8n plate detector | ~100 MB |
| PaddleOCR PP-OCRv4 | ~250 MB |
| EfficientNet-B3 vehicle classifier | ~150 MB |
| MoViNet-A2 action classifier (optional) | ~400 MB |
| CUDA runtime overhead | ~400 MB |
| Frame buffers (6 cameras) | ~300 MB |
| **Total (without action classifier)** | **~2.0 GB** |
| **Total (with action classifier)** | **~2.4 GB** |

The RTX 3050 6GB has ~3.6 GB of headroom remaining after the full stack — sufficient for safe operation.

---

## 6. Camera Specifications

### 6.1 General Surveillance Cameras

| Spec | Minimum | Recommended |
|---|---|---|
| Resolution | 2 MP (1080p) | 4 MP (2560×1440) |
| Lens | 2.8 mm wide-angle | 4 mm standard |
| IR range | 20 m | 40 m |
| Compression | H.264 | H.265+ |
| Protocol | RTSP / ONVIF | RTSP / ONVIF |
| Power | PoE (802.3af) | PoE+ (802.3at) |
| Housing | IP66 weatherproof | IK10 vandal-resistant |

### 6.2 LPR / Plate-Dedicated Cameras

Plate recognition requires cameras specifically positioned for clean plate capture.

| Spec | Requirement |
|---|---|
| Resolution | 4 MP minimum (8 MP preferred) |
| Shutter | WDR (Wide Dynamic Range) for day/night |
| IR illumination | Dedicated IR for night capture |
| Mounting angle | ≤ 30° from horizontal plate axis |
| Distance from plate | 3–5 metres optimal |
| Lens | 6–12 mm varifocal for lane targeting |
| Recommended model | Hikvision DS-2CD2T47G2-L or Dahua IPC-HFW5849S-Z |

### 6.3 Camera Placement Guidelines

```mermaid
flowchart TD
    SITE[Site Survey] --> ZONES[Define Monitoring Zones]
    ZONES --> GEN[General Areas\nWide-angle 2.8mm\nCeiling / wall mount\n2.4–3 m height]
    ZONES --> ENT[Entry / Exit Points\n4mm fixed lens\nDoor / gate frame]
    ZONES --> LPR[Vehicle Lanes\nVarifocal 6–12mm\n3–5m from plate\n≤30° angle]
    GEN --> CAB[Run Cat 6 cable\nMax 90m per run]
    ENT --> CAB
    LPR --> CAB
    CAB --> SW[PoE Switch]
```

---

## 7. Network Infrastructure

| Component | Minimum | Recommended |
|---|---|---|
| Switch | 8-port PoE 802.3af | 16–24-port PoE+ 802.3at managed |
| Uplink to server | 1 Gbps | 1 Gbps (2.5 Gbps for 16+ cams) |
| Cabling | Cat 5e | Cat 6 (supports PoE+ reliably) |
| Max cable run | 90 metres | 80 metres recommended |
| VLAN | Optional | Recommended — isolate cameras |
| Remote access | Optional | VPN tunnel (WireGuard) |

**Bandwidth estimate per camera:**

| Stream quality | Bitrate | 8 cameras | 16 cameras |
|---|---|---|---|
| 1080p H.264 main | ~4 Mbps | ~32 Mbps | ~64 Mbps |
| 4MP H.265+ main | ~3 Mbps | ~24 Mbps | ~48 Mbps |
| 4MP H.265+ sub (AI) | ~1 Mbps | ~8 Mbps | ~16 Mbps |

A 1 Gbps switch handles up to 32 cameras with significant headroom.

---

## 8. Storage Sizing

Recording strategy: **event-triggered full-res clips + continuous low-res thumbnails (1 fps JPEG).**

| Parameter | Value |
|---|---|
| Full-res clip on event | ~50 MB per 30-sec clip at 4MP H.265 |
| Low-res thumbnail stream | ~0.5 GB per camera per day |
| Avg events per camera per day | 20–50 (site dependent) |
| Retention period | 30 days (recommended) |

**Storage estimate:**

| Cameras | Thumbnail (30 days) | Event clips (30 days, 30 events/cam) | Total |
|---|---|---|---|
| 6 cameras | ~90 GB | ~270 GB | ~360 GB |
| 12 cameras | ~180 GB | ~540 GB | ~720 GB |
| 24 cameras | ~360 GB | ~1.08 TB | ~1.44 TB |

Recommended drive sizes: **2 TB** (Tier 1), **4–8 TB RAID-1** (Tier 2), **20+ TB RAID-6** (Tier 3).

---

## 9. Power and UPS Requirements

| Tier | Server TDP | Switch load | UPS recommended | Runtime estimate |
|---|---|---|---|---|
| Starter | ~250W | ~80W | 1500 VA | ~15 min |
| Balanced | ~400W | ~150W | 2000 VA | ~15 min |
| Enterprise | ~800W | ~300W | 3000 VA online | ~10 min |

A UPS is critical to prevent database and recording corruption during Meralco power interruptions, which are common in many Philippine areas. The runtime is intended for a graceful system shutdown, not extended operation.

---

## 10. Upgrade Path

```mermaid
flowchart LR
    T1[Tier 1\nRTX 3050\n4–6 cams\n₱48–65K] -->|Add GPU| T2[Tier 2\nRTX 4060\n8–12 cams\n₱97–130K]
    T2 -->|Upgrade GPU + NAS| T3[Tier 3\nRTX 4090\n16–32 cams\n₱252–332K]
    T3 -->|Add second server| T4[Multi-node\nLoad balanced\n32+ cams]
```

When upgrading from Tier 1 to Tier 2, only the GPU, RAM, and storage need to be replaced. The CPU socket (AM5/LGA1700) and motherboard can be reused if planned correctly from the start.

---

## 11. Bill of Materials Summary

### Tier 1 — Starter (4–6 cameras)

| Item | Qty | Unit Price | Total |
|---|---|---|---|
| AI server build | 1 | ₱48,500–65,000 | ₱48,500–65,000 |
| General surveillance camera | 4 | ₱3,500–5,000 | ₱14,000–20,000 |
| LPR dedicated camera | 1 | ₱5,000–7,000 | ₱5,000–7,000 |
| PoE switch 8-port | 1 | ₱3,000–4,500 | ₱3,000–4,500 |
| Cat 6 cable (per 100m roll) | 2 | ₱1,500–2,000 | ₱3,000–4,000 |
| RJ45 connectors + crimper | 1 set | ₱500–800 | ₱500–800 |
| **Total** | | | **₱74,000–101,300** |

### Tier 2 — Balanced (8–12 cameras)

| Item | Qty | Unit Price | Total |
|---|---|---|---|
| AI server build | 1 | ₱97,500–130,500 | ₱97,500–130,500 |
| General surveillance camera | 10 | ₱4,500–6,000 | ₱45,000–60,000 |
| LPR dedicated camera | 2 | ₱6,000–8,000 | ₱12,000–16,000 |
| Managed PoE switch 24-port | 1 | ₱18,000–22,000 | ₱18,000–22,000 |
| Cat 6 cable (per 100m roll) | 5 | ₱1,500–2,000 | ₱7,500–10,000 |
| **Total** | | | **₱180,000–238,500** |

---

## 12. Recommended Suppliers (Philippines)

| Category | Supplier |
|---|---|
| GPU / CPU / RAM / SSD | PC Express, Octagon, Villman, DataBlitz |
| HDD / NAS | PC Express, Lazada (Seagate/WD authorised) |
| IP Cameras | CCTV Philippines, AliExpress PH, Hikvision PH |
| PoE Switches | Ubiquiti Store PH, PC Options, Lazada |
| UPS | APC Philippines, Schneider Electric PH |
| Cabling / accessories | Handytech, Lazada, local electrical supply |

---

*End of Hardware Proposal v1.0*
