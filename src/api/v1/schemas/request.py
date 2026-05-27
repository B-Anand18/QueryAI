from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """Request model for query endpoint"""
    query: str = Field(..., min_length=1, max_length=500, description="User query")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is artificial intelligence?"
            }
        }
