"""FastAPI routes for OpenAI-compatible API."""
from fastapi import APIRouter, HTTPException, Request
from typing import Dict, Any
import time
import uuid
from datetime import datetime

from api.models import (
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatCompletionChoice,
    ChatCompletionResponseMessage,
    ModelList,
    ModelInfo,
    HealthResponse,
    MetricsResponse,
    Citation
)
from rag.retriever import RAGRetriever
from rag.reranker import ContextualReranker
from rag.memory import ConversationMemory
from agents.crew_config import AgenticRAG
from llama_index.llms.ollama import Ollama
import config


router = APIRouter()

# Initialize components (will be done at startup)
retriever: RAGRetriever = None
reranker: ContextualReranker = None
memory: ConversationMemory = None
llm: Ollama = None
agentic_rag: AgenticRAG = None


def initialize_components():
    """Initialize RAG components."""
    global retriever, reranker, memory, llm, agentic_rag
    
    retriever = RAGRetriever()
    reranker = ContextualReranker()
    memory = ConversationMemory()
    llm = Ollama(
        model=config.LLM_MODEL,
        base_url=config.OLLAMA_HOST,
        temperature=config.TEMPERATURE_SYNTHESIS,
        request_timeout=120.0
    )
    
    # Initialize agentic RAG with CrewAI
    # CrewAI needs the model in format: ollama/modelname
    llm_config = {
        "model": f"ollama/{config.LLM_MODEL}",
        "base_url": config.OLLAMA_HOST
    }
    agentic_rag = AgenticRAG(retriever, reranker, memory, llm_config)


@router.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """
    OpenAI-compatible chat completions endpoint.
    
    This endpoint performs agentic RAG:
    1. Retrieves relevant context from the vector store
    2. Considers conversation history
    3. Generates a response with citations
    """
    try:
        # Get the last user message
        user_messages = [msg for msg in request.messages if msg.role == "user"]
        if not user_messages:
            raise HTTPException(status_code=400, detail="No user message found")
        
        query = user_messages[-1].content
        
        # Generate or use conversation ID
        conversation_id = request.conversation_id or memory.generate_conversation_id()
        
        # Process query through agentic RAG workflow
        result = agentic_rag.process_query(query, conversation_id)
        
        answer = result["answer"]
        citations = result["citations"]
        
        # Store conversation
        memory.add_message(conversation_id, "user", query)
        memory.add_message(conversation_id, "assistant", answer)
        
        # Build OpenAI-compatible response
        response_dict = {
            "id": f"chatcmpl-{uuid.uuid4().hex[:8]}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": answer
                    },
                    "finish_reason": "stop"
                }
            ],
            "citations": citations
        }
        
        return response_dict
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


@router.get("/v1/models", response_model=ModelList)
async def list_models():
    """List available models."""
    return ModelList(
        object="list",
        data=[
            ModelInfo(
                id="gemma2-2b-rag",
                object="model",
                created=int(time.time()),
                owned_by="agentic-rag-system"
            )
        ]
    )


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    services_status = {
        "api": "healthy",
        "database": "unknown",
        "ollama": "unknown",
        "retriever": "unknown"
    }
    
    # Check database
    try:
        if memory:
            memory.get_total_conversations()
            services_status["database"] = "healthy"
    except Exception:
        services_status["database"] = "unhealthy"
    
    # Check retriever
    try:
        if retriever:
            services_status["retriever"] = "healthy"
    except Exception:
        services_status["retriever"] = "unhealthy"
    
    # Check Ollama
    try:
        if llm:
            services_status["ollama"] = "healthy"
    except Exception:
        services_status["ollama"] = "unhealthy"
    
    return HealthResponse(
        status="healthy" if all(s == "healthy" for s in services_status.values()) else "degraded",
        timestamp=int(time.time()),
        services=services_status
    )


@router.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    """Get system metrics."""
    try:
        from sqlalchemy import create_engine, text
        
        engine = create_engine(config.DATABASE_URL)
        
        with engine.connect() as conn:
            # Get total documents
            result = conn.execute(text("SELECT COUNT(*) FROM document_metadata"))
            total_documents = result.scalar() or 0
            
            # Get total chunks (from vector store table)
            try:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {config.VECTOR_STORE_TABLE}"))
                total_chunks = result.scalar() or 0
            except Exception:
                total_chunks = 0
            
            # Get total conversations
            total_conversations = memory.get_total_conversations()
        
        return MetricsResponse(
            total_documents=total_documents,
            total_chunks=total_chunks,
            total_conversations=total_conversations
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving metrics: {str(e)}")

