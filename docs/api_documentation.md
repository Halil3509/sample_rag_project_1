# API Documentation

Complete API reference for the Agentic RAG System backend.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication (development mode).

For production, implement API key authentication:
```bash
Authorization: Bearer YOUR_API_KEY
```

## OpenAPI/Swagger Documentation

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Endpoints

### Root

Get API information and available endpoints.

```http
GET /
```

**Response:**
```json
{
  "name": "Agentic RAG API",
  "version": "1.0.0",
  "status": "running",
  "endpoints": {
    "chat": "/v1/chat/completions",
    "models": "/v1/models",
    "health": "/health",
    "metrics": "/metrics"
  }
}
```

---

### Chat Completions

Process a chat query through the agentic RAG system.

```http
POST /v1/chat/completions
```

**Request Body:**
```json
{
  "model": "gemma2-2b-rag",
  "messages": [
    {
      "role": "user",
      "content": "What is machine learning?"
    }
  ],
  "temperature": 0.7,
  "max_tokens": 512,
  "conversation_id": "optional-conversation-id"
}
```

**Parameters:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `model` | string | Yes | Model identifier (e.g., "gemma2-2b-rag") |
| `messages` | array | Yes | Array of message objects with role and content |
| `temperature` | float | No | Controls randomness (0.0-1.0), default: 0.7 |
| `max_tokens` | integer | No | Maximum tokens to generate, default: 512 |
| `conversation_id` | string | No | ID for multi-turn conversations |

**Response:**
```json
{
  "id": "chatcmpl-abc123",
  "object": "chat.completion",
  "created": 1699564800,
  "model": "gemma2-2b-rag",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Machine learning is a subset of artificial intelligence..."
      },
      "finish_reason": "stop"
    }
  ],
  "citations": [
    {
      "text": "Relevant excerpt from document",
      "source": "document.pdf",
      "page": 5,
      "score": 0.89
    }
  ]
}
```

**Status Codes:**
- `200 OK` - Successful response
- `400 Bad Request` - Invalid request format
- `500 Internal Server Error` - Server error

**Example with curl:**
```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma2-2b-rag",
    "messages": [
      {"role": "user", "content": "What is machine learning?"}
    ]
  }'
```

**Example with Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/v1/chat/completions",
    json={
        "model": "gemma2-2b-rag",
        "messages": [
            {"role": "user", "content": "What is machine learning?"}
        ]
    }
)

data = response.json()
answer = data["choices"][0]["message"]["content"]
citations = data.get("citations", [])

print(f"Answer: {answer}")
print(f"Citations: {len(citations)}")
```

---

### List Models

Get available models.

```http
GET /v1/models
```

**Response:**
```json
{
  "object": "list",
  "data": [
    {
      "id": "gemma2-2b-rag",
      "object": "model",
      "created": 1699564800,
      "owned_by": "agentic-rag-system"
    }
  ]
}
```

**Example:**
```bash
curl http://localhost:8000/v1/models
```

---

### Health Check

Check system health and service status.

```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": 1699564800,
  "services": {
    "api": "healthy",
    "database": "healthy",
    "ollama": "healthy",
    "retriever": "healthy"
  }
}
```

**Status Values:**
- `healthy` - Service is operational
- `degraded` - Some services are down
- `unhealthy` - Critical services are down

**Example:**
```bash
curl http://localhost:8000/health
```

---

### System Metrics

Get system metrics and statistics.

```http
GET /metrics
```

**Response:**
```json
{
  "total_documents": 42,
  "total_chunks": 1250,
  "total_conversations": 15
}
```

**Example:**
```bash
curl http://localhost:8000/metrics
```

---

## Data Models

### Message Object

```typescript
interface Message {
  role: "user" | "assistant" | "system";
  content: string;
}
```

### Citation Object

```typescript
interface Citation {
  text: string;        // Excerpt from source document
  source: string;      // Source document filename
  page?: number;       // Page number (if applicable)
  score: number;       // Relevance score (0.0-1.0)
}
```

### ChatCompletionRequest

```typescript
interface ChatCompletionRequest {
  model: string;
  messages: Message[];
  temperature?: number;
  max_tokens?: number;
  conversation_id?: string;
}
```

### ChatCompletionResponse

```typescript
interface ChatCompletionResponse {
  id: string;
  object: "chat.completion";
  created: number;
  model: string;
  choices: Array<{
    index: number;
    message: Message;
    finish_reason: "stop" | "length";
  }>;
  citations: Citation[];
}
```

---

## Conversation Management

### Multi-Turn Conversations

To maintain context across multiple queries, use the same `conversation_id`:

```python
import requests

conversation_id = "user-session-001"

# First query
response1 = requests.post(
    "http://localhost:8000/v1/chat/completions",
    json={
        "model": "gemma2-2b-rag",
        "messages": [
            {"role": "user", "content": "What is AI?"}
        ],
        "conversation_id": conversation_id
    }
)

# Follow-up query (context maintained)
response2 = requests.post(
    "http://localhost:8000/v1/chat/completions",
    json={
        "model": "gemma2-2b-rag",
        "messages": [
            {"role": "user", "content": "What is AI?"},
            {"role": "assistant", "content": response1.json()["choices"][0]["message"]["content"]},
            {"role": "user", "content": "Can you explain more?"}
        ],
        "conversation_id": conversation_id
    }
)
```

---

## Error Handling

### Error Response Format

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common Errors

**400 Bad Request:**
```json
{
  "detail": "No user message found"
}
```

**500 Internal Server Error:**
```json
{
  "detail": "Error processing request: Connection timeout"
}
```

---

## Rate Limiting

Currently, no rate limiting is implemented.

For production, consider implementing:
- Per-IP rate limiting
- Per-API-key rate limiting
- Request throttling

---

## Best Practices

### 1. Provide Context in Messages

Include previous messages for better context:

```json
{
  "messages": [
    {"role": "user", "content": "What is AI?"},
    {"role": "assistant", "content": "AI is..."},
    {"role": "user", "content": "How does it work?"}
  ]
}
```

### 2. Use Conversation IDs

For multi-turn conversations, use consistent conversation IDs:

```python
conversation_id = f"user-{user_id}-{session_id}"
```

### 3. Handle Citations

Always display citations to users for transparency:

```python
for citation in response["citations"]:
    print(f"Source: {citation['source']}, Page: {citation.get('page', 'N/A')}")
```

### 4. Error Handling

Implement proper error handling:

```python
try:
    response = requests.post(url, json=data, timeout=30)
    response.raise_for_status()
    return response.json()
except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.HTTPError as e:
    print(f"HTTP error: {e}")
except Exception as e:
    print(f"Error: {e}")
```

---

## OpenAI Compatibility

The API is compatible with OpenAI's Chat Completions API format, allowing you to use it with OpenAI-compatible clients:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="dummy-key"  # Not validated currently
)

response = client.chat.completions.create(
    model="gemma2-2b-rag",
    messages=[
        {"role": "user", "content": "What is machine learning?"}
    ]
)

print(response.choices[0].message.content)
```

---

## WebSocket Support

WebSocket support is not currently implemented.

For streaming responses, consider implementing Server-Sent Events (SSE) or WebSocket endpoints.

---

## Examples

### Python SDK Example

```python
import requests
from typing import List, Dict, Any


class AgenticRAGClient:
    """Client for Agentic RAG API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
    
    def chat(
        self,
        message: str,
        conversation_id: str = None,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """Send a chat message and get response."""
        response = requests.post(
            f"{self.base_url}/v1/chat/completions",
            json={
                "model": "gemma2-2b-rag",
                "messages": [{"role": "user", "content": message}],
                "temperature": temperature,
                "conversation_id": conversation_id
            }
        )
        response.raise_for_status()
        return response.json()
    
    def health(self) -> Dict[str, Any]:
        """Check system health."""
        response = requests.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()


# Usage
client = AgenticRAGClient()

# Check health
health = client.health()
print(f"Status: {health['status']}")

# Chat
response = client.chat("What is machine learning?")
answer = response["choices"][0]["message"]["content"]
print(f"Answer: {answer}")
```

### JavaScript/Node.js Example

```javascript
const axios = require('axios');

class AgenticRAGClient {
  constructor(baseURL = 'http://localhost:8000') {
    this.baseURL = baseURL;
  }

  async chat(message, conversationId = null, temperature = 0.7) {
    const response = await axios.post(
      `${this.baseURL}/v1/chat/completions`,
      {
        model: 'gemma2-2b-rag',
        messages: [{ role: 'user', content: message }],
        temperature,
        conversation_id: conversationId
      }
    );
    return response.data;
  }

  async health() {
    const response = await axios.get(`${this.baseURL}/health`);
    return response.data;
  }
}

// Usage
const client = new AgenticRAGClient();

(async () => {
  // Check health
  const health = await client.health();
  console.log(`Status: ${health.status}`);

  // Chat
  const response = await client.chat('What is machine learning?');
  const answer = response.choices[0].message.content;
  console.log(`Answer: ${answer}`);
})();
```

---

## Performance Considerations

### Response Times

Typical response times:
- **Health check**: <100ms
- **Models list**: <100ms
- **Chat completion**: 2-5 seconds (depends on model and query complexity)

### Optimization Tips

1. **Reduce top_k**: Lower retrieval count in config
2. **Use faster model**: Switch to smaller LLM
3. **Caching**: Implement response caching
4. **Load balancing**: Use multiple backend instances

---

## Support

- **Documentation**: [README.md](../README.md)
- **Issues**: [GitHub Issues](https://github.com/OWNER/REPO/issues)
- **API Updates**: Check [CHANGELOG.md](../CHANGELOG.md)

---

**Last Updated**: November 2025

