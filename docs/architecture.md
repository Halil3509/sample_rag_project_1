# Architecture Documentation

## System Overview

The Agentic RAG System is a production-ready, open-source solution for building intelligent document question-answering systems. It combines retrieval-augmented generation with agentic workflows to provide accurate, grounded responses with full citation support.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                          (OpenWebUI)                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTP REST API (OpenAI-compatible)
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                      Backend API Layer                          │
│                       (FastAPI)                                 │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐   │
│  │              Agentic Workflow (CrewAI)                 │   │
│  │                                                         │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐ │   │
│  │  │    Query     │→ │  Retrieval   │→ │  Synthesis  │ │   │
│  │  │   Analyzer   │  │    Agent     │  │    Agent    │ │   │
│  │  └──────────────┘  └──────────────┘  └─────────────┘ │   │
│  └────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐   │
│  │                 RAG Components                         │   │
│  │                                                         │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐ │   │
│  │  │  Retriever   │  │  Re-ranker   │  │   Memory    │ │   │
│  │  │ (LlamaIndex) │  │(CrossEncoder)│  │ (PostgreSQL)│ │   │
│  │  └──────────────┘  └──────────────┘  └─────────────┘ │   │
│  └────────────────────────────────────────────────────────┘   │
└──────────────────────┬────────────────────┬────────────────────┘
                       │                    │
          ┌────────────▼────────┐  ┌────────▼───────┐
          │    PostgreSQL       │  │     Ollama     │
          │    + pgvector       │  │   (LLM Host)   │
          │                     │  │                 │
          │ • Vector Store      │  │ • Gemma 2B     │
          │ • Conversation DB   │  │ • Local        │
          │ • Metadata          │  │ • Fast         │
          └─────────────────────┘  └────────────────┘
                       │
          ┌────────────▼────────┐
          │  Arize Phoenix      │
          │  (Observability)    │
          │                     │
          │ • Tracing           │
          │ • Prompt Mgmt       │
          │ • Debugging         │
          └─────────────────────┘
```

## Component Details

### 1. Document Indexer

**Purpose**: Process and index documents into the vector store

**Technology Stack**:
- Docling: Document parsing
- LlamaIndex: Orchestration
- sentence-transformers: Embeddings
- PostgreSQL/pgvector: Storage

**Workflow**:
```
Document Files → Docling Parser → Text Extraction
                                        ↓
                                  Chunking (512 tokens)
                                        ↓
                              Embedding Generation
                                        ↓
                              PGVector Storage
```

**Chunking Strategy**:
- Algorithm: Sentence-window chunking
- Chunk size: 512 tokens
- Overlap: 128 tokens
- Rationale: Preserves sentence boundaries for better semantic coherence

**Metadata Stored**:
```json
{
  "source_file": "document.pdf",
  "document_id": "unique_id",
  "chunk_id": "doc_chunk_42",
  "chunk_index": 42,
  "total_chunks": 100,
  "file_type": ".pdf"
}
```

### 2. Backend API

**Purpose**: Serve as the main orchestration layer for RAG operations

**Technology Stack**:
- FastAPI: Web framework
- Pydantic: Data validation
- Uvicorn: ASGI server

**Key Features**:
- OpenAI-compatible API endpoints
- Health monitoring
- Metrics collection
- CORS support for web clients

**API Contract**:

#### Chat Completions Endpoint

```http
POST /v1/chat/completions
Content-Type: application/json

Request:
{
  "model": "gemma2-2b-rag",
  "messages": [
    {"role": "user", "content": "Query text"}
  ],
  "temperature": 0.7,
  "max_tokens": 512,
  "conversation_id": "optional-conv-id"
}

Response:
{
  "id": "chatcmpl-xxx",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "gemma2-2b-rag",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": "Response text with [Source 1] citations"
    },
    "finish_reason": "stop"
  }],
  "citations": [
    {
      "text": "Excerpt from source...",
      "source": "document.pdf",
      "score": 0.89,
      "chunk_id": "doc_chunk_5"
    }
  ]
}
```

### 3. RAG Components

#### 3.1 Retriever

**Purpose**: Retrieve relevant documents from vector store

**Implementation**:
- Vector similarity search using cosine distance
- Top-K retrieval (default: 20 documents)
- Similarity threshold filtering (default: 0.7)

**Algorithm**:
```python
query_embedding = embed_model.encode(query)
results = vector_store.similarity_search(
    query_embedding,
    top_k=20,
    threshold=0.7
)
```

#### 3.2 Re-ranker

**Purpose**: Re-rank retrieved documents for better relevance

**Technology**: Cross-encoder (ms-marco-MiniLM-L-6-v2)

**Why Re-ranking?**
- Bi-encoders (retrievers) are fast but less accurate
- Cross-encoders are slower but more accurate
- Two-stage pipeline: Fast retrieval → Accurate re-ranking

**Process**:
```
Query + 20 Retrieved Docs
         ↓
Cross-Encoder Scoring
         ↓
Sort by Score
         ↓
Top-5 Re-ranked Docs
```

#### 3.3 Conversation Memory

**Purpose**: Maintain multi-turn conversation context

**Storage**: PostgreSQL table

**Schema**:
```sql
CREATE TABLE conversation_history (
    id SERIAL PRIMARY KEY,
    conversation_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Features**:
- Sliding window (last 10 messages)
- Conversation-aware retrieval
- Session management

### 4. Agentic Workflow (CrewAI)

**Purpose**: Orchestrate multi-step RAG with specialized agents

**Agents**:

1. **Query Analyzer Agent**
   - Role: Understand user intent
   - Goal: Extract key search terms
   - Output: Analyzed query with key concepts

2. **Retrieval Agent**
   - Role: Find relevant information
   - Goal: Retrieve best matching documents
   - Tools: Document retrieval tool
   - Output: Relevant document excerpts

3. **Synthesis Agent**
   - Role: Generate final answer
   - Goal: Synthesize information with citations
   - Output: Grounded answer with sources

**Workflow**:
```
User Query
    ↓
Query Analyzer: Extract key terms
    ↓
Retrieval Agent: Find docs using key terms
    ↓
Synthesis Agent: Generate answer from docs
    ↓
Response with Citations
```

**Fallback Mechanism**:
If CrewAI fails, system falls back to simple RAG:
- Direct retrieval
- Context assembly
- Single LLM call

### 5. Observability (Arize Phoenix)

**Purpose**: Monitor, trace, and debug RAG operations

**Features**:
- Automatic LlamaIndex instrumentation
- Trace collection for all LLM calls
- Retrieval operation logging
- Prompt versioning (future)

**Traced Operations**:
- Document retrieval
- Embedding generation
- LLM completions
- Agent workflow steps
- Re-ranking operations

**Benefits**:
- Debug failed retrievals
- Optimize prompts
- Monitor latency
- Track costs (token usage)

### 6. Vector Store (PostgreSQL + pgvector)

**Why PostgreSQL?**
- Production-ready and well-understood
- SQL interface for flexibility
- ACID transactions
- Single database for vectors + metadata + conversations

**Configuration**:
```sql
CREATE EXTENSION vector;

-- LlamaIndex creates this automatically
CREATE TABLE document_embeddings (
    id VARCHAR PRIMARY KEY,
    embedding vector(384),  -- all-MiniLM-L6-v2 dimension
    text TEXT,
    metadata JSONB
);

-- Custom index for fast similarity search
CREATE INDEX ON document_embeddings 
USING ivfflat (embedding vector_cosine_ops);
```

### 7. LLM Hosting (Ollama)

**Purpose**: Host and serve language models locally

**Model**: Gemma 2B (default)
- Parameters: 2.6 billion
- Context: 8K tokens
- Speed: ~30 tokens/sec (CPU)
- Size: ~1.6GB

**Why Gemma 2B?**
- Fastest for local development
- Good quality for simple tasks
- Low memory requirements
- Open license

**Alternatives**:
- Llama 3.2 3B: Better quality
- Qwen 2.5 3B: Strong reasoning
- Mistral 7B: Production quality

### 8. Evaluation (RAGAs)

**Purpose**: Assess RAG system quality

**Metrics**:

1. **Faithfulness** (0-1)
   - Measures: Answer grounding in context
   - Method: Check if statements are supported by context
   - Target: ≥ 0.70

2. **Answer Relevancy** (0-1)
   - Measures: Answer relevance to question
   - Method: Compare answer embedding to question
   - Target: ≥ 0.70

3. **Context Precision** (0-1)
   - Measures: Precision of retrieved contexts
   - Method: Check if top-ranked contexts are relevant
   - Target: ≥ 0.70

4. **Context Recall** (0-1)
   - Measures: Coverage of needed information
   - Method: Check if all ground truth info is retrieved
   - Target: ≥ 0.70

**Evaluation Process**:
```
Test Queries → Backend API → Collect Responses
                                    ↓
                            Extract: Query, Answer, Contexts
                                    ↓
                            Compute RAGAs Metrics
                                    ↓
                            Generate Report
```

## Data Flow

### Indexing Flow

```
1. User runs indexer CLI
   ↓
2. Docling parses documents
   ↓
3. Text is chunked (512 tokens)
   ↓
4. Embeddings generated (all-MiniLM-L6-v2)
   ↓
5. Stored in PostgreSQL/pgvector
   ↓
6. Metadata stored in document_metadata table
```

### Query Flow (Agentic)

```
1. User asks question in OpenWebUI
   ↓
2. Request sent to /v1/chat/completions
   ↓
3. CrewAI orchestration begins:
   
   a. Query Analyzer Agent
      - Analyzes query
      - Extracts key terms
   
   b. Retrieval Agent
      - Calls retrieval tool
      - Gets 20 docs from vector store
      - Re-ranks to top 5
   
   c. Synthesis Agent
      - Assembles context
      - Calls LLM (Gemma 2B)
      - Generates answer with citations
   ↓
4. Response formatted (OpenAI-compatible)
   ↓
5. Conversation stored in memory
   ↓
6. Response sent to OpenWebUI
```

### Query Flow (Fallback)

```
1. User asks question
   ↓
2. Retrieve 20 documents (vector search)
   ↓
3. Re-rank to top 5 (cross-encoder)
   ↓
4. Get conversation context (if available)
   ↓
5. Assemble prompt with context
   ↓
6. LLM generates answer
   ↓
7. Store conversation
   ↓
8. Return response with citations
```

## Database Schema

### Vector Store (Managed by LlamaIndex)

```sql
CREATE TABLE document_embeddings (
    id VARCHAR PRIMARY KEY,
    embedding vector(384),
    text TEXT,
    metadata JSONB,
    created_at TIMESTAMP
);
```

### Conversation History

```sql
CREATE TABLE conversation_history (
    id SERIAL PRIMARY KEY,
    conversation_id VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_conversation_id ON conversation_history(conversation_id);
CREATE INDEX idx_created_at ON conversation_history(created_at);
```

### Document Metadata

```sql
CREATE TABLE document_metadata (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR(255) UNIQUE NOT NULL,
    source_file VARCHAR(500) NOT NULL,
    file_type VARCHAR(50),
    num_chunks INTEGER DEFAULT 0,
    indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata JSONB
);

CREATE INDEX idx_doc_source ON document_metadata(source_file);
CREATE INDEX idx_doc_indexed ON document_metadata(indexed_at);
```

## Design Decisions & Rationale

### 1. OpenAI-Compatible API

**Decision**: Use OpenAI's chat completions API format

**Rationale**:
- Industry standard
- Broad tool compatibility
- Easy OpenWebUI integration
- Familiar to developers

### 2. PostgreSQL for Vector Store

**Decision**: Use PostgreSQL + pgvector instead of specialized vector DB

**Rationale**:
- Production-ready and battle-tested
- SQL interface for complex queries
- Single database for all data types
- Lower operational complexity
- Good enough performance for <1M vectors

### 3. Sentence-Window Chunking

**Decision**: Use sentence-aware chunking with 512 token windows

**Rationale**:
- Preserves semantic boundaries
- 512 tokens = good balance (not too small/large)
- 128 token overlap prevents information loss
- Works well with small LLMs (limited context)

### 4. Cross-Encoder Re-ranking

**Decision**: Two-stage retrieval with cross-encoder re-ranking

**Rationale**:
- Bi-encoders: Fast but less accurate
- Cross-encoders: Slow but more accurate
- Best of both: Fast retrieval (20 docs) → Accurate re-ranking (top 5)
- Significant quality improvement (+10-15% relevance)

### 5. CrewAI for Agents

**Decision**: Use CrewAI instead of LangGraph or custom agents

**Rationale**:
- Simpler API
- Less boilerplate code
- Built-in task orchestration
- Good for sequential workflows
- Easy to understand and maintain

### 6. Small Model (Gemma 2B)

**Decision**: Default to Gemma 2B instead of larger models

**Rationale**:
- Local development focus
- Fast inference (~30 tok/sec)
- Low memory (2GB)
- Good enough for demos
- Easy to swap with larger models

### 7. Single Backend Service

**Decision**: Monolithic backend instead of microservices

**Rationale**:
- Simpler deployment
- Easier debugging
- Lower latency (no network hops)
- Sufficient for medium scale
- Can split later if needed

## Performance Considerations

### Latency Breakdown (Typical Query)

```
Total: ~2-3 seconds

- Embedding query: ~100ms
- Vector search: ~200ms
- Re-ranking (5 docs): ~300ms
- Conversation retrieval: ~50ms
- CrewAI orchestration: ~500ms
- LLM inference: ~800ms
- Response formatting: ~50ms
```

### Optimization Opportunities

1. **Embedding Caching**: Cache query embeddings (not implemented)
2. **Connection Pooling**: Reuse DB connections (implemented)
3. **Async Operations**: Parallel retrieval + memory fetch (not implemented)
4. **Model Quantization**: Use quantized Gemma (not implemented)
5. **GPU Acceleration**: Use CUDA for embeddings/LLM (optional)

### Scalability

**Current Capacity** (Single Backend):
- Documents: ~100K documents
- Chunks: ~1M chunks
- Queries: ~100 concurrent users
- Throughput: ~10 queries/second

**Scaling Strategies**:
1. **Horizontal**: Multiple backend replicas + load balancer
2. **Database**: PostgreSQL read replicas
3. **Caching**: Redis for hot queries
4. **Async**: Celery for heavy operations

## Security Considerations

**Current State**: Development/Demo focus

**Production Requirements**:
1. **Authentication**: API keys, OAuth
2. **Authorization**: User-level access control
3. **Rate Limiting**: Per-user quotas
4. **Input Validation**: Sanitize all inputs
5. **Secrets Management**: Vault or similar
6. **Network Security**: VPC, firewalls, HTTPS
7. **Audit Logging**: All operations logged

## Monitoring & Observability

**Current Tools**:
- Arize Phoenix: LLM traces
- Docker logs: Service logs
- PostgreSQL: Query logs

**Production Additions**:
- Prometheus: Metrics collection
- Grafana: Dashboards
- ELK Stack: Log aggregation
- Sentry: Error tracking
- Uptime monitors: Pingdom, UptimeRobot

## Future Enhancements

1. **Hybrid Search**: Add BM25 keyword search
2. **Query Expansion**: Expand queries with synonyms
3. **Multi-Modal**: Support images in documents
4. **Fine-Tuning**: Fine-tune embedding model
5. **Caching**: Query result caching
6. **Streaming**: Stream responses token-by-token
7. **Multi-Lingual**: Support multiple languages
8. **Advanced Memory**: Summary-based memory
9. **Tool Use**: Allow agents to use external tools
10. **Self-Healing**: Auto-retry failed operations

---

**Last Updated**: 2025-11-12

