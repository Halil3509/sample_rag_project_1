"""Contextual re-ranking implementation."""
from typing import List, Tuple
from sentence_transformers import CrossEncoder
from llama_index.core.schema import NodeWithScore

import config


class ContextualReranker:
    """Re-ranks retrieved documents using cross-encoder model."""
    
    def __init__(self):
        """Initialize the cross-encoder model for re-ranking."""
        # Use a lightweight cross-encoder model
        self.model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
    
    def rerank(
        self, 
        query: str, 
        nodes: List[NodeWithScore],
        top_k: int = None
    ) -> List[NodeWithScore]:
        """
        Re-rank nodes using contextual embeddings.
        
        Args:
            query: The user query
            nodes: List of retrieved nodes with scores
            top_k: Number of top results to return (default from config)
            
        Returns:
            Re-ranked list of nodes
        """
        if not nodes:
            return []
        
        if top_k is None:
            top_k = config.TOP_K_RERANK
        
        # Prepare query-document pairs
        pairs = [(query, node.text) for node in nodes]
        
        # Get cross-encoder scores
        scores = self.model.predict(pairs)
        
        # Create new nodes with updated scores
        reranked_nodes = []
        for node, score in zip(nodes, scores):
            # Update the node's score
            node.score = float(score)
            reranked_nodes.append(node)
        
        # Sort by score (descending)
        reranked_nodes.sort(key=lambda x: x.score, reverse=True)
        
        # Return top-k
        return reranked_nodes[:top_k]
    
    def rerank_with_conversation_context(
        self,
        query: str,
        conversation_context: str,
        nodes: List[NodeWithScore],
        top_k: int = None
    ) -> List[NodeWithScore]:
        """
        Re-rank nodes considering conversation context.
        
        Args:
            query: The current user query
            conversation_context: Previous conversation context
            nodes: List of retrieved nodes
            top_k: Number of top results to return
            
        Returns:
            Re-ranked list of nodes
        """
        if not nodes:
            return []
        
        # Combine query with conversation context
        enhanced_query = f"{conversation_context}\n\nCurrent question: {query}"
        
        # Use standard reranking with enhanced query
        return self.rerank(enhanced_query, nodes, top_k)

