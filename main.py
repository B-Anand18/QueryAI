import os
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.config.settings import get_settings
from src.api.v1.routes import query, stats, health, cache
from src.api.middleware.error_handler import (
    http_exception_handler,
    validation_exception_handler,
    general_exception_handler
)
from src.utils.logger import logger

settings = get_settings()

# LangSmith tracing setup
os.environ["LANGCHAIN_TRACING_V2"] = str(settings.LANGCHAIN_TRACING_V2)
if settings.LANGCHAIN_API_KEY:
    os.environ["LANGCHAIN_API_KEY"] = settings.LANGCHAIN_API_KEY
os.environ["LANGCHAIN_PROJECT"] = settings.LANGCHAIN_PROJECT

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="Smart AI system that reduces LLM costs by intelligently routing queries between cache and LLM",
    version=settings.APP_VERSION
)

# Register exception handlers
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Include routers
app.include_router(query.router, prefix="/api/v1")
app.include_router(stats.router, prefix="/api/v1")
app.include_router(health.router, prefix="/api/v1")
app.include_router(cache.router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": f"{settings.APP_NAME} - Intelligent Cost-Saving Query Router",
        "version": settings.APP_VERSION,
        "endpoints": {
            "query": "/api/v1/query",
            "stats": "/api/v1/stats",
            "health": "/api/v1/health",
            "cache_clear": "/api/v1/cache/clear",
            "cache_delete": "/api/v1/cache/query",
            "docs": "/docs"
        }
    }


@app.on_event("startup")
async def startup_event():
    """Application startup event"""
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Redis Host: {settings.REDIS_HOST}:{settings.REDIS_PORT}")
    logger.info(f"Cache TTL: {settings.CACHE_TTL} seconds")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event"""
    logger.info(f"Shutting down {settings.APP_NAME}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
