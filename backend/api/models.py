"""Pydantic models for API request/response schemas."""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """A single chat message."""
    role: str = Field(..., description="Role of the message sender (user/assistant/system)")
    content: str = Field(..., description="Content of the message")


class ChatCompletionRequest(BaseModel):
    """OpenAI-compatible chat completion request."""
    model: str = Field(default="gemma2-2b-rag", description="Model to use")
    messages: List[ChatMessage] = Field(..., description="List of messages in the conversation")
    temperature: Optional[float] = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: Optional[int] = Field(default=512, ge=1)
    stream: Optional[bool] = Field(default=False, description="Whether to stream responses")
    conversation_id: Optional[str] = Field(default=None, description="Conversation ID for memory")


class Citation(BaseModel):
    """Citation information for a response."""
    text: str = Field(..., description="Chunk content")
    source: str = Field(..., description="Source document name")
    page: Optional[int] = Field(None, description="Page number if available")
    score: float = Field(..., description="Relevance score")
    chunk_id: Optional[str] = Field(None, description="Unique chunk identifier")


class ChatCompletionResponseMessage(BaseModel):
    """Message in the chat completion response."""
    role: str
    content: str


class ChatCompletionChoice(BaseModel):
    """A single completion choice."""
    index: int
    message: ChatCompletionResponseMessage
    finish_reason: str


class ChatCompletionUsage(BaseModel):
    """Token usage information."""
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class ChatCompletionResponse(BaseModel):
    """OpenAI-compatible chat completion response."""
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatCompletionChoice]
    usage: Optional[ChatCompletionUsage] = None
    citations: Optional[List[Citation]] = None


class ModelInfo(BaseModel):
    """Information about an available model."""
    id: str
    object: str = "model"
    created: int
    owned_by: str = "agentic-rag-system"


class ModelList(BaseModel):
    """List of available models."""
    object: str = "list"
    data: List[ModelInfo]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: int
    services: Dict[str, str]


class MetricsResponse(BaseModel):
    """Metrics response."""
    total_documents: int
    total_chunks: int
    total_conversations: int

