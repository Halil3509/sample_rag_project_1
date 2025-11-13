#!/bin/bash
# Test script for Agentic RAG System

set -e

echo "========================================"
echo "Testing Agentic RAG System"
echo "========================================"
echo ""

BASE_URL="http://localhost:8000"

# Test 1: Health Check
echo "Test 1: Health Check"
response=$(curl -s "${BASE_URL}/health")
if echo "$response" | grep -q "healthy"; then
    echo "✓ Health check passed"
else
    echo "✗ Health check failed"
    echo "Response: $response"
    exit 1
fi
echo ""

# Test 2: List Models
echo "Test 2: List Models"
response=$(curl -s "${BASE_URL}/v1/models")
if echo "$response" | grep -q "gemma2-2b-rag"; then
    echo "✓ Models endpoint working"
else
    echo "✗ Models endpoint failed"
    echo "Response: $response"
    exit 1
fi
echo ""

# Test 3: Metrics
echo "Test 3: System Metrics"
response=$(curl -s "${BASE_URL}/metrics")
echo "$response" | python3 -m json.tool
echo ""

# Test 4: Chat Completion
echo "Test 4: Chat Completion"
response=$(curl -s -X POST "${BASE_URL}/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "Hello, how are you?"}
    ]
  }')

if echo "$response" | grep -q "choices"; then
    echo "✓ Chat completion working"
    echo ""
    echo "Response excerpt:"
    echo "$response" | python3 -c "import sys, json; print(json.load(sys.stdin)['choices'][0]['message']['content'][:200])"
else
    echo "✗ Chat completion failed"
    echo "Response: $response"
    exit 1
fi
echo ""

echo "========================================"
echo "All Tests Passed!"
echo "========================================"
echo ""
echo "System is ready to use!"
echo "Open http://localhost:3000 to start chatting"
echo ""

