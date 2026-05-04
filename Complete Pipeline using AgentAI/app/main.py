"""
AgentOps Monitor — FastAPI entrypoint
"""
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.memory.store import init_db

load_dotenv(override=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize DB on startup."""
    await init_db()
    yield


app = FastAPI(
    title="Multi-Agent Code Analyser",
    description="Multi-agent pipeline for code analysis and documentation",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(router, prefix="/api")

# Serve frontend UI
ui_dir = os.path.join(os.path.dirname(__file__), "..", "ui")
app.mount("/", StaticFiles(directory=ui_dir, html=True), name="ui")
