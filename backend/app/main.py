from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.schemas import HealthStatus
from app.ollama import ollama
from app.rag import rag_store

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting AI Nutrition & Fitness Assistant...")
    count = rag_store.ingest()
    logger.info(f"RAG: {count} documents ready in ChromaDB")
    reachable = await ollama.is_reachable()
    if reachable:
        logger.info(f"✅  Ollama ready — model '{settings.ollama_model}'")
    else:
        logger.warning(
            f"⚠️   Ollama not reachable. Run: OLLAMA_ORIGINS='*' ollama serve"
        )
    yield
    logger.info("Shutting down...")


app = FastAPI(title=settings.app_title, version=settings.app_version, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.generate import router as generate_router
from app.evaluation import router as eval_router

app.include_router(generate_router)
app.include_router(eval_router)


@app.get("/health", response_model=HealthStatus, tags=["Health"])
async def health_check():
    reachable = await ollama.is_reachable()
    models = await ollama.list_models()
    return HealthStatus(
        status="ok" if reachable else "degraded",
        version=settings.app_version,
        ollama_reachable=reachable,
        ollama_model=settings.ollama_model,
        message=(
            f"Model '{settings.ollama_model}' ready. RAG: {rag_store.count()} docs loaded."
            if reachable
            else f"Ollama unreachable. Available: {models or ['(none)']}. RAG: {rag_store.count()} docs loaded."
        ),
    )


@app.get("/health/ping", tags=["Health"])
async def ping():
    return {"ping": "pong", "version": settings.app_version}


@app.get("/", tags=["Root"])
async def root():
    return {
        "name": settings.app_title,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
        "rag_docs": rag_store.count(),
        "endpoints": ["/api/generate", "/api/generate/stream", "/api/evaluate"],
    }
