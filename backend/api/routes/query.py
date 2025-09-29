# backend/api/routes/query.py
# handles query processing

from fastapi import APIRouter
from pydantic import BaseModel
from ..services.query_engine import QueryEngine

router = APIRouter()
engines = {}

# ✅ Define request body model for queries
class QueryRequest(BaseModel):
    query: str
    connection_string: str

@router.post("/api/query")
async def process_query(req: QueryRequest):
    if req.connection_string not in engines:
        engines[req.connection_string] = QueryEngine(req.connection_string)
    engine = engines[req.connection_string]
    return engine.process_query(req.query)

@router.get("/api/query/history")
async def get_history():
    return {"history": ["SELECT * FROM employees", "show me python devs"]}
