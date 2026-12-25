# Explainable Deepfake Detection System

> **Detect Deepfakes. Understand the Truth.**

A full-stack AI cybersecurity platform for detecting AI-generated and manipulated images and videos with **real PyTorch architectures**, **Explainable AI (Grad-CAM, SHAP, Vision Transformer Attention Rollout)**, **OpenCV video frame analysis**, **Celery/Redis async processing**, **Argon2 + JWT RBAC**, **Recharts dashboards backed 100% by the database**, and **downloadable ReportLab PDF reports**.

---

## Features & Architecture

- **Frontend (20 Pages):** React 19, TypeScript, Vite 6, Tailwind CSS 3, React Router 7, Axios (with JWT refresh interceptor), Recharts, Lucide Icons.
- **Backend:** FastAPI, SQLAlchemy 2.0 (13 relational tables), Alembic, Pydantic, PyJWT, Argon2 (`pwdlib`), SlowAPI rate limiting, OpenCV, ReportLab PDF.
- **Database & Queue:** PostgreSQL 16 (Docker/production) with zero-setup SQLite fallback for local dev; Redis 7 + Celery worker (with FastAPI `BackgroundTasks` fallback when Redis is offline).
- **ML & Explainability:** PyTorch (`BaselineDeepfakeCNN`, `EfficientNetB0Deepfake`, `ViTDeepfakeExperiment`), real Grad-CAM hooks, SHAP Partition explainer, ViT Attention Rollout, and training/evaluation scripts (`ml/training/train.py`, `ml/training/evaluate.py`).
- **Deployment & CI:** Dockerfiles (backend, worker, Nginx frontend), `docker-compose.yml`, `.github/workflows/ci.yml`.

### All 20 Frontend Routes
1. `/` — Home / Landing Page (live DB stats)
2. `/about` — About Project
3. `/features` — Features
4. `/detect/image` — Image Deepfake Detection
5. `/detect/video` — Video Deepfake Detection
6. `/explainable-ai` — Explainable AI Visualization Dashboard
7. `/dashboard` — User Dashboard
8. `/history` — Detection History (search, filters, delete, PDF)
9. `/results/:id` — Detection Result (Grad-CAM opacity slider, SHAP chart, video frame timeline)
10. `/reports` — Download Reports
11. `/login` — Login
12. `/register` — Registration
13. `/forgot-password` — Forgot & Reset Password
14. `/profile` — User Profile & Password Change
15. `/contact` — Contact
16. `/privacy` — Privacy Policy
17. `/admin` — Admin Dashboard
18. `/admin/users` — User Management
19. `/admin/models` — Model Management
20. `/admin/analytics` — Analytics & Audit Logs

---

## Quick Start (Local Development)

### 1. Backend (FastAPI)

```powershell
cd backend
copy .env.example .env
# Optional: set ADMIN_EMAIL and ADMIN_PASSWORD in .env to bootstrap an admin account
& "C:\Users\T.Surendra\AppData\Local\Programs\Python\Python313\python.exe" -m uvicorn app.main:app --reload --port 8000
```

- Swagger API Docs: `http://localhost:8000/docs`
- Health Probe: `http://localhost:8000/health`
- System Capabilities: `http://localhost:8000/api/v1/system/info`

### 2. Frontend (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### 3. Deep Learning Models (Pretrained Ready-to-Use + Custom Training)

**Option A — Pretrained Apache-2.0 Vision Transformers (works immediately, no dataset required):**
The backend natively supports two locally cached HuggingFace ViT models:
- `vit_deepfake_dima806` — `dima806/deepfake_vs_real_image_detection` → `ml/weights/hf_vit_dima806/`
- `vit_deepfake_v2_prithiv` — `prithivMLmods/Deep-Fake-Detector-v2-Model` → `ml/weights/hf_deepfake_detector/`

Download them locally (gitignored due to weight size):
```powershell
python -c "from transformers import AutoImageProcessor, AutoModelForImageClassification; from pathlib import Path; [(AutoImageProcessor.from_pretrained(m).save_pretrained(d), AutoModelForImageClassification.from_pretrained(m, attn_implementation='eager').save_pretrained(d)) for m, d in [('dima806/deepfake_vs_real_image_detection', 'ml/weights/hf_vit_dima806'), ('prithivMLmods/Deep-Fake-Detector-v2-Model', 'ml/weights/hf_deepfake_detector')]]"
```

**Option B — Train Custom PyTorch Models (`efficientnet_b0`, `cnn_baseline`, `vit_experiment`):**
Prepare a licensed dataset (see [ml/data/README.md](ml/data/README.md) — FaceForensics++, DFDC, or Celeb-DF) in:
```text
ml/data/processed/{train,val,test}/{real,fake}/
```

Then train:
```powershell
python ml/training/train.py --model efficientnet_b0 --epochs 15 --batch-size 16 --pretrained
python ml/training/train.py --model cnn_baseline --epochs 15 --batch-size 16
python ml/training/train.py --model vit_experiment --epochs 10 --batch-size 8 --pretrained
python ml/training/evaluate.py --data-dir ml/data/processed/test
```

Saved checkpoints in `ml/weights/` are automatically detected and loaded by the backend without restarting.

### 4. Full Stack with Docker Compose

```powershell
copy .env.example .env
docker compose up --build
```

---

## Testing

**Backend (`pytest`):**
```powershell
cd backend
& "C:\Users\T.Surendra\AppData\Local\Programs\Python\Python313\python.exe" -m pytest -v
```

**Frontend (`typecheck`, `vitest`, `build`):**
```powershell
cd frontend
npm run typecheck
npm run test
npm run build
```

---

## Scientific Integrity & Known Limitations
- **Honest un-trained model handling:** No trained checkpoints are bundled because public deepfake datasets require academic access/licensing. Until checkpoints are placed in `ml/weights/`, the API explicitly returns `model_not_trained` rather than fabricating predictions or confidence scores.
- **No hardcoded analytics:** All landing, user, and admin dashboard metrics are queried live from the database.
- **Explainable AI caveat:** Grad-CAM heatmaps, SHAP plots, and ViT attention maps visualize *model attention or feature contribution*, not independently verified forensic proof of tampering.
- **Video limitation:** Frame-level classification evaluates sampled visual frames only and does not analyze audio tracks or un-sampled intermediate frames.
- **Local infrastructure:** Email delivery (SMTP) for password reset tokens is stubbed to return a `dev_reset_token` outside production mode; configure SMTP before deploying publicly.
- **GPU PyTorch:** The currently installed PyTorch wheel (`2.16.0`) runs on CPU unless CUDA-enabled wheels are installed for your RTX 2050.
