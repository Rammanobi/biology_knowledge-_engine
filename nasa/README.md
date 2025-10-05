# NASA Space Biology Knowledge Engine - Enrichment

  This utility enriches a CSV of NASA Space Biology publications (PMC links) with metadata from NCBI and a simple organism classifier, saving to `enriched_papers.json`.

  ## Input
  - CSV in this folder named either:
    - `SB_publications_PMC.csv` (plural), or
    - `SB_publication_PMC.csv` (singular)
  - Required columns: `Title`, `Link` (PMC article URL containing a PMCID like `PMC1234567`).

  ## Output
  - `enriched_papers.json` containing:
    - pmcid, title, abstract, year, journal, authors[], organism, link

  ## Setup (Windows PowerShell)
  ```powershell
  # 1) Open PowerShell in this folder: c:\frontend partice\nasa

  # 2) Create and activate a virtual environment (optional but recommended)
  py -3 -m venv .venv
  . .\.venv\Scripts\activate.ps1

  # 3) Upgrade pip and install dependencies
  python -m pip install --upgrade pip
  pip install -r requirements.txt

  # 4) (Optional) Set NCBI API key for higher rate limits (10 req/s vs 3 req/s)
  # One-time for current shell session:
  $env:NCBI_API_KEY = "YOUR_API_KEY_HERE"
  # Or persist for future sessions:
  # setx NCBI_API_KEY "YOUR_API_KEY_HERE"
  
  # 5) Run the script
  python enrich_papers.py
  ```
  
  ## Upload to Firestore
  
  Follow these steps to upload `enriched_papers.json` into Firestore with document IDs equal to each paper's PMCID.
  
  ### 1) Create a Firebase service account key
  - In Firebase Console → Project Settings → Service Accounts
  - Click "Generate new private key"
  - Save the file in this folder as `serviceAccountKey.json`
  
  ### 2) Ensure dependencies are installed
  ```powershell
  # In this folder (c:\frontend partice\nasa)
  pip install -r requirements.txt
  ```
  
  ### 3) Upload
  ```powershell
  python upload_to_firestore.py
  ```
  
  This will create/update Firestore collection `papers` with:
  - **Document ID**: `PMCID` (e.g., `PMC1234567`)
  - **Fields**: `title`, `abstract`, `year`, `journal`, `authors[]`, `organism`, `link`
  
  ## Phase 2.2: Build Embeddings + ChromaDB
  
  Generate vector embeddings for semantic search using Google Gemini and store them in a local ChromaDB instance.
  
  ### 1) Install additional dependencies
  ```powershell
  # In this folder (c:\frontend partice\nasa)
  pip install -r requirements.txt
  ```
  
  ### 2) Set Gemini API key
  ```powershell
  # For current session:
  $env:GEMINI_API_KEY = "your-gemini-api-key"
  
  # Or persist for future sessions:
  setx GEMINI_API_KEY "your-gemini-api-key"
  ```
  
  **Get your Gemini API key**: Visit [Google AI Studio](https://makersuite.google.com/app/apikey) to create a free API key.
  
  ### 3) Build the vector database
  ```powershell
  python build_chroma.py
  ```
  
  This will:
  - Read `enriched_papers.json`
  - Generate embeddings for each paper's title + abstract using Gemini `models/embedding-001`
  - Store embeddings + metadata in `./chroma_db/`
  - Output: A local ChromaDB collection named `papers` ready for semantic search
  
  ### 4) Verify the database
  After completion, you'll see:
  - `./chroma_db/` folder created
  - Success/skipped/failed counts
  - Total documents in collection
  
  **Next steps**: Create a test query script and build a FastAPI backend for search.
