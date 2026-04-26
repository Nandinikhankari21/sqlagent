"""
FastAPI wrapper for the SQL Agent LangGraph
"""
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
from graph.graph import build_graph

load_dotenv()

# Initialize FastAPI app
api = FastAPI(
    title="SQL Agent API",
    description="Natural Language to SQL Query API using LangGraph",
    version="1.0.0"
)

# Initialize the graph once
app_graph = None


@api.on_event("startup")
async def startup():
    """Initialize the graph on startup"""
    global app_graph
    app_graph = build_graph()


class QueryRequest(BaseModel):
    """Request model for SQL queries"""
    user_query: str
    session_id: str


class QueryResponse(BaseModel):
    """Response model for SQL queries"""
    generated_sql: str
    query_result: list | None
    execution_error: str | None


@api.post("/query", response_model=QueryResponse)
async def execute_query(request: QueryRequest):
    """
    Execute a natural language query and return SQL + results
    
    Args:
        request: QueryRequest containing the user's natural language query
        
    Returns:
        QueryResponse with generated SQL, results, and any errors
    """
    if not app_graph:
        raise HTTPException(status_code=500, detail="Graph not initialized")
    
    if not request.user_query or not request.user_query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        result = app_graph.invoke({
            "user_query": request.user_query,
            "generated_sql": None,
            "query_result": None,
            "execution_error": None,
        })
        
        return QueryResponse(
            generated_sql=result.get("generated_sql", ""),
            query_result=result.get("query_result"),
            execution_error=result.get("execution_error"),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@api.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "SQL Agent API"
    }


@api.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "SQL Agent API",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(api, host="0.0.0.0", port=8000)
