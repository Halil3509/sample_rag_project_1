"""RAG retrieval implementation using LlamaIndex."""
from typing import List, Dict, Any, Optional
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.core.retrievers import VectorIndexRetriever
from llama_index.core.schema import NodeWithScore

import config


class RAGRetriever:
    """Handles document retrieval from the vector store."""
    
    def __init__(self):
        """Initialize the retriever with vector store and embedding model."""
        # Initialize embedding model
        self.embed_model = HuggingFaceEmbedding(
            model_name=config.EMBEDDING_MODEL
        )
        
        # Initialize vector store
        self.vector_store = PGVectorStore.from_params(
            database=config.POSTGRES_DB,
            host=config.POSTGRES_HOST,
            password=config.POSTGRES_PASSWORD,
            port=config.POSTGRES_PORT,
            user=config.POSTGRES_USER,
            table_name=config.VECTOR_STORE_TABLE,
            embed_dim=config.VECTOR_DIMENSION,
        )
        
        # Create index from existing vector store
        self.index = VectorStoreIndex.from_vector_store(
            vector_store=self.vector_store,
            embed_model=self.embed_model
        )
        
        # Create retriever
        self.retriever = VectorIndexRetriever(
            index=self.index,
            similarity_top_k=config.TOP_K_RETRIEVAL,
        )
    
    def retrieve(
        self, 
        query: str, 
        top_k: Optional[int] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[NodeWithScore]:
        """
        Retrieve relevant documents for a query.
        
        Args:
            query: The search query
            top_k: Number of results to return (default from config)
            filters: Optional metadata filters
            
        Returns:
            List of nodes with similarity scores
        """
        if top_k is not None:
            self.retriever.similarity_top_k = top_k
        
        # Retrieve nodes
        nodes = self.retriever.retrieve(query)
        
        # Filter by similarity threshold
        filtered_nodes = [
            node for node in nodes 
            if node.score >= config.SIMILARITY_THRESHOLD
        ]
        
        return filtered_nodes
    
    def get_context_string(self, nodes: List[NodeWithScore]) -> str:
        """
        Convert retrieved nodes into a context string for the LLM.
        
        Args:
            nodes: List of retrieved nodes
            
        Returns:
            Formatted context string
        """
        if not nodes:
            return "No relevant information found in the knowledge base."
        
        context_parts = []
        for i, node in enumerate(nodes, 1):
            source = node.metadata.get('source_file', 'Unknown')
            chunk_id = node.metadata.get('chunk_id', f'chunk_{i}')
            text = node.text
            
            context_parts.append(
                f"[Source {i}: {source} ({chunk_id})]\n{text}\n"
            )
        
        return "\n".join(context_parts)
    
    def get_citations(self, nodes: List[NodeWithScore]) -> List[Dict[str, Any]]:
        """
        Extract citation information from retrieved nodes.
        
        Args:
            nodes: List of retrieved nodes
            
        Returns:
            List of citation dictionaries
        """
        citations = []
        for node in nodes:
            citation = {
                "text": node.text[:200] + "..." if len(node.text) > 200 else node.text,
                "source": node.metadata.get('source_file', 'Unknown'),
                "page": node.metadata.get('page_number'),
                "score": float(node.score) if node.score else 0.0,
                "chunk_id": node.metadata.get('chunk_id'),
            }
            citations.append(citation)
        
        return citations

