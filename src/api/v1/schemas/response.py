from pydantic import BaseModel
from typing import Dict, Any


class QueryResponse(BaseModel):
    """Response model for query endpoint"""
    query: str
    answer: str
    source: str
    confidence: float
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is artificial intelligence?",
                "answer": "Artificial intelligence (AI) is...",
                "source": "cache",
                "confidence": 0.95
            }
        }


class StatsResponse(BaseModel):
    """Response model for stats endpoint"""
    cache_hits: int
    cache_misses: int
    llm_calls: int
    total_requests: int
    hit_rate_percentage: float
    estimated_savings_usd: float
    total_cost_usd: float
    cost_without_cache_usd: float


class HealthResponse(BaseModel):
    """Response model for health endpoint"""
    status: str
    api: str
    cache: Dict[str, Any]


class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    status: str
