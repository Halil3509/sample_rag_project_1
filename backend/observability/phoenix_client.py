"""Arize Phoenix integration for observability and prompt management."""
import os
from typing import Dict, Any, Optional
from phoenix.otel import register
from openinference.instrumentation.llama_index import LlamaIndexInstrumentor

import config


class PhoenixClient:
    """Manages Arize Phoenix integration for tracing and observability."""
    
    def __init__(self):
        """Initialize Phoenix client and tracing."""
        self.phoenix_host = config.PHOENIX_HOST
        self.project_name = config.PHOENIX_PROJECT_NAME
        self.session = None
        self.prompts = {}
        
        # Default prompts (fallback if Phoenix unavailable)
        self.default_prompts = {
            "query_analysis_prompt": """Analyze this user query and extract key search terms:

Query: {query}

Provide:
1. Main topics (1-3 key concepts)
2. Important entities or keywords
3. Query intent

Keep your analysis concise and focused on search terms.""",
            
            "retrieval_prompt": """Using the analyzed query, retrieve relevant information from the knowledge base.

Analyzed Query: {analyzed_query}

Use the document_retrieval tool to find the most relevant documents.""",
            
            "synthesis_prompt": """Based on the retrieved information, answer this question:

Question: {query}

Context:
{context}

Requirements:
- Use ONLY information from the retrieved documents
- Cite sources using [Document X] notation
- If information is insufficient, say so clearly
- Keep the answer concise but complete
- Be direct and factual"""
        }
    
    def initialize(self) -> bool:
        """
        Initialize Phoenix tracing and connect to Phoenix server.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Launch Phoenix session
            print(f"Connecting to Phoenix at {self.phoenix_host}...")
            
            # Register Phoenix tracer provider
            tracer_provider = register(
                project_name=self.project_name,
                endpoint=f"{self.phoenix_host}/v1/traces"
            )
            
            # Instrument LlamaIndex
            LlamaIndexInstrumentor().instrument(tracer_provider=tracer_provider)
            
            print(f"✓ Phoenix tracing initialized for project: {self.project_name}")
            print(f"  View traces at: {self.phoenix_host}")
            
            # Try to load prompts from Phoenix
            self._load_prompts()
            
            return True
            
        except Exception as e:
            print(f"⚠ Warning: Could not initialize Phoenix ({str(e)})")
            print(f"  Continuing with default prompts...")
            return False
    
    def _load_prompts(self):
        """Load prompts from Phoenix prompt management."""
        try:
            # In a production system, you would use Phoenix's prompt versioning API
            # For now, we'll use the default prompts
            print(f"  Using default prompts (Phoenix prompt API not yet implemented)")
            self.prompts = self.default_prompts
            
        except Exception as e:
            print(f"  Could not load prompts from Phoenix: {str(e)}")
            self.prompts = self.default_prompts
    
    def get_prompt(self, prompt_name: str, **kwargs) -> str:
        """
        Get a prompt by name and format it with provided kwargs.
        
        Args:
            prompt_name: Name of the prompt
            **kwargs: Variables to format the prompt with
            
        Returns:
            Formatted prompt string
        """
        prompt_template = self.prompts.get(
            prompt_name, 
            self.default_prompts.get(prompt_name, "")
        )
        
        try:
            return prompt_template.format(**kwargs)
        except KeyError as e:
            print(f"Warning: Missing prompt variable {e}")
            return prompt_template
    
    def trace_retrieval(
        self,
        query: str,
        retrieved_nodes: list,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Trace a retrieval operation.
        
        Args:
            query: The search query
            retrieved_nodes: List of retrieved nodes
            metadata: Optional metadata to log
        """
        # LlamaIndex auto-instrumentation handles this
        pass
    
    def trace_llm_call(
        self,
        prompt: str,
        response: str,
        model: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Trace an LLM call.
        
        Args:
            prompt: The input prompt
            response: The model response
            model: Model name
            metadata: Optional metadata to log
        """
        # LlamaIndex auto-instrumentation handles this
        pass
    
    def trace_agent_step(
        self,
        agent_name: str,
        input_data: str,
        output_data: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Trace an agent workflow step.
        
        Args:
            agent_name: Name of the agent
            input_data: Input to the agent
            output_data: Output from the agent
            metadata: Optional metadata to log
        """
        # CrewAI integration would go here
        pass


# Global Phoenix client instance
phoenix_client = PhoenixClient()


def initialize_phoenix() -> PhoenixClient:
    """
    Initialize and return the global Phoenix client.
    
    Returns:
        Initialized PhoenixClient instance
    """
    phoenix_client.initialize()
    return phoenix_client

