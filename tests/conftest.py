"""Pytest configuration and fixtures."""
import os
import sys
import pytest
from unittest.mock import Mock, MagicMock
from typing import Generator

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'indexer'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'evaluator'))


@pytest.fixture
def mock_database_url():
    """Mock database URL for testing."""
    return "postgresql://testuser:testpass@localhost:5432/testdb"


@pytest.fixture
def mock_vector_store():
    """Mock vector store for testing."""
    mock_store = Mock()
    mock_store.query = Mock(return_value=[])
    mock_store.add = Mock()
    return mock_store


@pytest.fixture
def mock_llm():
    """Mock LLM for testing."""
    mock = Mock()
    mock.complete = Mock(return_value=Mock(text="Test response"))
    mock.chat = Mock(return_value=Mock(message=Mock(content="Test response")))
    return mock


@pytest.fixture
def mock_embeddings():
    """Mock embeddings model for testing."""
    mock = Mock()
    mock.get_text_embedding = Mock(return_value=[0.1] * 384)
    mock.get_query_embedding = Mock(return_value=[0.1] * 384)
    return mock


@pytest.fixture
def sample_documents():
    """Sample documents for testing."""
    return [
        {
            "id": "doc1",
            "text": "Machine learning is a subset of artificial intelligence.",
            "metadata": {"source": "test.pdf", "page": 1}
        },
        {
            "id": "doc2",
            "text": "Natural language processing enables computers to understand human language.",
            "metadata": {"source": "test.pdf", "page": 2}
        },
        {
            "id": "doc3",
            "text": "Vector databases store high-dimensional embeddings.",
            "metadata": {"source": "test2.pdf", "page": 1}
        }
    ]


@pytest.fixture
def sample_nodes():
    """Sample retrieval nodes for testing."""
    from llama_index.core.schema import TextNode, NodeWithScore
    
    nodes = [
        NodeWithScore(
            node=TextNode(
                text="Machine learning is a subset of AI",
                metadata={"source": "test.pdf", "page": 1}
            ),
            score=0.95
        ),
        NodeWithScore(
            node=TextNode(
                text="NLP processes human language",
                metadata={"source": "test.pdf", "page": 2}
            ),
            score=0.85
        ),
        NodeWithScore(
            node=TextNode(
                text="Vector databases store embeddings",
                metadata={"source": "test2.pdf", "page": 1}
            ),
            score=0.75
        )
    ]
    return nodes


@pytest.fixture
def sample_conversation_history():
    """Sample conversation history for testing."""
    return [
        {"role": "user", "content": "What is machine learning?"},
        {"role": "assistant", "content": "Machine learning is a subset of AI..."},
        {"role": "user", "content": "Can you explain more?"}
    ]


@pytest.fixture(autouse=True)
def reset_environment():
    """Reset environment variables before each test."""
    original_env = os.environ.copy()
    
    # Set test environment variables
    os.environ.update({
        "POSTGRES_USER": "testuser",
        "POSTGRES_PASSWORD": "testpass",
        "POSTGRES_DB": "testdb",
        "POSTGRES_HOST": "localhost",
        "POSTGRES_PORT": "5432",
        "DATABASE_URL": "postgresql://testuser:testpass@localhost:5432/testdb",
        "OLLAMA_HOST": "http://localhost:11434",
        "LLM_MODEL": "gemma2:2b",
        "EMBEDDING_MODEL": "sentence-transformers/all-MiniLM-L6-v2",
        "CHUNK_SIZE": "512",
        "CHUNK_OVERLAP": "128",
        "TOP_K_RETRIEVAL": "20",
        "TOP_K_RERANK": "5",
    })
    
    yield
    
    # Restore original environment
    os.environ.clear()
    os.environ.update(original_env)

