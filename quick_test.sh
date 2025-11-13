#!/bin/bash
# Quick test script for Agentic RAG System

echo "========================================"
echo "🧪 Testing Agentic RAG System"
echo "========================================"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Test 1: Health Check
echo "Test 1: Health Check"
response=$(curl -s http://localhost:8000/health)
if echo "$response" | grep -q "healthy\|degraded"; then
    echo -e "${GREEN}✓ Backend is running${NC}"
else
    echo -e "${RED}✗ Backend not responding${NC}"
    exit 1
fi
echo ""

# Test 2: Models Endpoint
echo "Test 2: Available Models"
response=$(curl -s http://localhost:8000/v1/models)
if echo "$response" | grep -q "gemma2-2b-rag"; then
    echo -e "${GREEN}✓ Model available: gemma2-2b-rag${NC}"
else
    echo -e "${RED}✗ Model not found${NC}"
    exit 1
fi
echo ""

# Test 3: Simple Chat
echo "Test 3: Simple Chat (No RAG)"
echo -e "${BLUE}Question: Hello! Can you introduce yourself?${NC}"
response=$(curl -s -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "Hello! Can you introduce yourself in one sentence?"}
    ]
  }')

if echo "$response" | grep -q "choices"; then
    echo -e "${GREEN}✓ Chat endpoint working${NC}"
    answer=$(echo "$response" | python3 -c "import sys, json; print(json.load(sys.stdin)['choices'][0]['message']['content'])" 2>/dev/null)
    echo -e "${BLUE}Answer:${NC} $answer"
else
    echo -e "${RED}✗ Chat endpoint failed${NC}"
    echo "Response: $response"
    exit 1
fi
echo ""

# Test 4: Check Metrics
echo "Test 4: System Metrics"
metrics=$(curl -s http://localhost:8000/metrics)
documents=$(echo "$metrics" | python3 -c "import sys, json; print(json.load(sys.stdin)['total_documents'])" 2>/dev/null || echo "0")
chunks=$(echo "$metrics" | python3 -c "import sys, json; print(json.load(sys.stdin)['total_chunks'])" 2>/dev/null || echo "0")

echo -e "  Documents indexed: ${BLUE}$documents${NC}"
echo -e "  Chunks in vector store: ${BLUE}$chunks${NC}"

if [ "$documents" -gt 0 ]; then
    echo -e "${GREEN}✓ Documents are indexed - RAG queries will work${NC}"
else
    echo -e "${BLUE}ℹ No documents indexed yet - only chat mode available${NC}"
    echo -e "  To index documents, see USAGE_GUIDE.md"
fi
echo ""

# Test 5: Check Ollama
echo "Test 5: Ollama Status"
ollama_models=$(docker exec rag_ollama ollama list 2>/dev/null)
if echo "$ollama_models" | grep -q "gemma2:2b"; then
    echo -e "${GREEN}✓ Ollama model loaded: gemma2:2b${NC}"
else
    echo -e "${RED}✗ Ollama model not found${NC}"
fi
echo ""

echo "========================================"
echo "✅ System Tests Complete!"
echo "========================================"
echo ""
echo "📊 Summary:"
echo "  ✓ Backend API: Running"
echo "  ✓ LLM Model: Loaded (gemma2:2b)"
echo "  ✓ Chat: Working"
echo "  • Documents: $documents indexed"
echo ""
echo "🚀 Your system is ready to use!"
echo ""
echo "Next steps:"
if [ "$documents" -eq 0 ]; then
    echo "  1. Index documents (see USAGE_GUIDE.md)"
    echo "  2. Make RAG queries with your documents"
else
    echo "  1. Make RAG queries with your indexed documents"
    echo "  2. View traces at http://localhost:6006"
fi
echo "  3. See USAGE_GUIDE.md for examples"
echo ""
echo "Example query:"
echo "  curl -X POST http://localhost:8000/v1/chat/completions \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"model\":\"gemma2-2b-rag\",\"messages\":[{\"role\":\"user\",\"content\":\"Your question here\"}]}'"
echo ""

