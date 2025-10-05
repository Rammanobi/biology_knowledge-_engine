# NASA Space Biology Knowledge Engine — Phase 6 Documentation

## 1. Quick Links
- **[Cloud Run API]**: https://nasa-knowledge-engine-api-802907082865.europe-west1.run.app
- **[Firebase Hosting (Frontend)]**: https://nasa-7442e.web.app
- **[GitHub Data Source]**: https://github.com/jgalazka/SB_publications

## 2. Tech Stack Overview
- **[Backend]**: FastAPI, Gemini API (`models/gemini-2.5-pro-preview-03-25`), Firestore, ChromaDB (persistent vectors)
- **[Frontend]**: React (Vite), Tailwind CSS, Chart.js, Zustand state management
- **[Infrastructure]**: Docker, Google Cloud Run (backend), Artifact Registry, Firebase Hosting (frontend), Secret Manager (optional)
- **[Tooling]**: Python 3.10, Node 18+, npm, `gcloud` CLI, Firebase CLI, Docker Desktop

## 3. Repository Map (`c:/frontend partice/nasa/`)
```
├── backend/
│   ├── main.py                 # FastAPI entrypoint
│   ├── Dockerfile              # Cloud Run container build
│   ├── requirements.txt        # Backend dependencies
│   └── ...
├── frontend/
│   ├── src/                    # React components & pages
│   ├── .env                    # Local dev environment (VITE_*)
│   └── .env.production         # Production API + Firebase config
├── chroma_db/                  # Prebuilt Chroma vector store (bundled into image)
├── serviceAccountKey.json      # Firebase Admin SDK key (copied into image for demo)
├── PHASE_4_FRONTEND_GUIDE.md   # UI design notes
├── PHASE_6_DOCUMENTATION.md    # This document
├── README.md
└── test_chroma.py              # Diagnostic script for Chroma schema
```

## 4. Data Ingestion & Preparation
- **[Source CSV]**: `SB_publication_PMC.csv` (608 papers). Scripts handle singular/plural filenames automatically.
- **[Enrichment Workflow]**:
  - `build_chroma.py` fetches abstracts via PMC API, tags organisms, builds embeddings using `gemini-embedding-001`.
  - `chroma_db/` persists the vector store used by Cloud Run.
  - `upload_to_firestore.py` loads enriched metadata into Firestore for quick lookups.
- **[Testing]**: `test_chroma.py` verifies schema and connectivity to the Chroma client used in production.

## 5. Backend Service (`backend/`)
### 5.1 Environment Variables (`backend/.env`)
```
GEMINI_API_KEY=<your_gemini_key>
GEMINI_MODEL_NAME=models/gemini-2.5-pro-preview-03-25
```

### 5.2 Key Endpoints (`main.py`)
- `GET /health` — returns status of Chroma, Firestore, and Gemini connectivity.
- `POST /search` — body `{ "query": "..." }`; responds with summary, follow-up questions, charts metadata, top papers.
- `GET /paper/{pmcid}` — fetches a single paper’s enriched metadata.
- `POST /chat` — conversational endpoint using Gemini + contextual retrieval.

### 5.3 Local Development
```powershell
cd "c:\frontend partice\nasa\backend"
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## 6. Frontend Application (`frontend/`)
### 6.1 Environment Files
- `frontend/.env` (local dev):
  ```env
  VITE_API_URL=http://127.0.0.1:8000
  VITE_FIREBASE_API_KEY=<firebase_web_key>
  VITE_FIREBASE_AUTH_DOMAIN=nasa-7442e.firebaseapp.com
  VITE_FIREBASE_PROJECT_ID=nasa-7442e
  ```
- `frontend/.env.production` (deployed build):
  ```env
  VITE_API_URL=https://nasa-knowledge-engine-api-802907082865.europe-west1.run.app
  VITE_FIREBASE_API_KEY=<firebase_web_key>
  VITE_FIREBASE_AUTH_DOMAIN=nasa-7442e.firebaseapp.com
  VITE_FIREBASE_PROJECT_ID=nasa-7442e
  ```

### 6.2 Development Commands
```powershell
cd "c:\frontend partice\nasa\frontend"
npm ci
npm run dev -- --host
```

### 6.3 Production Build
```powershell
npm ci
npm run build
```
Outputs to `frontend/dist/` (served by Firebase Hosting).

## 7. Deployment Guide (Phase 6)
### 7.1 Prerequisites
- Google Cloud project: `nasa-7442e`
- Artifact Registry repo `containers` in `europe-west1`
- Docker Desktop running
- Firebase project `nasa-7442e`

### 7.2 Authenticate CLIs
```powershell
gcloud auth login
gcloud config set project nasa-7442e
gcloud auth configure-docker europe-west1-docker.pkg.dev
firebase login --no-localhost
```

### 7.3 Build & Push Backend Image
```powershell
cd "c:\frontend partice\nasa"
docker build -t europe-west1-docker.pkg.dev/nasa-7442e/containers/nasa-knowledge-engine-api:2 \
  -f backend/Dockerfile .
docker push europe-west1-docker.pkg.dev/nasa-7442e/containers/nasa-knowledge-engine-api:2
```
`backend/Dockerfile` copies the FastAPI app, `chroma_db/`, and `serviceAccountKey.json` into the image and sets `PORT=8080`.

### 7.4 Deploy to Cloud Run
```powershell
$env:GEMINI_API_KEY = (Get-Content 'backend/.env' | Select-String '^GEMINI_API_KEY=(.*)$').Matches[0].Groups[1].Value

gcloud run deploy nasa-knowledge-engine-api \
  --image europe-west1-docker.pkg.dev/nasa-7442e/containers/nasa-knowledge-engine-api:2 \
  --platform managed \
  --region europe-west1 \
  --allow-unauthenticated \
  --set-env-vars CHROMA_DB_PATH=/app/chroma_db \
  --set-env-vars FIREBASE_PROJECT_ID=nasa-7442e \
  --set-env-vars GEMINI_API_KEY=$env:GEMINI_API_KEY \
  --set-env-vars GOOGLE_APPLICATION_CREDENTIALS=/app/serviceAccountKey.json
```

### 7.5 Health Check
```powershell
curl "https://nasa-knowledge-engine-api-802907082865.europe-west1.run.app/health"
```

### 7.6 Firebase Hosting Deploy
```powershell
cd "c:\frontend partice\nasa\frontend"
firebase init hosting   # project nasa-7442e, public dir dist, SPA yes
firebase deploy
```
Hosting URL: `https://nasa-7442e.web.app`

## 8. Verification & Smoke Tests
- **[API]** Run search via PowerShell:
  ```powershell
  Invoke-RestMethod `
    -Uri "https://nasa-knowledge-engine-api-802907082865.europe-west1.run.app/search" `
    -Method POST `
    -Headers @{ "Content-Type" = "application/json" } `
    -Body '{"query":"bone loss"}'
  ```
- **[UI]** Open `https://nasa-7442e.web.app` and verify:
  - Search returns papers and summary.
  - Charts render (year trend, organism distribution).
  - Chat responses are plain paragraphs (thanks to `normalize_ai_text()` in `backend/main.py`).

## 9. Security & Maintenance Notes
- **[Service Account]**: `serviceAccountKey.json` is bundled into the image for demo simplicity. For production, store it in Secret Manager and mount or inject via `--set-secrets` (requires newer gcloud version).
- **[API Keys]**: Rotate `GEMINI_API_KEY` periodically and keep it out of source control (`backend/.env` is gitignored).
- **[Monitoring]**: Enable Cloud Logging & Monitoring on the Cloud Run service. Consider alerting on non-200 responses from `/health`.

## 10. Phase Timeline & Future Enhancements
- **[Phase 1]** Data discovery & persona definitions.
- **[Phase 2]** Data enrichment & Chroma embedding build.
- **[Phase 3]** FastAPI endpoints (`/search`, `/paper`, `/chat`).
- **[Phase 4]** Frontend UI (filters, charts, chat UX).
- **[Phase 5]** Roadmap features: voice commands, PDF export, mission briefs.
- **[Phase 6]** Deployment to Cloud Run + Firebase, smoke tests, documentation (this file).

## 11. Troubleshooting
- **[Docker build fails: engine not running]**: Start Docker Desktop, rerun `docker build`.
- **[gcloud secret mount error]**: Older gcloud versions dont support `--mount`. Either upgrade or bake the key into the image (current approach).
- **[Firebase deploy error “Not in a Firebase app directory”]**: Run `firebase init hosting` and set `dist` as public directory.
- **[PowerShell curl headers error]**: Use `curl.exe` or `Invoke-RestMethod` with hashtable headers.

## 12. Command Reference
```powershell
# Artifact Registry creation (one-time)
gcloud artifacts repositories create containers --repository-format=docker --location=europe-west1

# Enable required services (one-time)
gcloud services enable run.googleapis.com secretmanager.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com

# Retrieve latest Cloud Run URL
gcloud run services describe nasa-knowledge-engine-api --region europe-west1 --format="value(status.url)"

# Tail Cloud Run logs
gcloud run services logs read nasa-knowledge-engine-api --region europe-west1 --limit=100

# Rebuild Chroma embeddings
python build_chroma.py
```

---
**Maintainer Notes**: Update this document whenever deployment commands, environment variables, or infrastructure choices change. For demo prep, capture screenshots of the frontend, `/health` JSON, and the Firebase Hosting console to include in presentations.
