# System Validation Checklist

Use this checklist to validate that all components are working correctly.

## Pre-Deployment Validation

### 1. Environment Setup
- [ ] `.env` file exists with all required variables
- [ ] Docker and Docker Compose are installed
- [ ] At least 8GB RAM available
- [ ] At least 10GB disk space available

### 2. Service Health

Start services:
```bash
docker-compose up -d
```

Check all services are running:
```bash
docker-compose ps
```

Expected output: All services should show "Up" status.

#### PostgreSQL
```bash
# Test connection
docker exec -it rag_postgres psql -U raguser -d ragdb -c "SELECT version();"

# Check pgvector extension
docker exec -it rag_postgres psql -U raguser -d ragdb -c "SELECT * FROM pg_extension WHERE extname='vector';"
```
- [ ] PostgreSQL is running
- [ ] Can connect to database
- [ ] pgvector extension installed

#### Ollama
```bash
# Check Ollama is running
curl http://localhost:11434/api/version

# List models
docker exec -it rag_ollama ollama list
```
- [ ] Ollama is responding
- [ ] Model is pulled (gemma2:2b or other)

#### Phoenix
```bash
# Check Phoenix is running
curl http://localhost:6006/healthz
```
- [ ] Phoenix is running
- [ ] Phoenix UI accessible at http://localhost:6006

#### Backend API
```bash
# Health check
curl http://localhost:8000/health

# List models
curl http://localhost:8000/v1/models

# Check metrics
curl http://localhost:8000/metrics
```
- [ ] Backend is healthy
- [ ] All dependencies connected
- [ ] API endpoints responding

#### OpenWebUI
```bash
# Check OpenWebUI is accessible
curl -I http://localhost:3000
```
- [ ] OpenWebUI is running
- [ ] UI accessible at http://localhost:3000

## Functional Testing

### 3. Document Indexing

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
cd indexer
pip install -r requirements.txt

# Index sample documents
python main.py ../sample_docs
```

Checks:
- [ ] Indexer runs without errors
- [ ] Progress bar shows during indexing
- [ ] Success summary is displayed
- [ ] Documents are in database

Verify indexing:
```bash
# Check document count
curl http://localhost:8000/metrics | python3 -m json.tool
```
- [ ] `total_documents` > 0
- [ ] `total_chunks` > 0

### 4. RAG Query Testing

Test via API:
```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "What is machine learning?"}
    ]
  }' | python3 -m json.tool
```

Checks:
- [ ] API returns 200 status
- [ ] Response contains answer
- [ ] Response contains citations
- [ ] Citations have source information

### 5. OpenWebUI Integration

1. Open http://localhost:3000
2. Go to Settings (⚙️) → Connections
3. Add OpenAI Connection:
   - Base URL: `http://backend:8000/v1`
   - API Key: `sk-test` (any string)
4. Select model: `gemma2-2b-rag`
5. Ask: "What is machine learning?"

Checks:
- [ ] OpenWebUI loads successfully
- [ ] Can add backend connection
- [ ] Model appears in dropdown
- [ ] Can send messages
- [ ] Receives responses with citations

### 6. Conversation Memory

In OpenWebUI:
1. Ask: "What is AI?"
2. Follow-up: "Can you explain more?"
3. Follow-up: "What did I ask about?"

Checks:
- [ ] System remembers previous messages
- [ ] Follow-up questions work
- [ ] Context is maintained across turns

### 7. Phoenix Observability

1. Open http://localhost:6006
2. Navigate to Traces section
3. Make a query via OpenWebUI
4. Check for new trace

Checks:
- [ ] Phoenix UI loads
- [ ] Traces appear after queries
- [ ] Can view trace details
- [ ] LLM calls are logged

### 8. RAGAs Evaluation

```bash
# Install evaluator dependencies
cd evaluator
pip install -r requirements.txt

# Run evaluation
python main.py --backend-url http://localhost:8000

# Check results
cat evaluation_report.txt
```

Checks:
- [ ] Evaluation runs successfully
- [ ] All 10 test queries complete
- [ ] Metrics are computed
- [ ] Report is generated
- [ ] Average score ≥ 0.60 (acceptable)

## Performance Testing

### 9. Load Testing (Optional)

```bash
# Install hey (HTTP load testing tool)
# macOS: brew install hey
# Linux: go install github.com/rakyll/hey@latest

# Test with 10 concurrent users, 100 requests
hey -n 100 -c 10 -m POST \
  -H "Content-Type: application/json" \
  -d '{"model":"gemma2-2b-rag","messages":[{"role":"user","content":"What is AI?"}]}' \
  http://localhost:8000/v1/chat/completions
```

Checks:
- [ ] No errors in responses
- [ ] Average latency < 5 seconds
- [ ] No memory leaks (check `docker stats`)

### 10. Resource Monitoring

```bash
# Monitor resource usage
docker stats --no-stream

# Check logs for errors
docker-compose logs --tail=100 backend
docker-compose logs --tail=100 postgres
```

Checks:
- [ ] Memory usage stable (not growing)
- [ ] CPU usage reasonable (< 80% average)
- [ ] No error messages in logs
- [ ] No connection timeouts

## Error Handling

### 11. Edge Cases

Test error handling:

1. **Empty query**:
```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"gemma2-2b-rag","messages":[{"role":"user","content":""}]}'
```
- [ ] Returns appropriate error message

2. **No documents indexed**:
   - Clear database
   - Query system
   - [ ] Returns "no relevant information" message

3. **Service restart**:
```bash
docker-compose restart backend
# Wait 30 seconds
curl http://localhost:8000/health
```
- [ ] Backend recovers gracefully
- [ ] No data loss

## Security Checks

### 12. Security Validation

- [ ] Database password is not default
- [ ] API doesn't expose internal errors
- [ ] No sensitive data in logs
- [ ] CORS is properly configured
- [ ] Environment variables are used (not hardcoded)

## Documentation

### 13. Documentation Completeness

- [ ] README.md exists and is comprehensive
- [ ] QUICKSTART.md provides quick setup guide
- [ ] Architecture documentation (docs/architecture.md) is complete
- [ ] API endpoints are documented
- [ ] Troubleshooting section is available
- [ ] All scripts have usage instructions

## Final Validation

### 14. End-to-End Workflow

Complete workflow:
1. Start all services
2. Pull LLM model
3. Index 5-10 sample documents
4. Query via OpenWebUI
5. Check citations are correct
6. Verify conversation memory works
7. View traces in Phoenix
8. Run RAGAs evaluation

- [ ] Complete workflow works without manual intervention
- [ ] All components integrate correctly
- [ ] System is ready for use

## Success Criteria

**System is considered validated if**:
- ✓ All services start successfully
- ✓ Document indexing completes
- ✓ RAG queries return accurate answers with citations
- ✓ Conversation memory persists
- ✓ Phoenix captures traces
- ✓ RAGAs evaluation score ≥ 0.60
- ✓ No critical errors in logs

## Troubleshooting

If any check fails, refer to:
1. README.md troubleshooting section
2. Service logs: `docker-compose logs [service]`
3. Phoenix traces for query issues
4. Database connection with `docker-compose logs postgres`

---

**Validation Date**: ___________________

**Validated By**: ___________________

**Notes**: ___________________

