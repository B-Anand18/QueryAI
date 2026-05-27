# QueryAI - Enterprise Project Structure

## Overview
This document describes the enterprise-level project structure for QueryAI.

## Directory Structure

```
QueryAI/
│
├── src/                              # Source code
│   ├── __init__.py
│   │
│   ├── api/                          # API layer
│   │   ├── __init__.py
│   │   ├── v1/                       # API version 1
│   │   │   ├── __init__.py
│   │   │   ├── routes/               # Route handlers
│   │   │   │   ├── __init__.py
│   │   │   │   ├── query.py          # POST /api/v1/query
│   │   │   │   ├── stats.py          # GET /api/v1/stats
│   │   │   │   ├── health.py         # GET /api/v1/health
│   │   │   │   └── cache.py          # DELETE /api/v1/cache/*
│   │   │   └── schemas/              # Pydantic models
│   │   │       ├── __init__.py
│   │   │       ├── request.py        # Request models
│   │   │       └── response.py       # Response models
│   │   └── middleware/               # Custom middleware
│   │       ├── __init__.py
│   │       └── error_handler.py      # Global error handling
│   │
│   ├── core/                         # Core business logic
│   │   ├── __init__.py
│   │   ├── agent/                    # LangGraph agent
│   │   │   ├── __init__.py
│   │   │   └── query_agent.py        # QueryAgent class
│   │   ├── cache/                    # Cache management
│   │   │   ├── __init__.py
│   │   │   └── redis_cache.py        # RedisCache class
│   │   └── llm/                      # LLM integrations
│   │       └── __init__.py
│   │
│   ├── config/                       # Configuration
│   │   ├── __init__.py
│   │   └── settings.py               # Pydantic settings
│   │
│   └── utils/                        # Utilities
│       ├── __init__.py
│       └── logger.py                 # Logging setup
│
├── .env                              # Environment variables
├── .env.example                      # Environment template
├── .gitignore                        # Git ignore rules
├── main.py                           # Application entry point
├── README.md                         # Project documentation
├── STRUCTURE.md                      # This file
└── requirements.txt                  # Dependencies
```

## Layer Responsibilities

### 1. API Layer (`src/api/`)
**Purpose:** Handle HTTP requests/responses, routing, validation

**Components:**
- **Routes:** Individual endpoint handlers organized by feature
- **Schemas:** Pydantic models for request/response validation
- **Middleware:** Cross-cutting concerns (error handling, logging)

**Key Features:**
- API versioning (v1, v2, etc.)
- Separation of concerns (each route in its own file)
- Centralized error handling
- Request/response validation

### 2. Core Layer (`src/core/`)
**Purpose:** Business logic, domain models, core functionality

**Components:**
- **Agent:** LangGraph workflow and query processing
- **Cache:** Redis cache management and operations
- **LLM:** Language model integrations

**Key Features:**
- Independent of API layer (can be used in CLI, tests, etc.)
- Pure business logic
- No HTTP/FastAPI dependencies

### 3. Config Layer (`src/config/`)
**Purpose:** Configuration management

**Components:**
- **Settings:** Centralized configuration using Pydantic
- Environment variable loading
- Type-safe configuration access

**Key Features:**
- Single source of truth for configuration
- Type validation
- Environment-based configuration

### 4. Utils Layer (`src/utils/`)
**Purpose:** Shared utilities and helpers

**Components:**
- **Logger:** Logging configuration
- Other utilities as needed

## API Endpoints

All endpoints are now prefixed with `/api/v1`:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Root endpoint with API info |
| `/api/v1/query` | POST | Process query (cache or LLM) |
| `/api/v1/stats` | GET | Cache statistics |
| `/api/v1/health` | GET | System health check |
| `/api/v1/cache/clear` | DELETE | Clear all cache |
| `/api/v1/cache/query` | DELETE | Delete specific query |
| `/docs` | GET | Swagger documentation |

## Import Patterns

### From API routes:
```python
from src.api.v1.schemas.request import QueryRequest
from src.api.v1.schemas.response import QueryResponse
from src.core.agent.query_agent import QueryAgent
```

### From core modules:
```python
from src.config.settings import get_settings
from src.core.cache.redis_cache import RedisCache
from src.utils.logger import logger
```

### In main.py:
```python
from src.api.v1.routes import query, stats, health, cache
from src.config.settings import get_settings
```

## Configuration Management

Configuration is centralized in `src/config/settings.py`:

```python
from src.config.settings import get_settings

settings = get_settings()
print(settings.REDIS_HOST)
print(settings.CACHE_TTL)
```

## Benefits of This Structure

### 1. Scalability
- Easy to add new API versions (v2, v3)
- Easy to add new routes
- Easy to add new core modules

### 2. Maintainability
- Clear separation of concerns
- Each file has a single responsibility
- Easy to locate code

### 3. Testability
- Core logic independent of API
- Easy to mock dependencies
- Clear boundaries between layers

### 4. Team Collaboration
- Multiple developers can work on different routes
- Clear ownership of modules
- Reduced merge conflicts

### 5. API Versioning
- Support multiple API versions simultaneously
- Gradual migration path
- Backward compatibility

## Migration from Old Structure

### Old Structure:
```
QueryAI/
├── agent.py
├── cache.py
└── main.py (with all endpoints)
```

### New Structure:
```
QueryAI/
├── src/
│   ├── core/agent/query_agent.py (was agent.py)
│   ├── core/cache/redis_cache.py (was cache.py)
│   └── api/v1/routes/*.py (was in main.py)
└── main.py (now just app setup)
```

## Running the Application

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

The application will start on `http://localhost:8000`

## Next Steps (Future Enhancements)

1. **Testing:** Add `tests/` directory with unit/integration tests
2. **Documentation:** Add `docs/` directory with detailed documentation
3. **Deployment:** Add `deployment/` with Docker, K8s configs
4. **CI/CD:** Add `.github/workflows/` for automated testing/deployment
5. **Monitoring:** Add observability tools (Prometheus, Grafana)

## Notes

- All imports use absolute paths from `src/`
- Configuration is centralized and type-safe
- API versioning allows evolution without breaking changes
- Core business logic is independent of API layer
- Structure follows enterprise best practices
