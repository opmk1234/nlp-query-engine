from fastapi import APIRouter
from ..routes.ingestion import schemas

router = APIRouter()

@router.get("/api/schema")
async def get_schema():
    return schemas.get("current", {})
