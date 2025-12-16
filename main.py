"""
FastAPI - NLP to MongoDB Query API
Uses Gemini LLM for intelligent query parsing.
READ-ONLY ACCESS ONLY.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from llm_parser import parse_query, get_supported_queries
from db_service import get_db_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    db = get_db_service()
    if db.connect():
        print("✅ Connected to MongoDB")
    else:
        print("⚠️ MongoDB connection failed")
    yield
    db.disconnect()


app = FastAPI(
    title="NLP to MongoDB Query API",
    description="Ask questions in natural language, powered by Gemini LLM.",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "LLM to MongoDB Query API", "docs": "/docs", "ask": "/ask?q=your question"}


@app.get("/ask")
async def ask(q: str = Query(..., description="Your question"), limit: int = 20):
    """Ask a question in natural language."""
    db = get_db_service()
    
    if not db.is_connected():
        raise HTTPException(503, "Database not connected")
    
    try:
        collection, query = parse_query(q)
        results = db.find(collection, query, limit=limit)
        count = db.count(collection, query)
        
        return {
            "question": q,
            "collection": collection,
            "query": query,
            "results": results,
            "count": count
        }
    except Exception as e:
        raise HTTPException(500, str(e))


@app.get("/examples")
async def examples():
    """Get example questions."""
    return get_supported_queries()


@app.get("/health")
async def health():
    """Health check."""
    db = get_db_service()
    return {"status": "ok" if db.is_connected() else "error"}
