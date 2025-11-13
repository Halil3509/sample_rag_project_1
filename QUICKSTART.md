# Quick Start Guide

Get up and running with the Agentic RAG System in under 10 minutes.

## Prerequisites

- Docker & Docker Compose installed
- 8GB RAM minimum
- ~10GB free disk space

## Step 1: Setup (2 minutes)

```bash
# Clone and navigate to project
cd sample_rag_project_1

# Run setup script
./scripts/setup.sh
```

This will:
- Create `.env` file with default configuration
- Create `sample_docs/` directory
- Start all Docker services

## Step 2: Pull LLM Model (3-5 minutes)

```bash
# Pull Gemma 2B model (~1.6GB download)
./scripts/pull_models.sh

# Verify model is available
docker exec -it rag_ollama ollama list
```

## Step 3: Add Sample Documents (1 minute)

```bash
# Add your documents to sample_docs/
cp /path/to/your/documents/* ./sample_docs/

# Supported formats: PDF, DOCX, TXT, HTML, MD
```

## Step 4: Index Documents (2-3 minutes)

```bash
# Create Python virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install indexer dependencies
cd indexer
pip install -r requirements.txt

# Index documents
python main.py ../sample_docs

# You should see progress and summary
cd ..
```

## Step 5: Start Chatting! (Immediate)

Open your browser:
- **OpenWebUI**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **Phoenix**: http://localhost:6006

In OpenWebUI:
1. Go to Settings (⚙️) → Connections
2. Add OpenAI Connection:
   - Base URL: `http://backend:8000/v1`
   - API Key: `sk-dummy` (any string works)
3. Select model: `gemma2-2b-rag`
4. Ask questions about your documents!

## Test the System

```bash
# Run automated tests
./scripts/test_system.sh
```

## Common Issues

### "Ollama container not found"
```bash
docker-compose up -d
```

### "Model not found"
```bash
docker exec -it rag_ollama ollama pull gemma2:2b
```

### "No documents indexed"
```bash
# Check if documents are in sample_docs/
ls sample_docs/

# Re-run indexer
cd indexer && python main.py ../sample_docs
```

### "Backend not responding"
```bash
# Check backend logs
docker-compose logs backend

# Restart backend
docker-compose restart backend
```

## Next Steps

- **Evaluate System**: Run `cd evaluator && python main.py`
- **View Traces**: Open http://localhost:6006 (Phoenix)
- **Customize**: Edit `.env` file and restart services
- **Production**: See README.md for production deployment

## Quick Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f backend

# Restart a service
docker-compose restart backend

# Check service status
docker-compose ps

# Pull latest images
docker-compose pull
```

## System URLs

| Service | URL | Purpose |
|---------|-----|---------|
| OpenWebUI | http://localhost:3000 | Chat interface |
| Backend API | http://localhost:8000 | REST API |
| API Docs | http://localhost:8000/docs | Swagger UI |
| Phoenix | http://localhost:6006 | Observability |
| PostgreSQL | localhost:5432 | Database |
| Ollama | http://localhost:11434 | LLM host |

## Getting Help

1. Check logs: `docker-compose logs [service]`
2. See README.md troubleshooting section
3. Review Phoenix traces at http://localhost:6006

---

**You're all set! Start asking questions to your documents! 🚀**

