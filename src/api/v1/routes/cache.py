from fastapi import APIRouter, HTTPException, Depends, Query

from src.api.v1.schemas.response import MessageResponse
from src.core.cache.redis_cache import RedisCache

router = APIRouter(prefix="/cache", tags=["Cache Management"])

# Dependency to get cache instance
def get_cache():
    return RedisCache()


@router.delete("/clear", response_model=MessageResponse)
async def clear_cache_endpoint(cache: RedisCache = Depends(get_cache)):
    """
    Clear all cached queries (admin endpoint).
    
    WARNING: This will delete all cached data!
    Statistics will be preserved.
    """
    try:
        success = cache.clear_all()
        if success:
            return MessageResponse(
                message="Cache cleared successfully",
                status="success"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to clear cache")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/query", response_model=MessageResponse)
async def delete_query_endpoint(
    query: str = Query(..., description="The exact query string to remove"),
    cache: RedisCache = Depends(get_cache)
):
    """
    Delete a specific query from cache.
    
    Args:
        query: The exact query string to remove
    """
    try:
        success = cache.delete(query)
        if success:
            return MessageResponse(
                message="Query deleted from cache",
                status="success"
            )
        else:
            return MessageResponse(
                message="Query not found in cache",
                status="not_found"
            )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
