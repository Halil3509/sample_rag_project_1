"""Tests for the contextual reranker module."""
import pytest
from unittest.mock import Mock, patch
from llama_index.core.schema import TextNode, NodeWithScore


@pytest.mark.unit
class TestContextualReranker:
    """Test cases for ContextualReranker class."""
    
    def test_reranker_initialization(self):
        """Test reranker initializes correctly."""
        with patch('backend.rag.reranker.CrossEncoder'):
            from backend.rag.reranker import ContextualReranker
            
            reranker = ContextualReranker()
            
            assert reranker is not None
            assert hasattr(reranker, 'model')
    
    def test_rerank_nodes(self, sample_nodes):
        """Test node re-ranking functionality."""
        with patch('backend.rag.reranker.CrossEncoder') as mock_cross_encoder:
            from backend.rag.reranker import ContextualReranker
            
            # Mock the cross-encoder predictions
            mock_model = Mock()
            mock_model.predict = Mock(return_value=[0.9, 0.7, 0.5])
            mock_cross_encoder.return_value = mock_model
            
            reranker = ContextualReranker()
            reranked = reranker.rerank("test query", sample_nodes, top_k=2)
            
            assert len(reranked) <= 2
            assert isinstance(reranked, list)
    
    def test_rerank_with_empty_nodes(self):
        """Test re-ranking with empty node list."""
        with patch('backend.rag.reranker.CrossEncoder'):
            from backend.rag.reranker import ContextualReranker
            
            reranker = ContextualReranker()
            reranked = reranker.rerank("test query", [], top_k=5)
            
            assert isinstance(reranked, list)
            assert len(reranked) == 0
    
    def test_rerank_with_conversation_context(self, sample_nodes):
        """Test re-ranking with conversation context."""
        with patch('backend.rag.reranker.CrossEncoder') as mock_cross_encoder:
            from backend.rag.reranker import ContextualReranker
            
            mock_model = Mock()
            mock_model.predict = Mock(return_value=[0.9, 0.7, 0.5])
            mock_cross_encoder.return_value = mock_model
            
            reranker = ContextualReranker()
            conv_context = "Previous conversation about AI"
            reranked = reranker.rerank_with_conversation_context(
                "test query", conv_context, sample_nodes, top_k=2
            )
            
            assert len(reranked) <= 2
            assert isinstance(reranked, list)


@pytest.mark.unit
class TestRerankingLogic:
    """Test the re-ranking algorithm logic."""
    
    def test_score_ordering(self, sample_nodes):
        """Test that nodes are correctly ordered by score."""
        with patch('backend.rag.reranker.CrossEncoder') as mock_cross_encoder:
            from backend.rag.reranker import ContextualReranker
            
            # Return descending scores
            mock_model = Mock()
            mock_model.predict = Mock(return_value=[0.5, 0.9, 0.7])
            mock_cross_encoder.return_value = mock_model
            
            reranker = ContextualReranker()
            reranked = reranker.rerank("test query", sample_nodes, top_k=3)
            
            # Verify nodes are in descending order by score
            if len(reranked) > 1:
                for i in range(len(reranked) - 1):
                    assert reranked[i].score >= reranked[i + 1].score

