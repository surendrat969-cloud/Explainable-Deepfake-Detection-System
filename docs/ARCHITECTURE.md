# System Architecture — Explainable Deepfake Detection System

## 1. Overview
A modular full-stack web platform for detecting AI-generated and manipulated images and videos, paired with Explainable AI (Grad-CAM, SHAP, and Vision Transformer attention maps), asynchronous video frame analysis, role-based dashboards, and downloadable PDF forensic reports.

## 2. High-Level Architecture

```mermaid
flowchart LR
    U[User / Admin Browser] --> FE[React + TypeScript + Vite Frontend]
    FE -->|REST / JWT via Axios| API[FastAPI Backend]
    API --> DB[(PostgreSQL / SQLite dev)]
    API --> ST[(Secure File Storage)]
    API --> REDIS[(Redis Broker & Result Backend)]
    REDIS --> CEL[Celery Worker]
    CEL --> ML[PyTorch Models: CNN / EfficientNet-B0 / ViT]
    CEL --> XAI[Explainability: Grad-CAM / SHAP / Attention]
    CEL --> DB
    CEL --> ST
    API --> ML
    API --> XAI
    API --> PDF[ReportLab PDF Generator]
```

## 3. Honesty & Scientific Integrity Principles
- **No fabricated predictions**: Endpoints never return mocked fake/real labels or random confidence scores. If trained model weights are not present for a requested architecture, the API clearly reports `model_not_trained` / unavailable status.
- **No hardcoded analytics**: Dashboard metrics are computed exclusively from persisted database rows.
- **Explanation caveats**: Grad-CAM heatmaps, SHAP attributions, and ViT attention maps visualize *model attention/feature contribution*, not independently verified forensic proof of manipulation.
- **Video limitation disclosure**: Frame-level classification over sampled frames does not prove authenticity of an entire video (temporal artifacts, audio deepfakes, or skipped frames may not be captured).

## 4. Planned Database Schema (Phase 3)
1. `roles` — Role definitions (`user`, `admin`)
2. `users` — Accounts, hashed passwords, role FK, profile fields, active status
3. `password_reset_tokens` — Hashed single-use password reset tokens with expiry
4. `model_registry` — Model name, architecture, version, checkpoint path, training status, metrics JSON
5. `uploaded_images` — File metadata, SHA-256 hash, dimensions, storage key, owner FK
6. `uploaded_videos` — File metadata, SHA-256 hash, duration, fps, frame count, owner FK
7. `detection_results` — Polymorphic link to image/video, model FK, prediction label, confidence, status, timestamps
8. `frame_analyses` — Per-frame index, timestamp_ms, prediction label, confidence, suspicious flag, image path
9. `gradcam_explanations` — Target layer, heatmap image path, overlay path, opacity default, notes
10. `shap_explanations` — Method, summary JSON (positive/negative regions/contributions), plot image path
11. `reports` — PDF path, generated timestamp, owner FK, detection FK
12. `notifications` — User alerts for job completion/failures
13. `audit_logs` — Security & admin actions (no secrets/passwords logged)

## 5. Planned API Surface (Phase 4+)
- `/health`, `/health/ready`, `/api/v1/system/info` (Phase 1 — implemented)
- `/api/v1/auth/*` — register, login, logout, refresh, me, forgot-password, reset-password
- `/api/v1/images/*` — upload, analyze, get result, explain (Grad-CAM/SHAP), heatmap download
- `/api/v1/videos/*` — upload, analyze (async Celery), status, frames, explain frame
- `/api/v1/detections/*` — list/search/filter history, delete record, get report PDF
- `/api/v1/dashboard/*` — user statistics, monthly trends, recent activity
- `/api/v1/admin/*` — users CRUD/toggle, models management, global analytics, audit logs

## 6. Local Development Notes
- Production uses **PostgreSQL 16**, **Redis 7**, **Celery**, and **Docker Compose**.
- On developer machines without Docker/PostgreSQL/Redis installed locally, the backend gracefully supports **SQLite** via `DATABASE_URL` and provides clear Redis/Celery availability status.
- GPU acceleration is auto-detected via PyTorch CUDA (`ALLOW_GPU=true`), with CPU fallback.
