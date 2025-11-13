# Performance Guide

This document describes the performance characteristics and optimization strategies for the Agentic RAG System.

## Performance Benchmarks

### Hardware Requirements

#### Minimum Requirements
- **CPU**: 4 cores
- **RAM**: 8GB
- **Storage**: 10GB
- **Network**: 10 Mbps

#### Recommended Requirements
- **CPU**: 8 cores
- **RAM**: 16GB
- **Storage**: 50GB SSD
- **Network**: 100 Mbps

### Response Times

Typical response times with Gemma 2B on CPU:

| Operation | Average | P95 | P99 |
|-----------|---------|-----|-----|
| Health check | 50ms | 100ms | 150ms |
| Model list | 30ms | 50ms | 100ms |
| Document retrieval | 200ms | 400ms | 600ms |
| LLM generation | 2-3s | 5s | 8s |
| **Full RAG query** | **2.5-3.5s** | **6s** | **10s** |

### Throughput

With default configuration:

- **Concurrent queries**: 5-10 (CPU-bound)
- **Queries per second**: 0.3-0.5 (limited by LLM)
- **Documents indexed**: ~1,000/hour

## Performance Factors

### 1. LLM Model Size

The LLM model is the primary performance bottleneck:

| Model | Size | Speed (tok/s) | Quality | Memory |
|-------|------|---------------|---------|--------|
| Gemma 2B | 1.6GB | 25-30 | Good | 2GB |
| Llama 3.2 3B | 2.0GB | 15-20 | Better | 3GB |
| Qwen 2.5 3B | 2.2GB | 20-25 | Better | 3GB |
| Llama 3.1 8B | 4.7GB | 8-12 | Best | 8GB |

**Recommendation**: Use Gemma 2B for development, Llama 3.1 8B for production.

### 2. Retrieval Configuration

Retrieval parameters affect both speed and quality:

```python
# Fast (lower quality)
TOP_K_RETRIEVAL = 10
TOP_K_RERANK = 3

# Balanced (default)
TOP_K_RETRIEVAL = 20
TOP_K_RERANK = 5

# Slow (higher quality)
TOP_K_RETRIEVAL = 50
TOP_K_RERANK = 10
```

**Performance impact:**
- Doubling `TOP_K_RETRIEVAL`: +50ms
- Doubling `TOP_K_RERANK`: +100ms

### 3. Database Performance

PostgreSQL + pgvector performance:

- **Index type**: IVFFlat (default) or HNSW
- **Index build time**: ~1 second per 1,000 vectors
- **Query time**: 50-200ms for 100K vectors

**Optimization:**

```sql
-- Create HNSW index for faster queries (more memory)
CREATE INDEX ON llamaindex_vector_store 
USING hnsw (embedding vector_cosine_ops);

-- Or IVFFlat for less memory (slower queries)
CREATE INDEX ON llamaindex_vector_store 
USING ivfflat (embedding vector_cosine_ops) 
WITH (lists = 100);
```

### 4. Chunking Strategy

Chunk size affects retrieval and generation:

| Chunk Size | Retrieval Speed | Context Quality | Memory |
|------------|----------------|-----------------|--------|
| 256 | Fast | Lower | Low |
| 512 (default) | Medium | Good | Medium |
| 1024 | Slow | Higher | High |

## Optimization Strategies

### 1. Hardware Acceleration

#### GPU Acceleration

Enable GPU for faster inference:

```yaml
# docker-compose.yml
ollama:
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
```

**Performance improvement**: 3-10x faster generation

#### CPU Optimization

For CPU-only deployments:

```bash
# Use more CPU cores
docker-compose up -d --scale backend=2

# Increase Ollama threads
OLLAMA_NUM_THREADS=8
```

### 2. Caching

Implement response caching for common queries:

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def cached_retrieve(query: str, top_k: int):
    return retriever.retrieve(query, top_k)
```

**Performance improvement**: 100x faster for cached queries

### 3. Batch Processing

Process multiple queries in batches:

```python
# Batch embeddings
embeddings = model.encode(queries, batch_size=32)

# Batch retrieval
results = [retriever.retrieve(q) for q in queries]
```

**Performance improvement**: 2-3x throughput

### 4. Database Tuning

Optimize PostgreSQL configuration:

```sql
-- Increase shared buffers
ALTER SYSTEM SET shared_buffers = '2GB';

-- Increase work memory
ALTER SYSTEM SET work_mem = '50MB';

-- Optimize for read-heavy workload
ALTER SYSTEM SET random_page_cost = 1.1;
```

### 5. Horizontal Scaling

Scale out with multiple backend instances:

```bash
# Run 3 backend instances
docker-compose up -d --scale backend=3

# Add load balancer (nginx)
nginx:
  image: nginx:latest
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf
  ports:
    - "80:80"
  depends_on:
    - backend
```

### 6. Asynchronous Processing

Use async/await for concurrent operations:

```python
import asyncio

async def process_query(query):
    # Parallel retrieval and re-ranking
    nodes = await retriever.aretrieve(query)
    reranked = await reranker.arerank(query, nodes)
    return reranked
```

## Monitoring & Profiling

### 1. Application Metrics

Monitor key metrics:

```python
# Response time
histogram = prometheus_client.Histogram(
    'rag_query_duration_seconds',
    'Time spent processing RAG queries'
)

# Throughput
counter = prometheus_client.Counter(
    'rag_queries_total',
    'Total RAG queries processed'
)
```

### 2. Resource Monitoring

Monitor system resources:

```bash
# Docker stats
docker stats

# Detailed metrics
docker-compose exec backend pip install py-spy
docker-compose exec backend py-spy top --pid 1
```

### 3. Query Profiling

Profile slow queries:

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# Run query
result = agentic_rag.process_query(query)

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)
```

### 4. Arize Phoenix Tracing

Use Phoenix for distributed tracing:

```python
from openinference.instrumentation import using_span

with using_span("query_processing") as span:
    span.set_attribute("query", query)
    result = process_query(query)
    span.set_attribute("response_time", elapsed)
```

## Performance Checklist

### Development
- [ ] Use Gemma 2B for fast iteration
- [ ] Enable hot reload for code changes
- [ ] Use small document sets for testing
- [ ] Disable unnecessary logging

### Staging
- [ ] Test with production-sized data
- [ ] Profile with realistic workloads
- [ ] Measure baseline performance
- [ ] Identify bottlenecks

### Production
- [ ] Use larger LLM model (8B+)
- [ ] Enable GPU acceleration
- [ ] Implement caching layer
- [ ] Set up monitoring and alerts
- [ ] Configure autoscaling
- [ ] Optimize database indexes
- [ ] Enable connection pooling
- [ ] Use CDN for static assets

## Load Testing

### Tools

```bash
# Install hey
go install github.com/rakyll/hey@latest

# Or use Apache Bench
sudo apt-get install apache2-utils
```

### Basic Load Test

```bash
# 100 requests, 10 concurrent
hey -n 100 -c 10 \
  -m POST \
  -H "Content-Type: application/json" \
  -d '{"model":"gemma2-2b-rag","messages":[{"role":"user","content":"test"}]}' \
  http://localhost:8000/v1/chat/completions
```

### Stress Test

```bash
# Gradually increase load
for i in 1 5 10 20 50; do
  echo "Testing with $i concurrent users"
  hey -n 100 -c $i \
    -m POST \
    -H "Content-Type: application/json" \
    -d '{"model":"gemma2-2b-rag","messages":[{"role":"user","content":"test"}]}' \
    http://localhost:8000/v1/chat/completions
done
```

## Bottleneck Analysis

### Common Bottlenecks

1. **LLM Generation** (60-70% of time)
   - Solution: Use faster model, GPU acceleration, caching
   
2. **Vector Search** (15-20% of time)
   - Solution: Optimize indexes, use HNSW, reduce top_k
   
3. **Re-ranking** (10-15% of time)
   - Solution: Reduce candidates, use faster model
   
4. **Database Queries** (5-10% of time)
   - Solution: Connection pooling, query optimization

### Measuring Bottlenecks

```python
import time

times = {}

# Measure retrieval
start = time.time()
nodes = retriever.retrieve(query)
times['retrieval'] = time.time() - start

# Measure re-ranking
start = time.time()
reranked = reranker.rerank(query, nodes)
times['reranking'] = time.time() - start

# Measure generation
start = time.time()
response = llm.complete(prompt)
times['generation'] = time.time() - start

print(f"Retrieval: {times['retrieval']:.2f}s")
print(f"Reranking: {times['reranking']:.2f}s")
print(f"Generation: {times['generation']:.2f}s")
```

## Cost Optimization

### Cloud Deployment Costs

Estimated monthly costs (AWS):

| Configuration | Instance | Cost/month |
|---------------|----------|------------|
| Small (CPU) | t3.large | $60 |
| Medium (CPU) | t3.xlarge | $120 |
| Large (GPU) | g4dn.xlarge | $390 |
| Production (GPU) | g4dn.2xlarge | $780 |

### Cost Reduction Strategies

1. **Use spot instances**: 70% savings
2. **Auto-scaling**: Pay for what you use
3. **Smaller models**: Faster + cheaper
4. **Caching**: Reduce compute costs
5. **Batch processing**: Better utilization

## Best Practices

1. **Start small**: Use Gemma 2B, scale up as needed
2. **Measure first**: Profile before optimizing
3. **Cache aggressively**: Cache queries, embeddings, results
4. **Use async**: Maximize concurrency
5. **Monitor continuously**: Track metrics over time
6. **Test load**: Know your limits before production
7. **Plan scaling**: Have scaling strategy ready
8. **Optimize iteratively**: Don't premature optimize

---

**Questions?** Check the [README](../README.md) or open an issue!

