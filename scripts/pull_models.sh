#!/bin/bash
# Pull required models for the Agentic RAG System

set -e

echo "========================================"
echo "Pulling Required Models"
echo "========================================"
echo ""

# Check if Ollama container is running
if ! docker ps | grep -q rag_ollama; then
    echo "Error: Ollama container is not running"
    echo "Please run: docker-compose up -d"
    exit 1
fi

# Pull LLM model
echo "Pulling LLM model: gemma2:2b (~1.6GB)"
echo "This may take several minutes..."
docker exec -it rag_ollama ollama pull gemma2:2b

echo ""
echo "✓ Model pulled successfully!"
echo ""
echo "To verify:"
echo "  docker exec -it rag_ollama ollama list"
echo ""

