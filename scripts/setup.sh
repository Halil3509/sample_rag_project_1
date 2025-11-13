#!/bin/bash
# Setup script for Agentic RAG System

set -e

echo "========================================"
echo "Agentic RAG System - Setup"
echo "========================================"
echo ""

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "Error: Docker is not installed"
    echo "Please install Docker Desktop: https://www.docker.com/products/docker-desktop"
    exit 1
fi

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "Error: Docker Compose is not installed"
    echo "Please install Docker Compose"
    exit 1
fi

echo "✓ Docker installed"
echo "✓ Docker Compose installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cat > .env << 'EOF'
# PostgreSQL Configuration
POSTGRES_USER=raguser
POSTGRES_PASSWORD=ragpassword
POSTGRES_DB=ragdb
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DATABASE_URL=postgresql://raguser:ragpassword@localhost:5432/ragdb

# Ollama Configuration
OLLAMA_HOST=http://localhost:11434
LLM_MODEL=gemma2:2b

# Embedding Model Configuration
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# Arize Phoenix Configuration
PHOENIX_HOST=http://localhost:6006
PHOENIX_PROJECT_NAME=agentic-rag

# Backend Configuration
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000

# OpenWebUI Configuration
OPENWEBUI_PORT=3000

# RAG Configuration
CHUNK_SIZE=512
CHUNK_OVERLAP=128
TOP_K_RETRIEVAL=20
TOP_K_RERANK=5
SIMILARITY_THRESHOLD=0.7
MAX_CONVERSATION_HISTORY=10

# Model Configuration
TEMPERATURE_SYNTHESIS=0.7
TEMPERATURE_ANALYSIS=0.1
MAX_TOKENS=512
EOF
    echo "✓ Created .env file"
else
    echo "✓ .env file exists"
fi
echo ""

# Create sample_docs directory
if [ ! -d sample_docs ]; then
    echo "Creating sample_docs directory..."
    mkdir -p sample_docs
    echo "✓ Created sample_docs directory"
    echo "  → Place your documents (PDF, DOCX, TXT, etc.) in this directory"
else
    echo "✓ sample_docs directory exists"
fi
echo ""

# Start Docker services
echo "Starting Docker services..."
echo "This may take a few minutes on first run..."
docker-compose up -d

echo ""
echo "Waiting for services to be healthy..."
sleep 10

# Check service health
echo ""
echo "Checking service status..."
docker-compose ps

echo ""
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo ""
echo "1. Pull the LLM model (required, ~1.6GB):"
echo "   docker exec -it rag_ollama ollama pull gemma2:2b"
echo ""
echo "2. Add documents to ./sample_docs/"
echo ""
echo "3. Index documents:"
echo "   python3 -m venv venv"
echo "   source venv/bin/activate"
echo "   cd indexer && pip install -r requirements.txt"
echo "   python main.py ../sample_docs"
echo ""
echo "4. Access the system:"
echo "   • OpenWebUI: http://localhost:3000"
echo "   • API Docs:  http://localhost:8000/docs"
echo "   • Phoenix:   http://localhost:6006"
echo ""
echo "For detailed instructions, see README.md"
echo ""

