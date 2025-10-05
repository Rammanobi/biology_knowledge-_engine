"""
Clean rebuild of ChromaDB - closes all connections first
"""
import os
import shutil
import json
import gc
from tqdm import tqdm
import google.generativeai as genai
from chromadb import PersistentClient

# Force close any existing ChromaDB connections
gc.collect()

# Delete old database
db_path = "./chroma_db"
if os.path.exists(db_path):
    try:
        shutil.rmtree(db_path)
        print(f"✅ Deleted old database at {db_path}")
    except Exception as e:
        print(f"⚠️  Could not delete {db_path}: {e}")
        print("   Please close any programs using the database and try again")
        exit(1)

# Configure Gemini
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("❌ GEMINI_API_KEY not set")
    exit(1)
genai.configure(api_key=api_key)

# Load papers
DATA_FILE = "enriched_papers.json"
with open(DATA_FILE, "r", encoding="utf-8") as f:
    papers = json.load(f)

print(f"📚 Loaded {len(papers)} papers from {DATA_FILE}")

# Create fresh ChromaDB
client = PersistentClient(path=db_path)
collection = client.get_or_create_collection(
    name="papers",
    metadata={"hnsw:space": "cosine"}
)

print("🗂️  Created fresh collection")

# Embed and insert
success = 0
skipped = 0

for paper in tqdm(papers, desc="Embedding papers"):
    pmcid = paper.get("pmcid")
    abstract = paper.get("abstract", "").strip()
    
    if not pmcid or not abstract:
        skipped += 1
        continue
    
    try:
        title = paper.get("title", "").strip()
        text_input = f"{title}\n\n{abstract}" if title else abstract
        
        # Generate embedding
        result = genai.embed_content(
            model="models/embedding-001",
            content=text_input,
            task_type="retrieval_document"
        )
        embedding = result['embedding']
        
        # Prepare metadata
        metadata = {
            "title": title or "",
            "organism": paper.get("organism", ""),
            "journal": paper.get("journal", ""),
            "link": paper.get("link", ""),
        }
        year = paper.get("year")
        if year and isinstance(year, int):
            metadata["year"] = year
        
        # Insert
        collection.add(
            ids=[pmcid],
            documents=[text_input],
            metadatas=[metadata],
            embeddings=[embedding]
        )
        success += 1
    except Exception as e:
        print(f"\n⚠️  Failed {pmcid}: {e}")
        skipped += 1

print(f"\n✅ Finished! Total in collection: {collection.count()}")
print(f"   Success: {success} | Skipped: {skipped}")
