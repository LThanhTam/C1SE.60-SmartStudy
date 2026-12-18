import os
import tempfile
import time
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import engine, Base, SessionLocal, get_db
from app.api.v1.api import api_router
from app.initial_data import init_db
from app.rag.generator import LLMServiceError
from app.rag.vector_store import get_vector_store
from app.services.rag_config_service import RAGConfigService


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.validate_runtime_security()
    # Startup: ensure tables exist and seed default roles/admin
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        init_db(db)
    finally:
        db.close()
    yield
    # Shutdown logic (if any)


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API with RBAC & RAG Orchestration for SmartStudy AI",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Configure CORS (supports Vite dev server + SSE Streaming + File Download headers)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list({
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        *settings.cors_origins,
    }),
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=[
        "Content-Disposition",
        "Content-Type",
        "Cache-Control",
        "Accept-Ranges",
        "Content-Range",
        "X-Total-Pages",
    ],
)

# Include v1 router
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.exception_handler(LLMServiceError)
async def llm_service_exception_handler(request: Request, exc: LLMServiceError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message, "error_code": exc.error_code},
    )


@app.middleware("http")
async def add_security_and_timing_headers(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
    response.headers["X-Process-Time-Ms"] = str(elapsed_ms)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "app": settings.PROJECT_NAME,
        "version": "1.0.0"
    }


@app.get(f"{settings.API_V1_STR}/health", tags=["Health"])
def detailed_health_check(db: Session = Depends(get_db)):
    components = {}
    all_ok = True

    # 1. Database check (PostgreSQL / SQLite)
    try:
        db.execute(text("SELECT 1"))
        components["database"] = {
            "status": "ok",
            "dialect": db.get_bind().dialect.name,
        }
    except Exception as exc:
        all_ok = False
        components["database"] = {"status": "error", "detail": str(exc)}

    # 2. Vector store check (ChromaDB)
    try:
        components["chromadb"] = get_vector_store().health_check()
    except Exception as exc:
        all_ok = False
        components["chromadb"] = {"status": "error", "detail": str(exc)}

    # 3. Upload storage check
    try:
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=settings.UPLOAD_DIR, prefix=".health_", delete=True):
            pass
        components["storage"] = {
            "status": "ok",
            "upload_dir": os.path.abspath(settings.UPLOAD_DIR),
        }
    except Exception as exc:
        all_ok = False
        components["storage"] = {"status": "error", "detail": str(exc)}

    # 4. Persisted RAG config (Single Source of Truth)
    rag_summary = {}
    try:
        cfg = RAGConfigService.get_config(db)
        rag_summary = {
            "cosine_threshold": float(cfg.cosine_threshold),
            "top_k": int(cfg.top_k),
            "chunk_size": int(cfg.chunk_size),
            "chunk_overlap": int(cfg.chunk_overlap),
            "llm_provider": settings.LLM_PROVIDER,
            "embedding_provider": settings.EMBEDDING_PROVIDER,
        }
    except Exception as exc:
        rag_summary = {"error": str(exc)}

    payload = {
        "status": "healthy" if all_ok else "degraded",
        "app": settings.PROJECT_NAME,
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "components": components,
        "rag_config": rag_summary,
    }
    return JSONResponse(status_code=200 if all_ok else 503, content=payload)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
