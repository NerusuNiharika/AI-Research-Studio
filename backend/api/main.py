import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.routes import router

# Database imports
from database.database import engine, Base
import models.user
import models.research

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Research Studio API",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://ai-research-studio-frontend.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routes
app.include_router(router)

# Create folders if they don't exist
os.makedirs("reports", exist_ok=True)
os.makedirs("presentations", exist_ok=True)

# Serve generated files
app.mount("/reports", StaticFiles(directory="reports"), name="reports")
app.mount("/presentations", StaticFiles(directory="presentations"), name="presentations")


@app.get("/")
def home():
    return {
        "message": "AI Research Studio Backend Running"
    }
@app.get("/test-embedding")
def test_embedding():
    from rag.embeddings import get_embeddings

    embeddings = get_embeddings()

    vector = embeddings.embed_query("Artificial Intelligence")

    return {
        "message": "EMBEDDING WORKING",
        "dimension": len(vector)
    }
