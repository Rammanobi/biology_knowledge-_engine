"""
Conversation Memory Manager - Multi-strategy context management
"""
from typing import List, Dict, Optional
from datetime import datetime
import google.generativeai as genai
import os


class ConversationMemory:
    def __init__(self, firestore_client, strategy: str = "sliding_window"):
        """
        Initialize conversation memory manager
        
        Args:
            firestore_client: Firestore client for persistence
            strategy: Memory strategy - "sliding_window", "summary", "dynamic"
        """
        self.fs_client = firestore_client
        self.strategy = strategy
        self.window_size = 3  # Keep last 3 turns for sliding window
        self.summary_threshold = 6  # Summarize after 6 turns
        
        # Configure Gemini for summarization
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-pro')
        else:
            self.model = None
    
    def add_message(self, session_id: str, role: str, content: str):
        """
        Add a message to conversation history
        
        Args:
            session_id: Session identifier
            role: "user" or "assistant"
            content: Message content
        """
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow()
        }
        self.fs_client.save_conversation(session_id, message)
    
    def get_context(self, session_id: str, similarity_score: Optional[float] = None) -> List[Dict]:
        """
        Get conversation context based on strategy
        
        Args:
            session_id: Session identifier
            similarity_score: Optional similarity score for dynamic retrieval
        
        Returns:
            List of context messages
        """
        if self.strategy == "sliding_window":
            return self._sliding_window(session_id)
        elif self.strategy == "summary":
            return self._with_summary(session_id)
        elif self.strategy == "dynamic":
            return self._dynamic_retrieval(session_id, similarity_score)
        else:
            return self._sliding_window(session_id)
    
    def _sliding_window(self, session_id: str) -> List[Dict]:
        """
        Sliding window: Keep last N messages
        
        Args:
            session_id: Session identifier
        
        Returns:
            Last N messages
        """
        messages = self.fs_client.get_conversation(session_id, limit=self.window_size * 2)
        return messages[-(self.window_size * 2):]  # Last N turns (user + assistant)
    
    def _with_summary(self, session_id: str) -> List[Dict]:
        """
        Summary strategy: Summarize old messages, keep recent ones
        
        Args:
            session_id: Session identifier
        
        Returns:
            Summary + recent messages
        """
        all_messages = self.fs_client.get_conversation(session_id, limit=50)
        
        if len(all_messages) <= self.summary_threshold:
            return all_messages
        
        # Split: old messages to summarize, recent to keep
        old_messages = all_messages[:-self.summary_threshold]
        recent_messages = all_messages[-self.summary_threshold:]
        
        # Generate summary of old messages
        summary = self._summarize_messages(old_messages)
        
        # Return summary + recent
        if summary:
            context = [{"role": "system", "content": f"Previous conversation summary: {summary}"}]
            context.extend(recent_messages)
            return context
        else:
            return recent_messages
    
    def _dynamic_retrieval(self, session_id: str, similarity_score: Optional[float]) -> List[Dict]:
        """
        Dynamic retrieval: Adjust context window based on similarity
        
        High similarity (>0.8) → fewer messages (focused)
        Low similarity (<0.6) → more messages (broader context)
        
        Args:
            session_id: Session identifier
            similarity_score: Similarity score from vector search
        
        Returns:
            Dynamically sized context
        """
        if similarity_score is None:
            similarity_score = 0.7  # Default
        
        # Adjust window size based on similarity
        if similarity_score > 0.8:
            limit = 2  # High confidence, need less context
        elif similarity_score < 0.6:
            limit = 6  # Low confidence, need more context
        else:
            limit = 4  # Medium confidence
        
        messages = self.fs_client.get_conversation(session_id, limit=limit * 2)
        return messages[-(limit * 2):]
    
    def _summarize_messages(self, messages: List[Dict]) -> str:
        """
        Summarize a list of messages using Gemini
        
        Args:
            messages: List of message dicts
        
        Returns:
            Summary string
        """
        if not self.model or not messages:
            return ""
        
        try:
            # Format conversation
            conversation_text = "\n".join([
                f"{msg['role']}: {msg['content']}" for msg in messages
            ])
            
            # Generate summary
            prompt = f"""Summarize the following conversation in 2-3 sentences, focusing on the main topics discussed and key findings:

{conversation_text}

Summary:"""
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"⚠️ Failed to generate summary: {e}")
            return ""
    
    def clear_session(self, session_id: str):
        """
        Clear conversation history for a session
        
        Args:
            session_id: Session identifier
        """
        # Note: Firestore deletion requires additional implementation
        # For now, just log
        print(f"Session {session_id} cleared (deletion not implemented)")
    
    def format_for_prompt(self, messages: List[Dict]) -> str:
        """
        Format messages for LLM prompt
        
        Args:
            messages: List of message dicts
        
        Returns:
            Formatted string
        """
        formatted = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            formatted.append(f"{role.capitalize()}: {content}")
        return "\n".join(formatted)
