from fastapi import APIRouter, Depends

from src.api.v1.schemas.response import HealthResponse
from src.core.cache.redis_cache import RedisCache

router = APIRouter(prefix="/health", tags=["Health"])

# Dependency to get cache instance
def get_cache():
    return RedisCache()


@router.get("", response_model=HealthResponse)
async def health_check(cache: RedisCache = Depends(get_cache)):
    """
    Check system health status.
    
    Returns:
    - API status
    - Redis connection status
    - Redis server info
    """
    try:
        cache_health = cache.health_check()
        return HealthResponse(
            status="healthy" if cache_health.get("connected") else "degraded",
            api="operational",
            cache=cache_health
        )
    except Exception as e:
        return HealthResponse(
            status="unhealthy",
            api="operational",
            cache={"status": "error", "message": str(e)}
        )
