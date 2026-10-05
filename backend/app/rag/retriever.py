from dataclasses import dataclass
from typing import List, Optional

from app.config import settings
from app.rag.embedder import get_embedding_service, BaseEmbeddingService
from app.rag.vector_store import get_vector_store, ChromaVectorStore


@dataclass
class RetrievedChunk:
    text: str
    doc_name: str
    document_id: int
    page_number: int
    chunk_index: int
    similarity_score: float
    token_count: int


class CourseScopedRetriever:
    def __init__(
        self,
        vector_store: Optional[ChromaVectorStore] = None,
        embedder: Optional[BaseEmbeddingService] = None,
    ):
        self.vector_store = vector_store or get_vector_store()
        self.embedder = embedder or get_embedding_service()

    def retrieve(
        self,
        query: str,
        course_id: int,
        top_k: Optional[int] = None,
        threshold: Optional[float] = None,
    ) -> List[RetrievedChunk]:
        k = top_k or settings.TOP_K
        th = threshold if threshold is not None else settings.SIMILARITY_THRESHOLD

        # 1. Embed student query
        query_embedding = self.embedder.embed_query(query)

        # 2. Query Vector DB filtered strictly by course_id
        raw_matches = self.vector_store.query(
            course_id=course_id,
            query_embedding=query_embedding,
            top_k=k,
        )

        retrieved: List[RetrievedChunk] = []
        for m in raw_matches:
            score = m["similarity_score"]
            # 3. Filter by similarity threshold
            if score >= th:
                meta = m["metadata"]
                retrieved.append(
                    RetrievedChunk(
                        text=m["text"],
                        doc_name=meta.get("doc_name", "Tài liệu môn học"),
                        document_id=meta.get("document_id", 0),
                        page_number=meta.get("page_number", 1),
                        chunk_index=meta.get("chunk_index", 0),
                        similarity_score=score,
                        token_count=meta.get("token_count", 0),
                    )
                )

        return retrieved
