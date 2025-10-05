"""
Firestore Client - Cloud database for metadata and conversations
"""
import firebase_admin
from firebase_admin import credentials, firestore
from typing import List, Dict, Optional
from datetime import datetime


class FirestoreClient:
    def __init__(self, service_account_path: str = "../serviceAccountKey.json"):
        """Initialize Firestore client"""
        self.db = None
        self._connect(service_account_path)
    
    def _connect(self, service_account_path: str):
        """Connect to Firestore"""
        try:
            # Check if already initialized
            if not firebase_admin._apps:
                cred = credentials.Certificate(service_account_path)
                firebase_admin.initialize_app(cred)
            
            self.db = firestore.client()
            print("✅ Connected to Firestore")
        except Exception as e:
            print(f"⚠️ Firestore connection failed: {e}")
            self.db = None
    
    def get_paper(self, pmcid: str) -> Optional[Dict]:
        """
        Get full paper metadata by PMCID
        
        Args:
            pmcid: PubMed Central ID
        
        Returns:
            Paper data dict or None
        """
        if not self.db:
            return None
        
        try:
            doc = self.db.collection("papers1").document(pmcid).get()
            if doc.exists:
                return doc.to_dict()
            return None
        except Exception as e:
            print(f"⚠️ Failed to get paper {pmcid}: {e}")
            return None
    
    def get_papers(self, pmcids: List[str]) -> List[Dict]:
        """
        Get multiple papers by PMCIDs
        
        Args:
            pmcids: List of PubMed Central IDs
        
        Returns:
            List of paper data dicts
        """
        papers = []
        for pmcid in pmcids:
            paper = self.get_paper(pmcid)
            if paper:
                papers.append(paper)
        return papers
    
    def keyword_search(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Simple keyword search in titles and abstracts
        
        Args:
            query: Search query
            limit: Max results
        
        Returns:
            List of matching papers
        """
        if not self.db:
            return []
        
        try:
            query_lower = query.lower()
            papers_ref = self.db.collection("papers1").stream()
            
            matches = []
            for doc in papers_ref:
                data = doc.to_dict()
                title = data.get("title", "").lower()
                abstract = data.get("abstract", "").lower()
                
                # Check if query appears in title or abstract
                if query_lower in title or query_lower in abstract:
                    matches.append(data)
                    if len(matches) >= limit:
                        break
            
            return matches
        except Exception as e:
            print(f"⚠️ Keyword search failed: {e}")
            return []
    
    def get_trends(self) -> Dict:
        """
        Get aggregated statistics for trends
        
        Returns:
            Dict with yearly and organism counts
        """
        if not self.db:
            return {"yearly": {}, "organisms": {}}
        
        try:
            papers_ref = self.db.collection("papers1").stream()
            
            year_count = {}
            organism_count = {}
            
            for doc in papers_ref:
                data = doc.to_dict()
                
                # Count by year
                year = data.get("year")
                if year:
                    year_count[year] = year_count.get(year, 0) + 1
                
                # Count by organism
                organism = data.get("organism", "other")
                organism_count[organism] = organism_count.get(organism, 0) + 1
            
            return {
                "yearly": dict(sorted(year_count.items())),
                "organisms": dict(sorted(organism_count.items(), key=lambda x: x[1], reverse=True))
            }
        except Exception as e:
            print(f"⚠️ Failed to get trends: {e}")
            return {"yearly": {}, "organisms": {}}
    
    def save_conversation(self, session_id: str, message: Dict):
        """
        Save a conversation message
        
        Args:
            session_id: Unique session identifier
            message: Message data with role, content, timestamp
        """
        if not self.db:
            return
        
        try:
            self.db.collection("conversations").document(session_id).collection("messages").add({
                "role": message.get("role"),
                "content": message.get("content"),
                "timestamp": message.get("timestamp", datetime.utcnow())
            })
        except Exception as e:
            print(f"⚠️ Failed to save conversation: {e}")
    
    def get_conversation(self, session_id: str, limit: int = 10) -> List[Dict]:
        """
        Get conversation history
        
        Args:
            session_id: Unique session identifier
            limit: Max messages to retrieve
        
        Returns:
            List of messages ordered by timestamp
        """
        if not self.db:
            return []
        
        try:
            messages_ref = (
                self.db.collection("conversations")
                .document(session_id)
                .collection("messages")
                .order_by("timestamp", direction=firestore.Query.DESCENDING)
                .limit(limit)
            )
            
            messages = []
            for doc in messages_ref.stream():
                messages.append(doc.to_dict())
            
            return list(reversed(messages))  # Oldest first
        except Exception as e:
            print(f"⚠️ Failed to get conversation: {e}")
            return []
    
    def is_available(self):
        """Check if Firestore is available"""
        return self.db is not None
