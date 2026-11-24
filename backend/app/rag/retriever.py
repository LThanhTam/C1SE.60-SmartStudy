import re
import numpy as np
from dataclasses import dataclass
from typing import List, Optional

from app.config import settings
from app.rag.embedder import get_embedding_service, BaseEmbeddingService, STOPWORDS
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


def compute_grounded_similarity(query: str, chunk_text: str, vector_score: float) -> float:
    """
    Computes mathematical semantic and lexical grounding between query and candidate chunk.
    Enforces strict anti-hallucination guardrail without hardcoded keywords.
    """
    q_tokens = [t for t in re.findall(r"\w+", query.lower()) if t not in STOPWORDS]
    c_tokens = set([t for t in re.findall(r"\w+", chunk_text.lower()) if t not in STOPWORDS])
    if not q_tokens or not c_tokens:
        return 0.0

    matched = [t for t in q_tokens if t in c_tokens]
    coverage = len(matched) / len(set(q_tokens))

    q_bgs = [q_tokens[i] + " " + q_tokens[i+1] for i in range(len(q_tokens)-1)]
    c_text_lower = chunk_text.lower()
    bg_matches = sum(1 for bg in q_bgs if bg in c_text_lower)

    is_grounded = (bg_matches >= 1 and coverage >= 0.30) or (coverage >= 0.50)
    if not is_grounded:
        return round(vector_score * coverage * 0.5, 4)

    # Calibrate into academic RAG confidence scale [0.55, 0.96]
    cal = 0.55 + max(0.0, vector_score - 0.20) * (0.40 / 0.50)
    return round(min(0.96, cal), 4)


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
        selected_document_ids: Optional[List[int]] = None,
    ) -> List[RetrievedChunk]:
        # If user explicitly selected 0 documents, return empty immediately
        if selected_document_ids is not None and len(selected_document_ids) == 0:
            return []

        k = top_k or settings.TOP_K
        th = threshold if threshold is not None else settings.SIMILARITY_THRESHOLD

        # 1. Embed student query
        query_embedding = self.embedder.embed_query(query)

        # 2. Query Vector DB filtered strictly by course_id and selected_document_ids
        raw_matches = self.vector_store.query(
            course_id=course_id,
            query_embedding=query_embedding,
            top_k=k,
            selected_document_ids=selected_document_ids,
        )

        retrieved: List[RetrievedChunk] = []
        for m in raw_matches:
            raw_score = m["similarity_score"]
            # Refine similarity score using sentence/clause-level maximum cosine (min 20 chars)
            sentences = [s.strip() for s in re.split(r"[\n\.\?\!]+", m["text"]) if len(s.strip()) > 20]
            if sentences:
                s_scores = [float(np.dot(query_embedding, self.embedder.embed_query(s))) for s in sentences]
                raw_score = max(raw_score, max(s_scores))

            score = compute_grounded_similarity(query, m["text"], raw_score)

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
