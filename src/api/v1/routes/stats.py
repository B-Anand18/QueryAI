from fastapi import APIRouter, HTTPException, Depends

from src.api.v1.schemas.response import StatsResponse
from src.core.cache.redis_cache import RedisCache

router = APIRouter(prefix="/stats", tags=["Statistics"])

# Dependency to get cache instance
def get_cache():
    return RedisCache()


@router.get("", response_model=StatsResponse)
async def stats_endpoint(cache: RedisCache = Depends(get_cache)):
    """
    Get cache performance statistics.
    
    Returns metrics on:
    - Cache hits/misses
    - LLM call count
    - Cost savings
    - Hit rate percentage
    """
    try:
        stats = cache.get_stats()
        return StatsResponse(**stats)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
