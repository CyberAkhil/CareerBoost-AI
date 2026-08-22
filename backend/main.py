"""
CareerBoost AI — FastAPI Backend Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from db.vector_store import init_vector_store
from routers import resume, analysis, companies

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup."""
    print("[*] Starting CareerBoost AI Backend...")
    await init_vector_store()
    print("[OK] Vector store initialized.")
    yield
    print("[*] Shutting down CareerBoost AI Backend.")

app = FastAPI(
    title="CareerBoost AI",
    description="Intelligent placement assistant for B.Tech students",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("FRONTEND_URL", "http://localhost:5173"),
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(resume.router, prefix="/api/resume", tags=["Resume"])
app.include_router(analysis.router, prefix="/api", tags=["Analysis"])
app.include_router(companies.router, prefix="/api", tags=["Companies"])


@app.get("/")
async def root():
    return {"message": "CareerBoost AI Backend is running 🚀", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "ok"}
