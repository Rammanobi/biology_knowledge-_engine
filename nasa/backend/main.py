"""
NASA Space Biology Knowledge Engine - Backend API
FastAPI server with hybrid search (semantic + keyword) and conversation memory
"""

from datetime import datetime
import os
from typing import Dict, List, Optional

import re
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import custom clients
from chroma_client import ChromaDBClient, EmbeddingClient
from firestore_client import FirestoreClient
from memory import ConversationMemory


# ============================================
# Helper Functions
# ============================================
def normalize_ai_text(text: str) -> str:
    """Convert Markdown-style bullet output into plain paragraphs."""
    if not text:
        return text

    # Strip common markdown emphasis markers
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text, flags=re.DOTALL)
    text = re.sub(r"__(.*?)__", r"\1", text, flags=re.DOTALL)
    text = re.sub(r"_(.*?)_", r"\1", text, flags=re.DOTALL)

    cleaned_lines: List[str] = []
    buffer: List[str] = []

    for raw_line in text.strip().splitlines():
        line = raw_line.strip()
        if not line:
            if buffer:
                cleaned_lines.append(" ".join(buffer))
                buffer = []
            cleaned_lines.append("")
            continue

        if line.startswith(("- ", "* ", "• ")):
            buffer.append(line[2:].strip())
        elif re.match(r"^[0-9]+\.\s+", line):
            buffer.append(re.sub(r"^[0-9]+\.\s+", "", line))
        else:
            if buffer:
                cleaned_lines.append(" ".join(buffer))
                buffer = []
            cleaned_lines.append(line)

    if buffer:
        cleaned_lines.append(" ".join(buffer))

    # Collapse multiple blank lines and join into paragraphs
    paragraphs: List[str] = []
    current_paragraph: List[str] = []
    for line in cleaned_lines:
        if line:
            current_paragraph.append(line)
        else:
            if current_paragraph:
                paragraphs.append(" ".join(current_paragraph))
                current_paragraph = []
    if current_paragraph:
        paragraphs.append(" ".join(current_paragraph))

    return "\n\n".join(paragraphs)


# Load environment variables (allow .env to override OS vars for hot reloads)
load_dotenv(override=True)

GEMINI_MODEL = None
GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "models/gemini-2.5-pro-preview-03-25")
try:
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    if gemini_api_key:
        genai.configure(api_key=gemini_api_key)
        GEMINI_MODEL = genai.GenerativeModel(GEMINI_MODEL_NAME)
        print(f"✅ Gemini chat model '{GEMINI_MODEL_NAME}' configured")
    else:
        print("⚠️ GEMINI_API_KEY not set. Chat responses will use fallback formatter.")
except Exception as e:
    GEMINI_MODEL = None
    print(f"⚠️ Failed to configure Gemini chat model '{GEMINI_MODEL_NAME}': {e}")

# ============================================
# Initialize FastAPI App
# ============================================
app = FastAPI(
    title="NASA Space Biology Knowledge Engine",
    description="Hybrid search API with semantic + keyword search, conversation memory, and robust fallbacks",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# Initialize Clients
# ============================================
chroma_client = ChromaDBClient()
# Prefer env var inside containers; fallback to local relative file for dev
_sa_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "../serviceAccountKey.json")
firestore_client = FirestoreClient(service_account_path=_sa_path)
embedding_client = EmbeddingClient()
memory_manager = ConversationMemory(firestore_client, strategy="dynamic")

# Query cache for performance
query_cache: Dict[str, List[Dict]] = {}

# ============================================
# Pydantic Models
# ============================================
class SearchRequest(BaseModel):
    query: str
    filters: Optional[Dict] = None
    session_id: Optional[str] = None
    remember_context: bool = False

class SearchResult(BaseModel):
    pmcid: str
    title: str
    year: Optional[int]
    organism: Optional[str]
    link: str
    snippet: str
    similarity_score: Optional[float] = None

class ChatRequest(BaseModel):
    query: str
    session_id: str
    remember_context: bool = True

class ChatResponse(BaseModel):
    answer: str
    sources: List[SearchResult]
    session_id: str

# ============================================
# Core Search Functions with Fallbacks
# ============================================
def semantic_search(query: str, filters: Optional[Dict] = None, n_results: int = 5) -> List[Dict]:
    """
    Semantic search via ChromaDB + embeddings
    
    Args:
        query: User query
        filters: Optional filters (year, organism)
        n_results: Number of results
    
    Returns:
        List of search results
    """
    if not chroma_client.is_available():
        raise ConnectionError("ChromaDB not available")
    
    # Generate query embedding
    query_embedding = embedding_client.embed_query(query)
    
    # Search ChromaDB
    results = chroma_client.search(
        query_embedding=query_embedding,
        n_results=n_results,
        filters=filters
    )
    
    # Extract PMCIDs and distances
    pmcids = results["ids"][0] if results["ids"] else []
    distances = results["distances"][0] if results["distances"] else []
    
    # Fetch full metadata from Firestore
    papers = []
    for pmcid, distance in zip(pmcids, distances):
        paper_data = firestore_client.get_paper(pmcid)
        if paper_data:
            papers.append({
                "pmcid": pmcid,
                "title": paper_data.get("title", ""),
                "year": paper_data.get("year"),
                "organism": paper_data.get("organism"),
                "link": paper_data.get("link", ""),
                "snippet": paper_data.get("abstract", "")[:200] + "...",
                "similarity_score": 1 - distance  # Convert distance to similarity
            })
    
    return papers

def keyword_search(query: str, limit: int = 5) -> List[Dict]:
    """
    Keyword search via Firestore (fallback)
    
    Args:
        query: User query
        limit: Max results
    
    Returns:
        List of matching papers
    """
    if not firestore_client.is_available():
        raise ConnectionError("Firestore not available")
    
    papers = firestore_client.keyword_search(query, limit=limit)
    
    results = []
    for paper in papers:
        results.append({
            "pmcid": paper.get("pmcid", ""),
            "title": paper.get("title", ""),
            "year": paper.get("year"),
            "organism": paper.get("organism"),
            "link": paper.get("link", ""),
            "snippet": paper.get("abstract", "")[:200] + "..."
        })
    
    return results

def get_policy_answer(query: str, filters: Optional[Dict] = None) -> List[Dict]:
    """
    Multi-level fallback search pipeline
    
    Level 1: Semantic search (ChromaDB + embeddings)
    Level 2: Keyword search (Firestore text matching)
    Level 3: Empty result with helpful message
    
    Args:
        query: User query
        filters: Optional filters
    
    Returns:
        List of search results
    """
    # Level 1: Try semantic search
    try:
        results = semantic_search(query, filters=filters)
        if results:
            return results
    except Exception as e:
        print(f"⚠️ Semantic search failed: {e}")
    
    # Level 2: Fallback to keyword search
    try:
        results = keyword_search(query)
        if results:
            return results
    except Exception as e:
        print(f"⚠️ Keyword search failed: {e}")
    
    # Level 3: Return empty with message
    return []


def _format_results_for_prompt(results: List[Dict]) -> str:
    if not results:
        return "No relevant papers found."
    lines = []
    for idx, paper in enumerate(results[:5], start=1):
        lines.append(
            f"{idx}. Title: {paper.get('title', 'N/A')} (PMCID: {paper.get('pmcid', 'N/A')}, Year: {paper.get('year', 'N/A')}, Organism: {paper.get('organism', 'unknown')})\n   Summary Snippet: {paper.get('snippet', '')}"
        )
    return "\n".join(lines)


def generate_chat_answer(query: str, results: List[Dict], context_messages: List[Dict]) -> str:
    """Create a conversational answer using Gemini if available, otherwise fall back to a rule-based response."""
    context_text = memory_manager.format_for_prompt(context_messages) if context_messages else "No prior conversation context available."
    sources_text = _format_results_for_prompt(results)

    prompt = f"""You are an expert assistant for the NASA Space Biology Knowledge Engine.
Use the provided conversation context and curated paper list to answer the new user question.
Requirements:
- Cite specific papers by PMCID when referencing findings.
- If the user asks for lists (e.g., "only the name"), respond with concise bullet points.
- If no papers are relevant, apologise briefly and suggest alternative search wording.
- Keep the tone professional, clear, and focused on space biology research.

Conversation Context:
{context_text}

Available Papers:
{sources_text}

User Question: {query}

Assistant Response:"""

    gemini_error: Optional[str] = None

    if GEMINI_MODEL:
        try:
            response = GEMINI_MODEL.generate_content(prompt)
            if response and hasattr(response, "text") and response.text:
                return normalize_ai_text(response.text)
        except Exception as e:
            gemini_error = str(e)
            print(f"⚠️ Gemini answer generation failed: {gemini_error}")

    # Fallback response if Gemini is unavailable or fails
    if results:
        summaries = []
        for paper in results[:5]:
            title = paper.get("title", "Untitled")
            pmcid = paper.get("pmcid", "N/A")
            year = paper.get("year", "N/A")
            organism = paper.get("organism", "various organisms")
            summaries.append(
                f"{title} ({year}) focuses on {organism} research (PMCID {pmcid})."
            )
        article_summary = " ".join(summaries)
        fallback = (
            "I couldn't generate a full narrative answer, but these papers stood out: "
            f"{article_summary}"
            " Use these PMCIDs to explore the details."
        )
        if gemini_error:
            fallback += f"\n\n(Gemini error details: {gemini_error})"
        return fallback
    else:
        message = "I couldn't find papers directly matching this request. Try rephrasing the question or using different keywords."
        if gemini_error:
            message += f"\n\n(Gemini error details: {gemini_error})"
        return message

# ============================================
# API Endpoints
# ============================================
@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "NASA Space Biology Knowledge Engine",
        "version": "1.0.0",
        "chroma_available": chroma_client.is_available(),
        "firestore_available": firestore_client.is_available()
    }

@app.post("/search", response_model=List[SearchResult])
def search(request: SearchRequest):
    """
    Hybrid search endpoint with robust fallbacks
    
    Args:
        request: SearchRequest with query, filters, session info
    
    Returns:
        List of search results
    """
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    # Check cache
    cache_key = f"{query}_{request.filters}"
    if cache_key in query_cache:
        print(f"✅ Cache hit for: {query}")
        return query_cache[cache_key]
    
    # Save query to conversation memory if requested
    if request.remember_context and request.session_id:
        memory_manager.add_message(
            session_id=request.session_id,
            role="user",
            content=query
        )
    
    # Execute search with fallbacks
    try:
        results = get_policy_answer(query, filters=request.filters)
        
        if not results:
            # Return helpful message if no results
            return []
        query_cache[cache_key] = results
        
        return results
    except Exception as e:
        print(f"❌ Search failed: {e}")
        raise HTTPException(status_code=500, detail="Search service temporarily unavailable. Please try again later.")

@app.get("/trends")
def trends():
    """
    Get publication trends (yearly and by organism)
    
    Returns:
        Dict with yearly counts and organism counts
    """
    try:
        return firestore_client.get_trends()
    except Exception as e:
        print(f"❌ Trends endpoint failed: {e}")
        raise HTTPException(status_code=500, detail="Unable to fetch trends data")

@app.get("/paper/{pmcid}")
def get_paper(pmcid: str):
    """
    Get full metadata for a specific paper
    
    Args:
        pmcid: PubMed Central ID
    
    Returns:
        Full paper metadata
    """
    try:
        paper = firestore_client.get_paper(pmcid)
        if not paper:
            raise HTTPException(status_code=404, detail=f"Paper {pmcid} not found")
        return paper
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Get paper failed: {e}")
        raise HTTPException(status_code=500, detail="Unable to fetch paper data")

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Conversational search with context memory
    
    Args:
        request: ChatRequest with query, session_id, memory flag
    
    Returns:
        ChatResponse with answer and sources
    """
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        # Get conversation context if enabled
        context = []
        if request.remember_context:
            context = memory_manager.get_context(request.session_id)
        
        # Search for relevant papers
        results = get_policy_answer(query)
        
        # Generate conversational answer using Gemini or fallback formatter
        answer = generate_chat_answer(query, results, context)
        
        # Save to conversation memory
        if request.remember_context:
            memory_manager.add_message(
                session_id=request.session_id,
                role="user",
                content=query
            )
            memory_manager.add_message(
                session_id=request.session_id,
                role="assistant",
                content=answer
            )
        
        return ChatResponse(
            answer=answer,
            sources=results[:5],
            session_id=request.session_id
        )
    except Exception as e:
        print(f"❌ Chat endpoint failed: {e}")
        raise HTTPException(status_code=500, detail="Chat service temporarily unavailable")

@app.get("/conversation/{session_id}")
def get_conversation(session_id: str, limit: int = 10):
    """
    Get conversation history for a session
    
    Args:
        session_id: Session identifier
        limit: Max messages to return
    
    Returns:
        List of messages
    """
    try:
        messages = firestore_client.get_conversation(session_id, limit=limit)
        return {"session_id": session_id, "messages": messages}
    except Exception as e:
        print(f"❌ Get conversation failed: {e}")
        raise HTTPException(status_code=500, detail="Unable to fetch conversation history")

@app.get("/health")
def health_check():
    """Detailed health check for all services"""
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "chroma": {
                "status": "healthy" if chroma_client.is_available() else "unavailable",
                "documents": chroma_client.collection.count() if chroma_client.is_available() else 0
            },
            "firestore": {
                "status": "healthy" if firestore_client.is_available() else "unavailable"
            },
            "embedding": {
                "status": "healthy" if embedding_client else "unavailable"
            }
        },
        "cache_size": len(query_cache)
    }

# ============================================
# Startup Event
# ============================================
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    print("🚀 Starting NASA Space Biology Knowledge Engine API")
    print(f"   ChromaDB: {'✅ Connected' if chroma_client.is_available() else '❌ Unavailable'}")
    print(f"   Firestore: {'✅ Connected' if firestore_client.is_available() else '❌ Unavailable'}")
    print("🌐 API ready at http://127.0.0.1:8000")
    print("📚 Docs available at http://127.0.0.1:8000/docs")

# ============================================
# Run with: uvicorn main:app --reload
# ============================================
