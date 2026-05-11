import re
from typing import Dict, Any, Literal
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from database import Database

class AgentState(TypedDict):
    query: str
    answer: str
    source: str
    confidence: float
    country: str
    capital: str

class CountryCapitalAgent:
    def __init__(self):
        self.db = Database()
        self.llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("db_lookup", self._db_lookup_node)
        workflow.add_node("validation", self._validation_node)
        workflow.add_node("llm_query", self._llm_node)
        workflow.add_node("save_to_db", self._save_to_db_node)
        workflow.add_node("format_response", self._format_response_node)
        
        # Define flow
        workflow.set_entry_point("db_lookup")
        workflow.add_conditional_edges(
            "db_lookup",
            self._should_continue_after_db,
            {"found": "format_response", "not_found": "validation"}
        )
        workflow.add_conditional_edges(
            "validation",
            self._should_continue_after_validation,
            {"valid": "llm_query", "invalid": "format_response"}
        )
        workflow.add_edge("llm_query", "save_to_db")
        workflow.add_edge("save_to_db", "format_response")
        workflow.add_edge("format_response", END)
        
        return workflow.compile()
    
    def _db_lookup_node(self, state: AgentState) -> AgentState:
        """Node 1: Check database for existing answer"""
        country = self._extract_country(state["query"])
        if country:
            capital = self.db.get_capital(country)
            if capital:
                state["answer"] = capital
                state["source"] = "db"
                state["confidence"] = 1.0
                state["country"] = country
                state["capital"] = capital
        return state
    
    def _validation_node(self, state: AgentState) -> AgentState:
        """Node 2: Validate if query is about country capitals"""
        query_lower = state["query"].lower()
        capital_keywords = ["capital", "capital of", "what is the capital", "capital city"]
        
        # Check if query contains capital-related keywords
        is_valid = any(keyword in query_lower for keyword in capital_keywords)
        
        # Extract country name for validation
        country = self._extract_country(state["query"])
        if country and is_valid:
            state["country"] = country
        else:
            state["answer"] = "Cannot answer"
            state["source"] = "none"
            state["confidence"] = 0.0
        
        return state
    
    def _llm_node(self, state: AgentState) -> AgentState:
        """Node 3: Use LLM to get answer"""
        prompt = f"What is the capital of {state['country']}? Answer with just the city name."
        
        try:
            response = self.llm.invoke(prompt)
            state["capital"] = response.content.strip()
            state["answer"] = state["capital"]
            state["source"] = "llm"
            state["confidence"] = 0.8
        except Exception:
            state["answer"] = "Cannot answer"
            state["source"] = "none"
            state["confidence"] = 0.0
        
        return state
    
    def _save_to_db_node(self, state: AgentState) -> AgentState:
        """Node 4: Save LLM result to database"""
        if state["country"] and state["capital"] and state["source"] == "llm":
            self.db.save_country_capital(state["country"], state["capital"])
        return state
    
    def _format_response_node(self, state: AgentState) -> AgentState:
        """Node 5: Format final response"""
        # Response is already formatted in state
        return state
    
    def _extract_country(self, query: str) -> str:
        """Extract country name from query"""
        # Simple regex to extract country after "capital of" or similar patterns
        patterns = [
            r"capital of ([A-Za-z\s]+)",
            r"what is the capital of ([A-Za-z\s]+)",
            r"([A-Za-z\s]+)'s capital",
            r"capital city of ([A-Za-z\s]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return ""
    
    def _should_continue_after_db(self, state: AgentState) -> Literal["found", "not_found"]:
        """Decide flow after database lookup"""
        return "found" if state["source"] == "db" else "not_found"
    
    def _should_continue_after_validation(self, state: AgentState) -> Literal["valid", "invalid"]:
        """Decide flow after validation"""
        return "valid" if state["country"] and state["answer"] != "Cannot answer" else "invalid"
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Process user query through the agent"""
        initial_state: AgentState = {
            "query": query,
            "answer": "",
            "source": "none",
            "confidence": 0.0,
            "country": "",
            "capital": ""
        }
        
        # Run the graph
        final_state = self.graph.invoke(initial_state)
        
        return {
            "query": query,
            "answer": final_state["answer"],
            "source": final_state["source"],
            "confidence": final_state["confidence"]
        }