import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from agent import CountryCapitalAgent

# Load environment variables from .env file
load_dotenv()

# LangSmith tracing setup
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "country-capital-agent"

app = FastAPI(title="Country Capital AI Agent")
agent = CountryCapitalAgent()

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    query: str
    answer: str
    source: str  # "db" | "llm" | "none"
    confidence: float  # 0.0-1.0

@app.post("/v1/query", response_model=QueryResponse)
async def process_query(request: QueryRequest) -> QueryResponse:
    """Process user query through the AI agent"""
    result = agent.process_query(request.query)
    return QueryResponse(**result)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
