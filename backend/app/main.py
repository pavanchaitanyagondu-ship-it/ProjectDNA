"""ProjectDNA backend entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.db import init_db
from app.routes.routes import router

from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(_app):
    init_db()
    # Print which local Ollama models will be used (auto-detection), or a
    # clear message if Ollama/models are missing. Never blocks startup.
    try:
        from app.services import ollama_service
        ollama_service.resolve(force_refresh=True)
    except Exception:  # noqa: BLE001
        pass
    yield


app = FastAPI(lifespan=lifespan, title="ProjectDNA – Agentic AI-Powered Research Intelligence Platform",
              version="1.0.0",
              description="Mid Review 1: LangGraph multi-agent research intelligence, local Ollama models.")
app.add_middleware(CORSMiddleware,
                   allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
                   allow_methods=["*"], allow_headers=["*"])
app.include_router(router)




@app.get("/")
def root():
    return {"name": "ProjectDNA API", "docs": "/docs", "health": "/api/health"}
