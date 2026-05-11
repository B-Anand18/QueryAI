# 💰 QueryAI - Intelligent Cost-Saving Query Router

**Smart AI system that dramatically reduces LLM costs by intelligently routing queries between database cache and LLM API calls.**

## 🎯 The Problem

Every LLM API call costs money. Repeatedly asking the same or similar questions wastes:
- 💸 **Money** - $0.001+ per API call
- ⏱️ **Time** - 2-5 seconds per response
- 🔋 **Resources** - Unnecessary compute power

## 💡 The Solution

**QueryAI** intelligently decides whether to:
1. ✅ **Fetch from Database** (Free, instant)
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
│  SQLite Cache   │           │   OpenAI LLM    │
│                 │           │                 │
│ • Free          │           │ • Paid          │
│ • Instant       │           │ • Slower        │
│ • Persistent    │◄──────────│ • Fallback Only │
│                 │  Learns   │                 │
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
                    │   NODE 1: Database Lookup            │
                    │                                      │
                    │   • Check if query exists in cache   │
                    │   • Instant retrieval if found       │
                    │   • Zero cost operation              │
                    └──────────────┬──────────────────────┘
                                   │
                    ┌──────────────┴──────────────┐
                    │                             │
              Found in DB?                  Not Found?
                    │                             │
                    ▼                             ▼
     ┌──────────────────────────┐   ┌────────────────────────────┐
     │  NODE 5: Format Response │   │  NODE 2: Query Validation  │
     │                          │   │                            │
     │  • Return cached answer  │   │  • Validate query scope    │
     │  • Source: Database      │   │  • Check query relevance   │
     │  • Confidence: 100%      │   │  • Prevent invalid calls   │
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
                    └──────────────┬───────────┘   └────────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────────────┐
                    │   NODE 4: Save to Database           │
                    │                                      │
                    │   • Cache LLM response               │
                    │   • Enable future instant retrieval  │
                    │   • Self-learning mechanism          │
                    └──────────────┬───────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────────────┐
                    │   NODE 5: Format Response            │
                    │                                      │
                    │   • Return LLM answer                │
                    │   • Source: LLM                      │
                    │   • Confidence: 80%                  │
                    └──────────────┬───────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────────────────┐
                    │         RESPONSE TO USER             │
                    └──────────────────────────────────────┘
```

---

## 💰 Cost Savings Breakdown

### Scenario 1: Database Hit (Cached Answer)
```
┌─────────────────────────────────────────┐
│ Query: "Previously asked question"      │
└─────────────────────────────────────────┘
              ↓
    🗄️ Database Lookup
              ↓
         ✅ FOUND!
              ↓
    ✨ Instant Response

💰 Cost: $0.00
⚡ Time: ~1ms
📊 Source: Database
```

### Scenario 2: LLM Call (New Question)
```
┌─────────────────────────────────────────┐
│ Query: "Never asked before"             │
└─────────────────────────────────────────┘
              ↓
    🗄️ Database Lookup
              ↓
         ❌ NOT FOUND
              ↓
    🔍 Validate Query
              ↓
         ✅ VALID
              ↓
    🤖 Call OpenAI API
              ↓
    💾 Save to Database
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
- Database-first approach eliminates redundant LLM calls
- Automatic caching of all LLM responses
- Smart validation prevents unnecessary API usage

### 🧠 Self-Learning System
- Every LLM response is cached automatically
- Future identical queries served instantly from database
- Continuously improving cost efficiency

### ⚡ Performance
- **Cached queries:** <1ms response time
- **New queries:** ~3s (LLM call)
- **Invalid queries:** ~10ms (early rejection)

### 🔍 Intelligent Routing
- 5-node LangGraph workflow
- State-based decision making
- Confidence scoring per source

### 📊 Observability
- Full LangSmith tracing integration
- Source tracking (DB vs LLM)
- Cost and performance metrics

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
- **SQLite** - Persistent cache storage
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

---

## 📈 Benefits Summary

| Benefit | Impact |
|---------|--------|
| 💰 **Cost Reduction** | Up to 90% savings on LLM costs |
| ⚡ **Speed Improvement** | 3000x faster for cached queries |
| 🧠 **Self-Learning** | Automatically improves over time |
| 🛡️ **Smart Validation** | Prevents invalid API calls |
| 📊 **Full Observability** | Track every decision & cost |

---

Built with ❤️ for cost-efficient AI systems.