"""
ChromaDB Client - Vector database connection for semantic search
"""
import os
from chromadb import PersistentClient
import google.generativeai as genai


class ChromaDBClient:
    def __init__(self, db_path: str = None):
        """Initialize ChromaDB client with persistence"""
        # Allow container deploys to override path via env var
        self.db_path = db_path or os.getenv("CHROMA_DB_PATH", "../chroma_db")
        self.client = None
        self.collection = None
        self._connect()
    
    def _connect(self):
        """Connect to ChromaDB"""
        try:
            # Try with default settings first
            self.client = PersistentClient(path=self.db_path)
            self.collection = self.client.get_collection(name="papers")
            print(f"✅ Connected to ChromaDB at {self.db_path}")
            print(f"   Collection 'papers' has {self.collection.count()} documents")
        except Exception as e:
            print(f"⚠️ ChromaDB connection failed: {e}")
            print(f"   Tip: Delete '{self.db_path}' and run 'python build_chroma.py' to rebuild")
            self.client = None
            self.collection = None
    
    def search(self, query_embedding: list, n_results: int = 5, filters: dict = None):
        """
        Semantic search using embeddings
        
        Args:
            query_embedding: Vector embedding of the query
            n_results: Number of results to return
            filters: Optional filters (e.g., {"year": 2024, "organism": "mouse"})
        
        Returns:
            Search results with ids, distances, metadatas
        """
        if not self.collection:
            raise ConnectionError("ChromaDB not connected")
        
        try:
            where_clause = None
            if filters:
                # Build where clause for filtering
                conditions = []
                for key, value in filters.items():
                    if value:
                        conditions.append({key: {"$eq": value}})
                if conditions:
                    where_clause = {"$and": conditions} if len(conditions) > 1 else conditions[0]
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where_clause if where_clause else None
            )
            return results
        except Exception as e:
            print(f"⚠️ ChromaDB search failed: {e}")
            raise
    
    def get_by_id(self, pmcid: str):
        """Get a specific paper by PMCID"""
        if not self.collection:
            raise ConnectionError("ChromaDB not connected")
        
        try:
            result = self.collection.get(ids=[pmcid])
            return result
        except Exception as e:
            print(f"⚠️ Failed to get document {pmcid}: {e}")
            return None
    
    def is_available(self):
        """Check if ChromaDB is available"""
        return self.collection is not None


class EmbeddingClient:
    def __init__(self):
        """Initialize Gemini embedding client"""
        self.model = "models/embedding-001"
        self._configure()
    
    def _configure(self):
        """Configure Gemini API"""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("⚠️ GEMINI_API_KEY not set")
            return
        genai.configure(api_key=api_key)
        print("✅ Gemini embedding client configured")
    
    def embed_query(self, text: str) -> list:
        """
        Generate embedding for a query text
        
        Args:
            text: Query text to embed
        
        Returns:
            List of floats (embedding vector)
        """
        try:
            result = genai.embed_content(
                model=self.model,
                content=text,
                task_type="retrieval_query"
            )
            return result['embedding']
        except Exception as e:
            print(f"⚠️ Embedding generation failed: {e}")
            raise
