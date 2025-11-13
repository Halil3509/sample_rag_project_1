#!/bin/bash

# Demo script for Agentic RAG System
# This script runs a complete demonstration of the system

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}   Agentic RAG System - Demo Script${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running${NC}"
    echo "Please start Docker and try again"
    exit 1
fi

echo -e "${GREEN}✓ Docker is running${NC}"

# Check if services are running
cd "$PROJECT_ROOT"

if ! docker-compose ps | grep -q "Up"; then
    echo -e "${YELLOW}Services not running. Starting services...${NC}"
    docker-compose up -d
    echo -e "${YELLOW}Waiting for services to be ready (60 seconds)...${NC}"
    sleep 60
fi

echo -e "${GREEN}✓ Services are running${NC}"

# Check if Ollama model is available
echo ""
echo -e "${BLUE}Checking Ollama model...${NC}"
if ! docker exec rag_ollama ollama list | grep -q "gemma2:2b"; then
    echo -e "${YELLOW}Gemma 2B model not found. Pulling model (this may take 3-5 minutes)...${NC}"
    docker exec -it rag_ollama ollama pull gemma2:2b
fi

echo -e "${GREEN}✓ LLM model available${NC}"

# Health check
echo ""
echo -e "${BLUE}Running health checks...${NC}"
if curl -s http://localhost:8000/health | grep -q "healthy"; then
    echo -e "${GREEN}✓ Backend API is healthy${NC}"
else
    echo -e "${YELLOW}⚠ Backend API health check inconclusive${NC}"
fi

# Check metrics
echo ""
echo -e "${BLUE}Checking system metrics...${NC}"
curl -s http://localhost:8000/metrics | python3 -m json.tool || echo -e "${YELLOW}⚠ Could not retrieve metrics${NC}"

# Demo queries
echo ""
echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}   Running Demo Queries${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""

# Query 1: Simple question
echo -e "${YELLOW}Query 1: What is machine learning?${NC}"
echo ""
curl -s -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [{"role": "user", "content": "What is machine learning?"}]
  }' | python3 -c "import sys, json; response=json.load(sys.stdin); print('Response:', response['choices'][0]['message']['content']); print('\nCitations:', len(response.get('citations', [])))" 2>/dev/null || echo -e "${RED}Query failed${NC}"

echo ""
echo -e "${GREEN}─────────────────────────────────────────${NC}"
echo ""

# Query 2: Another question
echo -e "${YELLOW}Query 2: Explain neural networks${NC}"
echo ""
curl -s -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [{"role": "user", "content": "Explain neural networks"}]
  }' | python3 -c "import sys, json; response=json.load(sys.stdin); print('Response:', response['choices'][0]['message']['content']); print('\nCitations:', len(response.get('citations', [])))" 2>/dev/null || echo -e "${RED}Query failed${NC}"

echo ""
echo -e "${GREEN}─────────────────────────────────────────${NC}"
echo ""

# Display service URLs
echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}   Service URLs${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""
echo -e "${GREEN}OpenWebUI:${NC}      http://localhost:3000"
echo -e "${GREEN}Backend API:${NC}    http://localhost:8000"
echo -e "${GREEN}API Docs:${NC}       http://localhost:8000/docs"
echo -e "${GREEN}Arize Phoenix:${NC}  http://localhost:6006"
echo ""

# Instructions
echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}   Next Steps${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""
echo "1. Open OpenWebUI: http://localhost:3000"
echo "2. Configure connection:"
echo "   - Settings → Connections → Add OpenAI"
echo "   - Base URL: http://backend:8000/v1"
echo "   - API Key: sk-test (any string)"
echo "3. Select model: gemma2-2b-rag"
echo "4. Start chatting!"
echo ""
echo "5. View traces in Phoenix: http://localhost:6006"
echo "6. Check API docs: http://localhost:8000/docs"
echo ""

# Offer to open browser
read -p "Open OpenWebUI in browser? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if command -v open &> /dev/null; then
        open http://localhost:3000
    elif command -v xdg-open &> /dev/null; then
        xdg-open http://localhost:3000
    else
        echo "Please open http://localhost:3000 in your browser"
    fi
fi

echo ""
echo -e "${GREEN}Demo complete! System is ready for use.${NC}"
echo ""
echo "To stop services: docker-compose down"
echo "To view logs: docker-compose logs -f"
echo ""

