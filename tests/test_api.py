"""Tests for the FastAPI backend API."""
import pytest
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient


@pytest.mark.unit
class TestAPIEndpoints:
    """Test cases for API endpoints."""
    
    @patch('backend.api.routes.initialize_components')
    @patch('backend.observability.phoenix_client.initialize_phoenix')
    def test_root_endpoint(self, mock_phoenix, mock_init):
        """Test root endpoint returns correct information."""
        from backend.main import app
        
        client = TestClient(app)
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "endpoints" in data
    
    @patch('backend.api.routes.initialize_components')
    @patch('backend.observability.phoenix_client.initialize_phoenix')
    def test_models_endpoint(self, mock_phoenix, mock_init):
        """Test models listing endpoint."""
        from backend.main import app
        
        client = TestClient(app)
        response = client.get("/v1/models")
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
    
    @patch('backend.api.routes.agentic_rag')
    @patch('backend.api.routes.memory')
    @patch('backend.api.routes.initialize_components')
    @patch('backend.observability.phoenix_client.initialize_phoenix')
    def test_chat_completions_endpoint(self, mock_phoenix, mock_init, mock_memory, mock_agentic):
        """Test chat completions endpoint."""
        from backend.main import app
        
        # Mock the RAG system
        mock_agentic.process_query = Mock(return_value={
            "answer": "Test answer",
            "citations": [],
            "conversation_id": "test123"
        })
        
        # Mock memory
        mock_memory.generate_conversation_id = Mock(return_value="test123")
        mock_memory.add_message = Mock()
        
        client = TestClient(app)
        response = client.post(
            "/v1/chat/completions",
            json={
                "model": "gemma2-2b-rag",
                "messages": [
                    {"role": "user", "content": "What is AI?"}
                ]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "choices" in data
        assert len(data["choices"]) > 0
        assert "message" in data["choices"][0]
    
    @patch('backend.api.routes.initialize_components')
    @patch('backend.observability.phoenix_client.initialize_phoenix')
    def test_chat_completions_empty_message(self, mock_phoenix, mock_init):
        """Test chat completions with empty message."""
        from backend.main import app
        
        client = TestClient(app)
        response = client.post(
            "/v1/chat/completions",
            json={
                "model": "gemma2-2b-rag",
                "messages": []
            }
        )
        
        assert response.status_code == 400


@pytest.mark.unit
class TestHealthEndpoint:
    """Test cases for health check endpoint."""
    
    @patch('backend.api.routes.memory')
    @patch('backend.api.routes.retriever')
    @patch('backend.api.routes.llm')
    @patch('backend.api.routes.initialize_components')
    @patch('backend.observability.phoenix_client.initialize_phoenix')
    def test_health_check_healthy(self, mock_phoenix, mock_init, mock_llm, mock_retriever, mock_memory):
        """Test health check when all services are healthy."""
        from backend.main import app
        
        # Mock all components as healthy
        mock_memory.get_total_conversations = Mock(return_value=0)
        
        client = TestClient(app)
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "services" in data


@pytest.mark.integration
class TestAPIIntegration:
    """Integration tests for the full API."""
    
    @pytest.mark.skip(reason="Requires running backend services")
    def test_full_query_workflow(self):
        """Test complete query workflow from API to response."""
        from backend.main import app
        
        client = TestClient(app)
        
        # Index a document (if endpoint exists)
        # Make a query
        response = client.post(
            "/v1/chat/completions",
            json={
                "model": "gemma2-2b-rag",
                "messages": [
                    {"role": "user", "content": "Test query"}
                ]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "choices" in data

