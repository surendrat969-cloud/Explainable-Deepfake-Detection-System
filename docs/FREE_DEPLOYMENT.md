# 100% Free Deployment Guide

Stack: **Vercel (Frontend)** + **Hugging Face Spaces Docker (Backend + PyTorch ViT, 16 GB RAM free)** + **Neon (Free PostgreSQL)**.

---

## Step 1 — Create Free PostgreSQL Database (Neon)
1. Sign up at https://neon.tech and create a free project.
2. Copy the connection string (starts with `postgresql://...`).
   - The backend automatically upgrades it to `postgresql+psycopg://...`.

---

## Step 2 — Deploy Backend + ML Models (Hugging Face Spaces, Free 16 GB RAM)
1. Sign up at https://huggingface.co and click **New Space**.
2. Choose:
   - **SDK:** `Docker` (Blank template)
   - **Hardware:** `CPU basic · 2 vCPU · 16 GB · Free`
   - **Visibility:** Public (or Private)
3. Push/connect your GitHub repo (`https://github.com/surendrat969-cloud/Explainable-Deepfake-Detection-System`).
   - Root [Dockerfile](../Dockerfile) automatically installs CPU PyTorch, downloads both Apache-2.0 ViT models (`hf_vit_dima806` & `hf_deepfake_detector`), copies `backend/app` + `ml/`, and exposes port **`7860`**.
4. In Space **Settings → Variables and secrets**, add:
   - `APP_ENV` = `production`
   - `DEBUG` = `false`
   - `SECRET_KEY` = *(generate a random 40+ character string)*
   - `DATABASE_URL` = *(your Neon PostgreSQL connection string)*
   - `CORS_ORIGINS` = `https://<your-vercel-app>.vercel.app` *(update after Step 3)*
   - `ADMIN_EMAIL` = *(your admin email)*
   - `ADMIN_PASSWORD` = *(strong password)*
5. Once running, note your Space direct URL:
   `https://<your-username>-<space-name>.hf.space`
   Test: `https://<your-username>-<space-name>.hf.space/health`

*(No Redis required on the free tier — video frame analysis automatically uses the built-in FastAPI BackgroundTasks fallback.)*

---

## Step 3 — Deploy Frontend (Vercel, Free)
1. Sign up at https://vercel.com and import `surendrat969-cloud/Explainable-Deepfake-Detection-System`.
2. Configure:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `frontend`
   - **Environment Variable:**
     `VITE_API_BASE_URL` = `https://<your-username>-<space-name>.hf.space/api/v1`
3. Click **Deploy**.
   - [frontend/vercel.json](../frontend/vercel.json) is already included so client-side routes never 404 on refresh.
4. Copy your live `https://<your-vercel-app>.vercel.app` URL and set it as `CORS_ORIGINS` in your Hugging Face Space settings, then restart the Space.
