# backend/api/routes/ingestion.py
from fastapi import APIRouter, UploadFile
from pydantic import BaseModel
from ..services.schema_discovery import SchemaDiscovery
from ..services.document_processor import DocumentProcessor
import os

router = APIRouter()
doc_processor = DocumentProcessor()
schemas = {}

# Accept JSON for connection string
class DBConnectRequest(BaseModel):
    connection_string: str

@router.post("/api/ingest/database")
async def connect_database(req: DBConnectRequest):
    connection_string = req.connection_string
    schema = SchemaDiscovery().analyze_database(connection_string)
    schemas["current"] = schema
    return schema

@router.post("/api/ingest/documents")
async def upload_documents(files: list[UploadFile]):
    paths = []
    for f in files:
        # Save files in a temp folder in backend
        path = os.path.join("tmp", f.filename)
        os.makedirs("tmp", exist_ok=True)
        with open(path, "wb") as out:
            out.write(await f.read())
        paths.append(path)

    if not paths:
        return {"status": "failed", "message": "No files uploaded"}

    doc_processor.process_documents(paths)
    return {"status": "ok", "files": len(paths)}

@router.get("/api/ingest/status")
async def get_status():
    return {"status": "done", "docs": len(doc_processor.doc_store)}
