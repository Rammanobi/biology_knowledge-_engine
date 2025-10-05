import os
import json
from tqdm import tqdm
from chromadb import PersistentClient
import google.generativeai as genai

# ---------------------------------
# Config
# ---------------------------------

# Path to enriched dataset
DATA_FILE = "enriched_papers.json"

# Chroma DB location
CHROMA_PATH = "./chroma_db"

# Embedding model (Gemini embedding model)
EMBED_MODEL = "models/gemini-embedding-001"

# Rate limiting: DISABLED for paid account
# No delays needed with paid Google Cloud account
RATE_LIMIT_DELAY = 0.0

# Batch processing: DISABLED for paid account
BATCH_SIZE = 0
BATCH_PAUSE = 0.0

# ---------------------------------
# Setup Clients
# ---------------------------------

def configure_gemini():
    """Configure Gemini API with API key from environment."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it:")
        print("   PowerShell: $env:GEMINI_API_KEY = 'your-key'")
        print("   Or use: setx GEMINI_API_KEY 'your-key' (persistent)")
        raise ValueError("Missing GEMINI_API_KEY environment variable")
    genai.configure(api_key=api_key)


def get_chroma_client():
    """Initialize ChromaDB persistent client."""
    return PersistentClient(path=CHROMA_PATH)


# ---------------------------------
# Build Embeddings + Insert
# ---------------------------------

def main():
    # Load enriched papers
    if not os.path.exists(DATA_FILE):
        print(f"❌ {DATA_FILE} not found. Run 'python enrich_papers.py' first.")
        return

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        papers = json.load(f)

    print(f"📚 Loaded {len(papers)} papers from {DATA_FILE}")

    # Initialize clients
    configure_gemini()
    chroma_client = get_chroma_client()

    # Create or get collection
    collection = chroma_client.get_or_create_collection(
        name="papers",
        metadata={"hnsw:space": "cosine"}  # cosine similarity metric
    )

    print(f"🗂️  Collection 'papers' ready (existing count: {collection.count()})")

    # Get existing IDs to skip already-embedded papers
    try:
        existing_ids = set(collection.get()['ids'])
        print(f"📋 Found {len(existing_ids)} papers already embedded. Will skip them.")
    except Exception:
        existing_ids = set()

    # Process papers
    success = 0
    skipped = 0
    failed = 0
    resumed = 0

    for paper in tqdm(papers, desc="Embedding papers"):
        pmcid = paper.get("pmcid")
        if not pmcid:
            skipped += 1
            continue

        # Skip if already embedded (resume logic)
        if pmcid in existing_ids:
            resumed += 1
            continue

        # Skip if no abstract (embeddings need text)
        abstract = paper.get("abstract", "").strip()
        if not abstract:
            skipped += 1
            continue

        # Combine title + abstract for embedding
        title = paper.get("title", "").strip()
        text_input = f"{title}\n\n{abstract}" if title else abstract

        try:
            # Generate embedding via Gemini
            result = genai.embed_content(
                model=EMBED_MODEL,
                content=text_input,
                task_type="retrieval_document"
            )
            embedding = result['embedding']

            # Prepare metadata (ChromaDB requires string/int/float/bool values)
            metadata = {
                "title": title or "",
                "organism": paper.get("organism", ""),
                "journal": paper.get("journal", ""),
                "link": paper.get("link", ""),
            }
            # Year: convert to int if present, else omit
            year = paper.get("year")
            if year and isinstance(year, int):
                metadata["year"] = year

            # Insert into ChromaDB
            collection.add(
                ids=[pmcid],
                documents=[text_input],
                metadatas=[metadata],
                embeddings=[embedding]
            )

            success += 1

            # No rate limiting needed for paid account - full speed!

        except Exception as e:
            error_msg = str(e)
            # Check if it's a quota error
            if "429" in error_msg or "quota" in error_msg.lower():
                print(f"\n⚠️  Quota exceeded at {pmcid}. Processed {success} papers so far.")
                print("   Wait 24 hours or upgrade to paid tier, then re-run to resume.")
                break
            else:
                print(f"\n⚠️  Failed to embed {pmcid}: {e}")
                failed += 1

    print(f"\n✅ Finished building Chroma DB at {CHROMA_PATH}")
    print(f"   Success: {success} | Resumed (skipped): {resumed} | Skipped (no abstract): {skipped} | Failed: {failed}")
    print(f"   Total in collection: {collection.count()}")


if __name__ == "__main__":
    main()
