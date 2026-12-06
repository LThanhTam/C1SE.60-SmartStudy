from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, DateTime
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class RAGConfig(Base):
    __tablename__ = "rag_configs"

    id = Column(Integer, primary_key=True, default=1)
    cosine_threshold = Column(Float, default=0.50, nullable=False)
    top_k = Column(Integer, default=4, nullable=False)
    chunk_size = Column(Integer, default=600, nullable=False)
    chunk_overlap = Column(Integer, default=100, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
