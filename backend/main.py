# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import ingestion, query, schema

app = FastAPI()

# Enable CORS so frontend on localhost:3000 can call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # You can restrict to "http://localhost:3000"
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingestion.router)
app.include_router(query.router)
app.include_router(schema.router)

@app.get("/")
async def root():
    return {"msg": "NLP Query Engine running"}
