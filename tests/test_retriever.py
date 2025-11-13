"""Tests for the RAG retriever module."""
import pytest
from unittest.mock import Mock, patch, MagicMock
from llama_index.core.schema import TextNode, NodeWithScore


@pytest.mark.unit
class TestRAGRetriever:
    """Test cases for RAGRetriever class."""
    
    @patch('backend.rag.retriever.PGVectorStore')
    @patch('backend.rag.retriever.HuggingFaceEmbedding')
    def test_retriever_initialization(self, mock_embedding, mock_vector_store):
        """Test retriever initializes correctly."""
        from backend.rag.retriever import RAGRetriever
        
        retriever = RAGRetriever()
        
        assert retriever is not None
        assert hasattr(retriever, 'index')
        
    @patch('backend.rag.retriever.PGVectorStore')
    @patch('backend.rag.retriever.HuggingFaceEmbedding')
    @patch('backend.rag.retriever.VectorStoreIndex')
    def test_retrieve_with_valid_query(self, mock_index_class, mock_embedding, mock_vector_store, sample_nodes):
        """Test document retrieval with valid query."""
        from backend.rag.retriever import RAGRetriever
        
        # Mock the retriever
        mock_retriever = Mock()
        mock_retriever.retrieve = Mock(return_value=sample_nodes[:2])
        
        # Mock the index
        mock_index = Mock()
        mock_index.as_retriever = Mock(return_value=mock_retriever)
        mock_index_class.from_vector_store = Mock(return_value=mock_index)
        
        retriever = RAGRetriever()
        results = retriever.retrieve("test query", top_k=2)
        
        assert len(results) <= 2
        
    def test_retrieve_with_empty_query(self):
        """Test retrieval with empty query."""
        from backend.rag.retriever import RAGRetriever
        
        with patch('backend.rag.retriever.PGVectorStore'), \
             patch('backend.rag.retriever.HuggingFaceEmbedding'):
            retriever = RAGRetriever()
            
            # Empty query should return empty results or handle gracefully
            results = retriever.retrieve("", top_k=5)
            assert isinstance(results, list)
    
    @patch('backend.rag.retriever.PGVectorStore')
    @patch('backend.rag.retriever.HuggingFaceEmbedding')
    def test_get_context_string(self, mock_embedding, mock_vector_store, sample_nodes):
        """Test context string generation from nodes."""
        from backend.rag.retriever import RAGRetriever
        
        retriever = RAGRetriever()
        context = retriever.get_context_string(sample_nodes)
        
        assert isinstance(context, str)
        assert len(context) > 0
        assert "Machine learning" in context or context == ""  # Depending on implementation
        
    @patch('backend.rag.retriever.PGVectorStore')
    @patch('backend.rag.retriever.HuggingFaceEmbedding')
    def test_get_citations(self, mock_embedding, mock_vector_store, sample_nodes):
        """Test citation extraction from nodes."""
        from backend.rag.retriever import RAGRetriever
        
        retriever = RAGRetriever()
        citations = retriever.get_citations(sample_nodes)
        
        assert isinstance(citations, list)
        for citation in citations:
            assert 'text' in citation or 'source' in citation


@pytest.mark.integration
@pytest.mark.requires_postgres
class TestRAGRetrieverIntegration:
    """Integration tests for RAGRetriever with real database."""
    
    @pytest.mark.skip(reason="Requires running PostgreSQL instance")
    def test_retriever_with_real_database(self):
        """Test retriever with actual PostgreSQL connection."""
        from backend.rag.retriever import RAGRetriever
        
        retriever = RAGRetriever()
        results = retriever.retrieve("test query", top_k=5)
        
        assert isinstance(results, list)

