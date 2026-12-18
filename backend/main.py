"""FastAPI application entry point for AI Agronomist."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import (
    APP_DESCRIPTION,
    APP_TITLE,
    APP_VERSION,
    CORS_ORIGINS,
)
from backend.routers import chat, health, metadata


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan hook; RAG models remain lazily initialized until first use."""
    yield


app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(metadata.router, prefix="/api")
app.include_router(chat.router, prefix="/api")


@app.get("/")
async def root() -> dict:
    """Root info endpoint."""
    return {
        "service": APP_TITLE,
        "version": APP_VERSION,
        "docs": "/docs",
        "health": "/api/health",
    }
