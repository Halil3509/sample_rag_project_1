# 📖 Complete Usage Guide - Agentic RAG System

## ✅ System Status

Your Agentic RAG System is **RUNNING** and ready to use!

- ✅ Backend API: http://localhost:8000
- ✅ Ollama (LLM): gemma2:2b installed
- ✅ PostgreSQL + pgvector: Ready
- ✅ Phoenix Observability: http://localhost:6006

---

## 🚀 How to Use Your System

### Option 1: Use the API Directly (Recommended for Testing)

#### Test the System

```bash
# 1. Check if everything is running
curl http://localhost:8000/health | python3 -m json.tool

# 2. List available models
curl http://localhost:8000/v1/models | python3 -m json.tool

# 3. Test a simple query (works even without indexed documents)
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "Hello! How are you?"}
    ]
  }' | python3 -m json.tool
```

#### Make RAG Queries (After Indexing Documents)

```bash
# Query your documents
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "What is machine learning?"}
    ]
  }' | python3 -m json.tool
```

The response will include:
- **answer**: AI-generated response
- **citations**: Source documents with relevance scores
- **conversation_id**: For multi-turn conversations

---

### Option 2: Index Documents (Inside Docker)

Since the indexer needs PostgreSQL libraries, run it inside Docker:

#### Create a Simple Indexer Script

```bash
cat > /tmp/test_indexer.py << 'EOF'
from llama_index.core import Document, VectorStoreIndex, StorageContext
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.postgres import PGVectorStore
import os

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://raguser:ragpassword@localhost:5432/ragdb")

# Initialize embedding model
embed_model = HuggingFaceEmbedding(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Sample documents
documents = [
    Document(
        text="Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed.",
        metadata={"source_file": "ml_basics.txt", "doc_id": "doc1"}
    ),
    Document(
        text="Neural networks are computing systems inspired by biological neural networks. They consist of interconnected nodes organized in layers that process information.",
        metadata={"source_file": "neural_nets.txt", "doc_id": "doc2"}
    ),
    Document(
        text="Natural Language Processing (NLP) is a branch of AI that helps computers understand, interpret, and manipulate human language using computational techniques.",
        metadata={"source_file": "nlp_intro.txt", "doc_id": "doc3"}
    )
]

# Create vector store
vector_store = PGVectorStore.from_params(
    database="ragdb",
    host="postgres",
    password="ragpassword",
    port=5432,
    user="raguser",
    table_name="document_embeddings",
    embed_dim=384,
)

# Create index
storage_context = StorageContext.from_defaults(vector_store=vector_store)
index = VectorStoreIndex.from_documents(
    documents,
    storage_context=storage_context,
    embed_model=embed_model,
    show_progress=True
)

print("✓ Successfully indexed 3 test documents!")
EOF

# Run indexer inside backend container
docker cp /tmp/test_indexer.py rag_backend:/tmp/
docker exec rag_backend python /tmp/test_indexer.py
```

---

### Option 3: Use Python Client

Create a simple Python client:

```python
# save as test_client.py
import requests
import json

def chat(question, conversation_id=None):
    """Send a question to the RAG system"""
    
    response = requests.post(
        "http://localhost:8000/v1/chat/completions",
        json={
            "model": "gemma2-2b-rag",
            "messages": [
                {"role": "user", "content": question}
            ],
            "conversation_id": conversation_id
        }
    )
    
    result = response.json()
    answer = result["choices"][0]["message"]["content"]
    citations = result.get("citations", [])
    
    print(f"\n🤖 Answer: {answer}\n")
    
    if citations:
        print("📚 Citations:")
        for i, cite in enumerate(citations, 1):
            print(f"  [{i}] {cite['source']} (score: {cite['score']:.2f})")
            print(f"      {cite['text'][:100]}...")
    
    return result

# Example usage
if __name__ == "__main__":
    # Simple query
    chat("What is machine learning?")
    
    # Multi-turn conversation
    conv_id = None
    result1 = chat("What is AI?")
    conv_id = result1.get("conversation_id")
    
    chat("Can you explain more?", conversation_id=conv_id)
```

Run it:
```bash
python test_client.py
```

---

## 🎯 Common Use Cases

### 1. Simple Q&A

```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "Explain neural networks"}
    ]
  }'
```

### 2. Multi-Turn Conversation

```bash
# First message - save the conversation_id from response
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "What is NLP?"}
    ]
  }'

# Follow-up using the same conversation_id
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "conversation_id": "your-conversation-id-here",
    "messages": [
      {"role": "user", "content": "Can you give me examples?"}
    ]
  }'
```

### 3. With Temperature Control

```bash
# More creative (higher temperature)
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "Explain AI creatively"}
    ],
    "temperature": 0.9
  }'

# More focused (lower temperature)
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "What is AI?"}
    ],
    "temperature": 0.1
  }'
```

---

## 🔍 Monitor Your System

### View API Logs

```bash
docker-compose logs -f backend
```

### Check Phoenix Traces

Open http://localhost:6006 in your browser to see:
- All LLM calls
- Retrieval operations
- Performance metrics
- Token usage

### Check Metrics

```bash
curl http://localhost:8000/metrics | python3 -m json.tool
```

This shows:
- Total documents indexed
- Total chunks in vector store
- Total conversations

---

## 📊 Evaluate Your RAG System

Once you have documents indexed:

```bash
cd evaluator
pip install -r requirements.txt
python main.py --backend-url http://localhost:8000
```

This will:
- Run 10 test queries
- Calculate RAGAs metrics (faithfulness, relevancy, precision, recall)
- Generate a detailed report

---

## 🐛 Troubleshooting

### Backend not responding
```bash
docker-compose restart backend
docker-compose logs backend
```

### Model not loaded
```bash
docker exec rag_ollama ollama list
docker exec rag_ollama ollama pull gemma2:2b
```

### Database issues
```bash
docker-compose restart postgres
docker exec rag_postgres psql -U raguser -d ragdb -c "SELECT COUNT(*) FROM document_embeddings;"
```

### Clear all data and restart
```bash
docker-compose down -v
docker-compose up -d
```

---

## 🎓 Understanding the Response

When you query the system, you get:

```json
{
  "id": "chatcmpl-xxx",
  "choices": [{
    "message": {
      "role": "assistant",
      "content": "Machine learning is..."  // AI-generated answer
    }
  }],
  "citations": [  // Source documents used
    {
      "text": "Relevant excerpt...",
      "source": "ml_basics.txt",
      "score": 0.89,  // Relevance score (0-1)
      "chunk_id": "doc1_chunk_0"
    }
  ]
}
```

- **content**: The AI's answer
- **citations**: Source documents with relevance scores
- **score**: Higher = more relevant (0.7+ is good)

---

## 🔄 Workflow

```
┌─────────────────────────────────────────────┐
│ 1. Your Question                             │
└──────────────┬──────────────────────────────┘
               │
┌──────────────▼──────────────────────────────┐
│ 2. Agentic RAG (CrewAI)                     │
│    • Query Analyzer extracts key terms      │
│    • Retrieval Agent finds relevant docs    │
│    • Synthesis Agent generates answer       │
└──────────────┬──────────────────────────────┘
               │
┌──────────────▼──────────────────────────────┐
│ 3. Response + Citations                      │
│    • Grounded answer from your documents    │
│    • Source references with scores          │
│    • Conversation memory maintained         │
└─────────────────────────────────────────────┘
```

---

## 📚 Next Steps

1. **Index Your Documents**: Use the Docker indexer method above
2. **Test Queries**: Start with simple questions
3. **Monitor**: Check Phoenix for traces and performance
4. **Evaluate**: Run RAGAs to measure quality
5. **Optimize**: Adjust temperature, retrieval settings, etc.

---

## 🎉 You're All Set!

Your system is ready for:
- ✅ Document question answering
- ✅ Multi-turn conversations
- ✅ Citation-backed responses
- ✅ Full observability with Phoenix
- ✅ Quality evaluation with RAGAs

**Start by running the simple test commands above!**

---

## 📞 Quick Reference

| Task | Command |
|------|---------|
| Check health | `curl http://localhost:8000/health` |
| Ask question | See examples above |
| View logs | `docker-compose logs backend` |
| View traces | Open http://localhost:6006 |
| Restart | `docker-compose restart backend` |
| Stop all | `docker-compose down` |
| Start all | `docker-compose up -d` |

---

**Need help?** Check the logs with `docker-compose logs backend` or view traces at http://localhost:6006

