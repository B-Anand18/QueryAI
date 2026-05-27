from fastapi import APIRouter, HTTPException, Depends

from src.api.v1.schemas.request import QueryRequest
from src.api.v1.schemas.response import QueryResponse
from src.core.agent.query_agent import QueryAgent

router = APIRouter(prefix="/query", tags=["Query"])

# Dependency to get agent instance
def get_agent():
    return QueryAgent()


@router.post("", response_model=QueryResponse)
async def query_endpoint(
    request: QueryRequest,
    agent: QueryAgent = Depends(get_agent)
) -> QueryResponse:
    """
    Main query endpoint - routes to cache or LLM intelligently.
    
    - Checks Redis cache first (free, instant)
    - Falls back to LLM if not cached (paid, slower)
    - Automatically caches LLM responses for future use
    """
    try:
        result = agent.process_query(request.query)
        return QueryResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
