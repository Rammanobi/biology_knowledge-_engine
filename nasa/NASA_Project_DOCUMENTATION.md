# NASA Space Biology Knowledge Engine — End-to-End Documentation

## 1. Project Overview
- **Mission**: Turn 600+ NASA Space Biology papers into an AI-assisted research assistant combining semantic search, visual analytics, and conversational summaries.
- **Live Demo URLs**:
  - Backend (Cloud Run): https://nasa-knowledge-engine-api-802907082865.europe-west1.run.app
  - Frontend (Firebase Hosting): https://nasa-7442e.web.app
- **Core Tech Stack**:
  - Backend: FastAPI, Gemini API, Firestore, Chroma Vector DB
  - Frontend: React + Vite + Tailwind, Chart.js, Zustand
  - Infrastructure: Docker, Google Cloud Run, Firebase Hosting, Artifact Registry, Secret Manager (optional)

## 2. Phase-by-Phase Summary
| Phase | Focus | Key Artifacts |
| ----- | ----- | ------------- |
| Phase 1 | Discovery & Personas | `README.md` notes, data audit of `SB_publication_PMC.csv` |
| Phase 2 | Data Enrichment | Scripts `build_chroma.py`, `upload_to_firestore.py`, output `chroma_db/` |
| Phase 3 | Backend APIs | `backend/main.py`, routes `/search`, `/paper/{pmcid}`, `/chat`, `/health` |
| Phase 4 | Frontend UX | `frontend/src/`, design doc `PHASE_4_FRONTEND_GUIDE.md` |
| Phase 5 | Intelligence Enhancements (roadmap) | Follow-up questions, chat formatting, planned features (voice, PDF exports) |
| Phase 6 | Deployment & QA | `PHASE_6_DOCUMENTATION.md`, Cloud Run + Firebase rollout |

## 3. Repository Layout (`c:\frontend partice\nasa\`)
```
├── backend/
│   ├── main.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── ...
├── frontend/
│   ├── src/
│   ├── .env (local)
│   ├── .env.production (prod)
│   └── ...
├── chroma_db/
├── serviceAccountKey.json
├── PHASE_4_FRONTEND_GUIDE.md
├── PHASE_6_DOCUMENTATION.md
├── NASA_Project_DOCUMENTATION.md   # This file
├── README.md
└── test_chroma.py
```

## 4. Data Pipeline
1. `SB_publication_PMC.csv` → parse PMCID, fetch abstracts, tag organisms (scripts in repo root).
2. Generate embeddings via Gemini (`gemini-embedding-001`), persist in `chroma_db/`.
3. Load metadata into Firestore with `upload_to_firestore.py` for quick lookups.
4. `test_chroma.py` ensures Chroma schema compatibility before deploying.

## 5. Backend Implementation Highlights
- Environment (`backend/.env`):
  ```env
  GEMINI_API_KEY=<your_key>
  GEMINI_MODEL_NAME=models/gemini-2.5-pro-preview-03-25
  ```
- Docker image copies FastAPI app, `chroma_db/`, and (demo) `serviceAccountKey.json` for Firestore.
- Key endpoints in `backend/main.py`:
  - `POST /search` — semantic retrieval + Gemini summary + chart data.
  - `GET /paper/{pmcid}` — detailed metadata.
  - `POST /chat` — contextual conversation with normalized output.
  - `GET /health` — readiness probe for Cloud Run.
- Local dev: `uvicorn main:app --reload --port 8000` after installing requirements.

## 6. Frontend Experience Highlights
- `.env.production` points `VITE_API_URL` to Cloud Run service.
- React pages orchestrated in `frontend/src/pages/Dashboard.tsx` (search, charts, chat).
- Charts (Chart.js) use aggregated metadata from backend response.
- Chat panel consumes `normalize_ai_text()` output to keep Gemini replies presentation-ready.
- Build & deploy commands:
  ```powershell
  cd "c:\frontend partice\nasa\frontend"
  npm ci
  npm run build
  firebase deploy
  ```

## 7. Deployment Playbook (Phase 6)
1. **Authenticate & Configure**
   ```powershell
gcloud auth login
gcloud config set project nasa-7442e
gcloud auth configure-docker europe-west1-docker.pkg.dev
firebase login --no-localhost
   ```
2. **Build & Push Backend Image**
   ```powershell
cd "c:\frontend partice\nasa"
docker build -t europe-west1-docker.pkg.dev/nasa-7442e/containers/nasa-knowledge-engine-api:2 -f backend/Dockerfile .
docker push europe-west1-docker.pkg.dev/nasa-7442e/containers/nasa-knowledge-engine-api:2
   ```
3. **Deploy to Cloud Run**
   ```powershell
$env:GEMINI_API_KEY = (Get-Content 'backend/.env' | Select-String '^GEMINI_API_KEY=(.*)$').Matches[0].Groups[1].Value

gcloud run deploy nasa-knowledge-engine-api `
  --image europe-west1-docker.pkg.dev/nasa-7442e/containers/nasa-knowledge-engine-api:2 `
  --platform managed `
  --region europe-west1 `
  --allow-unauthenticated `
  --set-env-vars CHROMA_DB_PATH=/app/chroma_db `
  --set-env-vars FIREBASE_PROJECT_ID=nasa-7442e `
  --set-env-vars GEMINI_API_KEY=$env:GEMINI_API_KEY `
  --set-env-vars GOOGLE_APPLICATION_CREDENTIALS=/app/serviceAccountKey.json
   ```
4. **Deploy Frontend**
   ```powershell
cd "c:\frontend partice\nasa\frontend"
firebase init hosting  # project nasa-7442e, public=dist, SPA=yes
firebase deploy
   ```
5. **Smoke Tests**
   ```powershell
Invoke-RestMethod -Uri "https://nasa-knowledge-engine-api-802907082865.europe-west1.run.app/search" `
  -Method POST -Headers @{"Content-Type"="application/json"} -Body '{"query":"bone loss"}'
   ```
   - Open `https://nasa-7442e.web.app` to validate search, charts, chat.

## 8. Troubleshooting Cheatsheet
- **Docker: "cannot find pipe"** → Launch Docker Desktop.
- **`gcloud run deploy --mount` unsupported** → Upgrade gcloud or bake service account in image (current workaround).
- **Firebase deploy: no `firebase.json`** → Run `firebase init hosting` and set public dir to `dist`.
- **PowerShell curl header error** → Use `curl.exe` or `Invoke-RestMethod` with hashtable headers.

## 9. Phase Roadmap & Pitch Strategy
- Slides content summarized for pages 1–7 (see `PHASE_4_FRONTEND_GUIDE.md` and `PHASE_6_DOCUMENTATION.md`).
- Emphasize pain point (NASA PDFs) → demo semantic search → show charts → outline roadmap (voice commands, PDF export, mission brief generator).

## 10. Maintenance & Next Steps
- Rotate API keys, move `serviceAccountKey.json` to Secret Manager with newer gcloud flag.
- Set up Cloud Monitoring alert on `/health` endpoint.
- Implement Phase 5 roadmap items to enhance judge wow factor.
- Keep this doc and `PHASE_6_DOCUMENTATION.md` updated after each iteration.
