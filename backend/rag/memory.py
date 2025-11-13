"""Conversation memory management."""
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy import create_engine, text
import json
import uuid

import config


class ConversationMemory:
    """Manages conversation history in PostgreSQL."""
    
    def __init__(self):
        """Initialize the conversation memory with database connection."""
        self.db_engine = create_engine(config.DATABASE_URL)
    
    def generate_conversation_id(self) -> str:
        """Generate a new conversation ID."""
        return str(uuid.uuid4())
    
    def add_message(
        self, 
        conversation_id: str, 
        role: str, 
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Add a message to the conversation history.
        
        Args:
            conversation_id: Unique conversation identifier
            role: Message role (user/assistant/system)
            content: Message content
            metadata: Optional metadata dictionary
        """
        with self.db_engine.connect() as conn:
            conn.execute(
                text("""
                    INSERT INTO conversation_history 
                    (conversation_id, role, content, metadata)
                    VALUES (:conv_id, :role, :content, :metadata)
                """),
                {
                    "conv_id": conversation_id,
                    "role": role,
                    "content": content,
                    "metadata": json.dumps(metadata or {})
                }
            )
            conn.commit()
    
    def get_conversation(
        self, 
        conversation_id: str, 
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve conversation history.
        
        Args:
            conversation_id: Unique conversation identifier
            limit: Maximum number of messages to retrieve (most recent)
            
        Returns:
            List of message dictionaries
        """
        if limit is None:
            limit = config.MAX_CONVERSATION_HISTORY
        
        with self.db_engine.connect() as conn:
            result = conn.execute(
                text("""
                    SELECT role, content, created_at, metadata
                    FROM conversation_history
                    WHERE conversation_id = :conv_id
                    ORDER BY created_at DESC
                    LIMIT :limit
                """),
                {"conv_id": conversation_id, "limit": limit}
            )
            
            messages = []
            for row in result:
                messages.append({
                    "role": row[0],
                    "content": row[1],
                    "created_at": row[2],
                    "metadata": json.loads(row[3]) if row[3] else {}
                })
            
            # Return in chronological order
            return list(reversed(messages))
    
    def get_conversation_context(
        self, 
        conversation_id: str, 
        limit: Optional[int] = None
    ) -> str:
        """
        Get formatted conversation context for RAG.
        
        Args:
            conversation_id: Unique conversation identifier
            limit: Maximum number of messages to include
            
        Returns:
            Formatted conversation context string
        """
        messages = self.get_conversation(conversation_id, limit)
        
        if not messages:
            return ""
        
        context_parts = ["Previous conversation:"]
        for msg in messages:
            role = msg["role"].capitalize()
            content = msg["content"]
            context_parts.append(f"{role}: {content}")
        
        return "\n".join(context_parts)
    
    def clear_conversation(self, conversation_id: str):
        """
        Clear all messages for a conversation.
        
        Args:
            conversation_id: Unique conversation identifier
        """
        with self.db_engine.connect() as conn:
            conn.execute(
                text("DELETE FROM conversation_history WHERE conversation_id = :conv_id"),
                {"conv_id": conversation_id}
            )
            conn.commit()
    
    def get_total_conversations(self) -> int:
        """Get total number of unique conversations."""
        with self.db_engine.connect() as conn:
            result = conn.execute(
                text("SELECT COUNT(DISTINCT conversation_id) FROM conversation_history")
            )
            return result.scalar() or 0

