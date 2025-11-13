"""End-to-end integration tests."""
import pytest
import requests
import time


@pytest.mark.integration
@pytest.mark.slow
class TestEndToEndWorkflow:
    """Test complete end-to-end workflows."""
    
    @pytest.fixture(scope="class")
    def backend_url(self):
        """Backend API URL."""
        return "http://localhost:8000"
    
    @pytest.fixture(scope="class")
    def wait_for_backend(self, backend_url):
        """Wait for backend to be ready."""
        max_retries = 30
        for i in range(max_retries):
            try:
                response = requests.get(f"{backend_url}/health", timeout=2)
                if response.status_code == 200:
                    return True
            except requests.exceptions.RequestException:
                pass
            time.sleep(1)
        pytest.skip("Backend not available")
    
    @pytest.mark.skip(reason="Requires running services")
    def test_complete_rag_workflow(self, backend_url, wait_for_backend):
        """Test complete RAG workflow: query -> retrieve -> generate."""
        # Test health endpoint
        response = requests.get(f"{backend_url}/health")
        assert response.status_code == 200
        
        # Test models endpoint
        response = requests.get(f"{backend_url}/v1/models")
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        
        # Test chat completion
        response = requests.post(
            f"{backend_url}/v1/chat/completions",
            json={
                "model": "gemma2-2b-rag",
                "messages": [
                    {"role": "user", "content": "What is machine learning?"}
                ]
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "choices" in data
        assert len(data["choices"]) > 0
        assert "message" in data["choices"][0]
        assert "content" in data["choices"][0]["message"]
    
    @pytest.mark.skip(reason="Requires running services")
    def test_conversation_memory(self, backend_url, wait_for_backend):
        """Test multi-turn conversation with memory."""
        conversation_id = "test-conv-001"
        
        # First message
        response1 = requests.post(
            f"{backend_url}/v1/chat/completions",
            json={
                "model": "gemma2-2b-rag",
                "messages": [
                    {"role": "user", "content": "What is AI?"}
                ],
                "conversation_id": conversation_id
            }
        )
        
        assert response1.status_code == 200
        
        # Follow-up message
        response2 = requests.post(
            f"{backend_url}/v1/chat/completions",
            json={
                "model": "gemma2-2b-rag",
                "messages": [
                    {"role": "user", "content": "What is AI?"},
                    {"role": "assistant", "content": response1.json()["choices"][0]["message"]["content"]},
                    {"role": "user", "content": "Can you explain more?"}
                ],
                "conversation_id": conversation_id
            }
        )
        
        assert response2.status_code == 200
        data2 = response2.json()
        assert "choices" in data2


@pytest.mark.integration
class TestDockerServices:
    """Test Docker service connectivity."""
    
    @pytest.mark.skip(reason="Requires running Docker Compose")
    def test_postgres_connectivity(self):
        """Test PostgreSQL connection."""
        import psycopg2
        
        try:
            conn = psycopg2.connect(
                host="localhost",
                port=5432,
                database="ragdb",
                user="raguser",
                password="ragpassword"
            )
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            assert result[0] == 1
            conn.close()
        except psycopg2.Error as e:
            pytest.fail(f"PostgreSQL connection failed: {e}")
    
    @pytest.mark.skip(reason="Requires running Docker Compose")
    @pytest.mark.requires_ollama
    def test_ollama_connectivity(self):
        """Test Ollama connection."""
        response = requests.get("http://localhost:11434/api/version")
        assert response.status_code == 200
    
    @pytest.mark.skip(reason="Requires running Docker Compose")
    def test_phoenix_connectivity(self):
        """Test Phoenix connection."""
        response = requests.get("http://localhost:6006")
        assert response.status_code == 200

