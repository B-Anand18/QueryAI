# 💰 QueryAI - Intelligent Cost-Saving Query Router

**Smart AI system that dramatically reduces LLM costs by intelligently routing queries between Redis cache and LLM API calls.**

## 🎯 The Problem

Every LLM API call costs money. Repeatedly asking the same or similar questions wastes:
- 💸 **Money** - $0.001+ per API call
- ⏱️ **Time** - 2-5 seconds per response
- 🔋 **Resources** - Unnecessary compute power

## 💡 The Solution

**QueryAI** intelligently decides whether to:
1. ✅ **Fetch from Redis Cache** (Free, instant)
2. 🤖 **Call LLM API** (Paid, slower) - Only when necessary
3. 🧠 **Learn & Cache** - Store LLM responses for future reuse

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        USER QUERY                           │
│                  "Any question goes here"                   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
              ┌──────────────────────┐
              │   FastAPI Gateway    │
              │  • REST API          │
              │  • Validation        │
              │  • Swagger Docs      │
              └──────────┬───────────┘
                         │
                         ▼
         ┌───────────────────────────────────┐
         │     LangGraph Orchestrator        │
         │   • 5-Node Decision Graph         │
         │   • State Management              │
         │   • Intelligent Routing           │
         └───────────────┬───────────────────┘
                         │
         ┌───────────────┴───────────────┐
         │                               │
         ▼                               ▼
┌─────────────────┐           ┌─────────────────┐
│  Redis Cache    │           │   OpenAI LLM    │
│  (Cloud)        │           │                 │
│ • Free          │           │ • Paid          │
│ • Instant       │           │ • Slower        │
│ • In-Memory     │◄──────────│ • Fallback Only │
│ • Auto-Expire   │  Learns   │                 │
└─────────────────┘           └─────────────────┘
```

---

## 🔄 LangGraph Node Architecture

```
                    ┌─────────────────────────────────────┐
                    │         USER QUERY INPUT            │
                    └──────────────┬──────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────────────┐
                    │   NODE 1: Cache Lookup               │
                    │                                      │
                    │   • Check if query exists in Redis   │
                    │   • Instant retrieval if found       │
                    │   • Zero cost operation              │
                    │   • Confidence based on cache age    │
                    └──────────────┬──────────────────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    │                             │
              Found in Cache?               Not Found?
                    │                             │
                    ▼                             ▼
     ┌──────────────────────────┐   ┌────────────────────────────┐
     │  NODE 5: Format Response │   │  NODE 2: Query Validation  │
     │                          │   │                            │
     │  • Return cached answer  │   │  • Validate query length   │
     │  • Source: Cache         │   │  • Check query format      │
     │  • Confidence: Age-based │   │  • Prevent invalid calls   │
     └──────────────────────────┘   └────────────┬───────────────┘
                                                  │
                                   ┌──────────────┴──────────────┐
                                   │                             │
                             Valid Query?                  Invalid?
                                   │                             │
                                   ▼                             ▼
                    ┌──────────────────────────┐   ┌────────────────────────┐
                    │  NODE 3: LLM API Call    │   │  NODE 5: Format        │
                    │                          │   │         Response       │
                    │  • Call OpenAI API       │   │                        │
                    │  • Generate new answer   │   │  • Reject query        │
                    │  • Cost: $0.001 per call │   │  • Source: None        │
                    │  • Track LLM usage       │   │                        │
                    └──────────────┬───────────┘   └────────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────────────┐
                    │   NODE 4: Save to Cache              │
                    │                                      │
                    │   • Cache LLM response in Redis      │
                    │   • Enable future instant retrieval  │
                    │   • Self-learning mechanism          │
                    │   • Auto-expire after TTL            │
                    └──────────────┬───────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────────────┐
                    │   NODE 5: Format Response            │
                    │                                      │
                    │   • Return LLM answer                │
                    │   • Source: LLM                      │
                    │   • Confidence: 85%                  │
                    └──────────────┬───────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────────────┐
                    │         RESPONSE TO USER             │
                    └──────────────────────────────────────┘
```

---

## 💰 Cost Savings Breakdown

### Scenario 1: Cache Hit (Cached Answer)
```
┌─────────────────────────────────────────┐
│ Query: "Previously asked question"      │
└─────────────────────────────────────────┘
              ↓
    🗄️ Redis Cache Lookup
              ↓
         ✅ FOUND!
              ↓
    ✨ Instant Response

💰 Cost: $0.00
⚡ Time: ~0.1ms
📊 Source: Cache
🎯 Confidence: Age-based (1.0 = fresh, 0.0 = about to expire)
```

### Scenario 2: LLM Call (New Question)
```
┌─────────────────────────────────────────┐
│ Query: "Never asked before"             │
└─────────────────────────────────────────┘
              ↓
    🗄️ Redis Cache Lookup
              ↓
         ❌ NOT FOUND
              ↓
    🔍 Validate Query
              ↓
         ✅ VALID
              ↓
    🤖 Call OpenAI API
              ↓
    💾 Save to Redis Cache
              ↓
    ✨ Return Answer

💰 Cost: $0.001 (first time only)
⚡ Time: ~3s (first time only)
📊 Source: LLM → Cached for future

💡 Next identical query = FREE!
```

### Scenario 3: Invalid Query
```
┌─────────────────────────────────────────┐
│ Query: "Out of scope question"          │
└─────────────────────────────────────────┘
              ↓
    🔍 Validate Query
              ↓
         ❌ INVALID
              ↓
    ❌ Reject Immediately

💰 Cost: $0.00 (no LLM call)
⚡ Time: ~10ms
📊 Source: Validation
```



## 🎯 Key Features

### 💰 Cost Optimization
- Redis cache-first approach eliminates redundant LLM calls
- Automatic caching of all LLM responses
- Smart validation prevents unnecessary API usage
- TTL-based auto-expiration keeps cache fresh

### 🧠 Self-Learning System
- Every LLM response is cached automatically
- Future identical queries served instantly from cache
- Continuously improving cost efficiency
- Generic query support (not limited to specific domains)

### ⚡ Performance
- **Cached queries:** <0.1ms response time (10x faster than SQLite)
- **New queries:** ~3s (LLM call)
- **Invalid queries:** ~10ms (early rejection)
- **In-memory storage:** Ultra-fast Redis Cloud

### 🔍 Intelligent Routing
- 5-node LangGraph workflow
- State-based decision making
- Age-based confidence scoring (fresher cache = higher confidence)

### 📊 Observability
- Full LangSmith tracing integration
- Source tracking (Cache vs LLM)
- Cost and performance metrics via `/stats` endpoint
- Real-time health monitoring via `/health` endpoint

---

## 📊 Real-World Impact

**1,000 queries with 70% repetition:**
- ❌ **Without QueryAI:** 1,000 × $0.001 = **$1.00**
- ✅ **With QueryAI:** 300 × $0.001 = **$0.30**
- 💰 **Savings: $0.70 (70%)**

**Scale to 1 million queries:**
- ❌ Without: **$1,000**
- ✅ With: **$300**
- 💰 **Savings: $700**

---

## 🔧 Technology Stack

- **FastAPI** - High-performance REST API
- **LangGraph** - Workflow orchestration & routing
- **LangChain** - LLM integration framework
- **OpenAI GPT-3.5** - AI model (fallback only)
- **Redis Cloud** - In-memory cache storage with auto-expiration
- **LangSmith** - Observability & tracing
- **Python 3.11+** - Core runtime

---

## 🎓 Use Cases

This architecture works for any query-based system:
- ✅ FAQ systems
- ✅ Knowledge bases
- ✅ Customer support bots
- ✅ Educational platforms
- ✅ Data lookup services
- ✅ Any repetitive Q&A workload
- ✅ Generic question answering (not domain-specific)

---

## 📈 Benefits Summary

| Benefit | Impact |
|---------|--------|
| 💰 **Cost Reduction** | Up to 90% savings on LLM costs |
| ⚡ **Speed Improvement** | 10,000x faster for cached queries (0.1ms vs 3s) |
| 🧠 **Self-Learning** | Automatically improves over time |
| 🛡️ **Smart Validation** | Prevents invalid API calls |
| 📊 **Full Observability** | Track every decision & cost via API endpoints |
| 🌐 **Cloud-Ready** | Redis Cloud for scalability |
| 🔄 **Auto-Expiration** | TTL-based cache freshness |
| 🎯 **Age-Based Confidence** | Know how fresh your cached data is |

---

## 🚀 API Endpoints

### Main Endpoints

**POST /query** - Process any query (cache or LLM)
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is artificial intelligence?"}'
```

**GET /stats** - Get cache performance metrics
```bash
curl http://localhost:8000/stats
```
Returns: cache hits, misses, LLM calls, cost savings, hit rate

**GET /health** - Check system health
```bash
curl http://localhost:8000/health
```
Returns: API status, Redis connection status, server info

**DELETE /cache/clear** - Clear all cached queries (admin)
```bash
curl -X DELETE http://localhost:8000/cache/clear
```

**DELETE /cache/query** - Delete specific query from cache
```bash
curl -X DELETE "http://localhost:8000/cache/query?query=What%20is%20AI?"
```

**GET /docs** - Interactive API documentation (Swagger UI)
```
http://localhost:8000/docs
```

---

## ⚙️ Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create `.env` file with:
```env
# OpenAI API Key
OPENAI_API_KEY=your_openai_key_here

# Redis Cloud Configuration
REDIS_HOST=your-redis-host.redis.io
REDIS_PORT=17982
REDIS_PASSWORD=your_redis_password
REDIS_DB=0
REDIS_SSL=true
REDIS_DECODE_RESPONSES=true

# Cache Settings
CACHE_TTL=3600  # 1 hour
CACHE_MAX_SIZE=10000

# LangSmith (Optional)
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_PROJECT=QueryAI
```

### 3. Run the Application
```bash
python main.py
```

Server starts at: `http://localhost:8000`

### 4. Test the API
```bash
# Test query endpoint
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is Python?"}'

# Check statistics
curl http://localhost:8000/stats

# Check health
curl http://localhost:8000/health
```

---

## 🔍 How Confidence Works

Confidence is calculated based on **cache age**:

- **Fresh cache (just stored):** confidence = 1.0 (100%)
- **Half-life (30 min old, TTL=1hr):** confidence = 0.5 (50%)
- **About to expire (59 min old):** confidence = 0.02 (2%)

**Formula:** `confidence = 1.0 - (age_in_seconds / ttl)`

This helps you know if cached data might be stale!

---

## 📊 Monitoring Your Savings

Use the `/stats` endpoint to track:

```json
{
  "cache_hits": 700,
  "cache_misses": 300,
  "llm_calls": 300,
  "total_requests": 1000,
  "hit_rate_percentage": 70.0,
  "estimated_savings_usd": 0.70,
  "total_cost_usd": 0.30,
  "cost_without_cache_usd": 1.00
}
```

**Interpretation:**
- 70% hit rate = 70% of queries served from cache (free!)
- Saved $0.70 out of $1.00 (70% cost reduction)
- Only paid for 300 LLM calls instead of 1000

---

Built with ❤️ for cost-efficient AI systems.