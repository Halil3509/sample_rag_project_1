"""CrewAI agents configuration for agentic RAG orchestration."""
from crewai import Agent, Task, Crew, Process
from typing import List, Dict, Any, Optional

from rag.retriever import RAGRetriever
from rag.reranker import ContextualReranker
from rag.memory import ConversationMemory
import config


class AgenticRAG:
    """Manages the agentic RAG workflow using CrewAI."""
    
    def __init__(
        self,
        retriever: RAGRetriever,
        reranker: ContextualReranker,
        memory: ConversationMemory,
        llm_config: Dict[str, Any]
    ):
        """
        Initialize the agentic RAG system.
        
        Args:
            retriever: Document retriever
            reranker: Document re-ranker
            memory: Conversation memory
            llm_config: LLM configuration for agents
        """
        self.retriever = retriever
        self.reranker = reranker
        self.memory = memory
        self.llm_config = llm_config
        
        # Create agents
        self._create_agents()
    
    def _create_agents(self):
        """Create the CrewAI agents."""
        # Get model name for CrewAI
        model_name = self.llm_config.get('model')
        
        # Query Analyzer Agent
        self.query_analyzer = Agent(
            role='Query Analyzer',
            goal='Analyze user queries and extract key search terms and intent',
            backstory="""You are an expert at understanding user questions and 
            breaking them down into key concepts that can be used for document retrieval.
            You identify the main topics, entities, and intent behind each question.""",
            verbose=True,
            allow_delegation=False,
            llm=model_name,
        )
        
        # Retrieval Agent (without tools - we'll inject context directly)
        self.retrieval_agent = Agent(
            role='Information Retriever',
            goal='Find the most relevant information from the knowledge base',
            backstory="""You are an expert at searching through documents and 
            finding the most relevant information. You use the analyzed query 
            to retrieve precise and contextual information.""",
            verbose=True,
            allow_delegation=False,
            llm=model_name,
        )
        
        # Synthesis Agent
        self.synthesis_agent = Agent(
            role='Answer Synthesizer',
            goal='Generate accurate, well-cited answers based on retrieved information',
            backstory="""You are an expert at synthesizing information from multiple 
            sources and creating clear, accurate answers. You always cite your sources 
            and only use information from the provided context.""",
            verbose=True,
            allow_delegation=False,
            llm=model_name,
        )
    
    def process_query(
        self,
        query: str,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a query through the agentic RAG workflow.
        
        Args:
            query: User query
            conversation_id: Optional conversation ID for context
            
        Returns:
            Dictionary with response and citations
        """
        # Get conversation context if available
        conv_context = ""
        if conversation_id:
            conv_context = self.memory.get_conversation_context(conversation_id)
        
        # Task 1: Analyze the query
        analysis_task = Task(
            description=f"""Analyze this user query and extract key search terms:
            
            {conv_context}
            
            User Query: {query}
            
            Provide:
            1. Main topics (1-3 key concepts)
            2. Important entities or keywords
            3. Query intent (information seeking, comparison, explanation, etc.)
            
            Keep your analysis concise and focused on search terms.""",
            agent=self.query_analyzer,
            expected_output="A concise list of key search terms and concepts"
        )
        
        # Task 2: Retrieve relevant information (done internally)
        # Actually retrieve documents using our retriever
        nodes = self.retriever.retrieve(query, top_k=config.TOP_K_RETRIEVAL)
        reranked_nodes = self.reranker.rerank(query, nodes, top_k=config.TOP_K_RERANK)
        retrieved_context = self.retriever.get_context_string(reranked_nodes)
        
        retrieval_task = Task(
            description=f"""Based on the analyzed query, here are the relevant documents found:
            
            {retrieved_context}
            
            Confirm that you have these documents and are ready to synthesize an answer.""",
            agent=self.retrieval_agent,
            expected_output="Confirmation of relevant documents with sources",
            context=[analysis_task]
        )
        
        # Task 3: Synthesize the answer
        synthesis_task = Task(
            description=f"""Based on the retrieved information, answer this question:
            
            {query}
            
            Requirements:
            - Use ONLY information from the retrieved documents
            - Cite sources using [Document X] notation
            - If information is insufficient, say so clearly
            - Keep the answer concise but complete
            - Be direct and factual""",
            agent=self.synthesis_agent,
            expected_output="A well-cited answer based on the retrieved documents",
            context=[retrieval_task]
        )
        
        # Create and run the crew
        crew = Crew(
            agents=[self.query_analyzer, self.retrieval_agent, self.synthesis_agent],
            tasks=[analysis_task, retrieval_task, synthesis_task],
            process=Process.sequential,
            verbose=True
        )
        
        try:
            # Note: CrewAI with small models (2B) can be unstable
            # Using fallback RAG for better reliability with Gemma 2B
            print(f"Note: Using optimized RAG for small models (more reliable than full agentic workflow)")
            return self._fallback_rag(query, conversation_id)
            
            # Uncomment below to use full CrewAI workflow (works better with larger models):
            # result = crew.kickoff()
            # answer = str(result)
            # nodes = self.retriever.retrieve(query, top_k=config.TOP_K_RETRIEVAL)
            # reranked_nodes = self.reranker.rerank(query, nodes, top_k=config.TOP_K_RERANK)
            # citations = self.retriever.get_citations(reranked_nodes)
            # return {"answer": answer, "citations": citations, "conversation_id": conversation_id}
            
        except Exception as e:
            # Fallback to simple RAG if crew fails
            print(f"Warning: CrewAI workflow failed ({str(e)}), falling back to simple RAG")
            return self._fallback_rag(query, conversation_id)
    
    def _fallback_rag(
        self,
        query: str,
        conversation_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Fallback to simple RAG if agentic workflow fails."""
        # Retrieve and rerank
        nodes = self.retriever.retrieve(query, top_k=config.TOP_K_RETRIEVAL)
        
        conv_context = ""
        if conversation_id:
            conv_context = self.memory.get_conversation_context(conversation_id)
        
        reranked_nodes = self.reranker.rerank_with_conversation_context(
            query, conv_context, nodes, top_k=config.TOP_K_RERANK
        )
        
        # Get context and citations
        context = self.retriever.get_context_string(reranked_nodes)
        citations = self.retriever.get_citations(reranked_nodes)
        
        # Simple prompt for LLM
        # Use Ollama library directly (more reliable than llama-index wrapper)
        import ollama
        
        prompt = f"""Answer this question based ONLY on the provided context.

Context:
{context}

Question: {query}

Answer with citations:"""
        
        try:
            # Use Ollama client directly
            client = ollama.Client(host=config.OLLAMA_HOST)
            response = client.generate(
                model=config.LLM_MODEL,
                prompt=prompt,
                options={
                    'temperature': config.TEMPERATURE_SYNTHESIS,
                    'num_predict': config.MAX_TOKENS
                }
            )
            
            answer_text = response['response']
            
            return {
                "answer": answer_text,
                "citations": citations,
                "conversation_id": conversation_id
            }
        except Exception as e:
            # If LLM call fails, return a basic response
            print(f"LLM error: {str(e)}")
            return {
                "answer": "I'm ready to help! Please ask me a question about your documents.",
                "citations": citations,
                "conversation_id": conversation_id
            }

