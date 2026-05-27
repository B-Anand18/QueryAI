from typing import Dict, Any, Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI

from src.core.cache.redis_cache import RedisCache
from src.config.settings import get_settings

settings = get_settings()


class AgentState(TypedDict):
    query: str
    answer: str
    source: str
    confidence: float


class QueryAgent:
    def __init__(self):
        self.cache = RedisCache()
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            api_key=settings.OPENAI_API_KEY
        )
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("cache_lookup", self._cache_lookup_node)
        workflow.add_node("validation", self._validation_node)
        workflow.add_node("llm_query", self._llm_node)
        workflow.add_node("save_to_cache", self._save_to_cache_node)
        workflow.add_node("format_response", self._format_response_node)
        
        # Define flow
        workflow.set_entry_point("cache_lookup")
        workflow.add_conditional_edges(
            "cache_lookup",
            self._should_continue_after_cache,
            {"found": "format_response", "not_found": "validation"}
        )
        workflow.add_conditional_edges(
            "validation",
            self._should_continue_after_validation,
            {"valid": "llm_query", "invalid": "format_response"}
        )
        workflow.add_edge("llm_query", "save_to_cache")
        workflow.add_edge("save_to_cache", "format_response")
        workflow.add_edge("format_response", END)
        
        return workflow.compile()
    
    def _cache_lookup_node(self, state: AgentState) -> AgentState:
        """Node 1: Check Redis cache for existing answer"""
        cached_data = self.cache.get(state["query"])
        
        if cached_data:
            state["answer"] = cached_data["response"]
            state["source"] = "cache"
            state["confidence"] = cached_data["confidence"]
        
        return state
    
    def _validation_node(self, state: AgentState) -> AgentState:
        """Node 2: Validate if query is appropriate for LLM"""
        query = state["query"].strip()
        
        # Basic validation
        if len(query) < 3:
            state["answer"] = "Query too short. Please provide more details."
            state["source"] = "none"
            state["confidence"] = 0.0
        elif len(query) > 500:
            state["answer"] = "Query too long. Please keep it under 500 characters."
            state["source"] = "none"
            state["confidence"] = 0.0
        
        return state
    
    def _llm_node(self, state: AgentState) -> AgentState:
        """Node 3: Use LLM to get answer"""
        try:
            # Increment LLM call counter
            self.cache.increment_llm_calls()
            
            response = self.llm.invoke(state["query"])
            state["answer"] = response.content.strip()
            state["source"] = "llm"
            state["confidence"] = 0.85
        except Exception as e:
            state["answer"] = f"Error calling LLM: {str(e)}"
            state["source"] = "none"
            state["confidence"] = 0.0
        
        return state
    
    def _save_to_cache_node(self, state: AgentState) -> AgentState:
        """Node 4: Save LLM result to Redis cache"""
        if state["source"] == "llm" and state["answer"]:
            self.cache.set(
                query=state["query"],
                response=state["answer"],
                source="llm"
            )
        return state
    
    def _format_response_node(self, state: AgentState) -> AgentState:
        """Node 5: Format final response"""
        # Response is already formatted in state
        return state

    
    def _should_continue_after_cache(self, state: AgentState) -> Literal["found", "not_found"]:
        """Decide flow after cache lookup"""
        return "found" if state["source"] == "cache" else "not_found"
    
    def _should_continue_after_validation(self, state: AgentState) -> Literal["valid", "invalid"]:
        """Decide flow after validation"""
        return "invalid" if state["answer"] else "valid"
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Process user query through the agent"""
        initial_state: AgentState = {
            "query": query,
            "answer": "",
            "source": "none",
            "confidence": 0.0
        }
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        return {
            "query": query,
            "answer": final_state["answer"],
            "source": final_state["source"],
            "confidence": final_state["confidence"]
        }
