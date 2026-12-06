from fastapi import APIRouter
from app.api.v1.endpoints import auth, admin, courses, documents, rag_chat, quizzes, evaluation, users

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["User Profile"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin Portal"])
api_router.include_router(courses.router, prefix="/courses", tags=["Course Management"])
api_router.include_router(documents.router, tags=["Document Management & Ingestion"])
api_router.include_router(rag_chat.router, tags=["RAG Chat & Q&A"])
api_router.include_router(quizzes.router, tags=["Practice Quiz"])
api_router.include_router(evaluation.router, prefix="/evaluation", tags=["RAG Benchmark Evaluation"])
