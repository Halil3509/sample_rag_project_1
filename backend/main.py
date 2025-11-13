"""Main FastAPI application for the Agentic RAG backend."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn

from api.routes import router, initialize_components
from observability.phoenix_client import initialize_phoenix
import config


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events."""
    # Startup
    print("Starting Agentic RAG Backend...")
    print(f"Connecting to PostgreSQL at {config.POSTGRES_HOST}:{config.POSTGRES_PORT}")
    print(f"Connecting to Ollama at {config.OLLAMA_HOST}")
    print(f"Using LLM model: {config.LLM_MODEL}")
    print(f"Using embedding model: {config.EMBEDDING_MODEL}")
    
    try:
        # Initialize Phoenix for observability
        print("\nInitializing Arize Phoenix...")
        initialize_phoenix()
        
        # Initialize RAG components
        print("\nInitializing RAG components...")
        initialize_components()
        
        print("\n✓ All components initialized successfully!")
    except Exception as e:
        print(f"✗ Error initializing components: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    print("Shutting down Agentic RAG Backend...")


# Create FastAPI app
app = FastAPI(
    title="Agentic RAG API",
    description="OpenAI-compatible API for Agentic RAG system with document retrieval",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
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


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=config.BACKEND_HOST,
        port=config.BACKEND_PORT,
        reload=True
    )

