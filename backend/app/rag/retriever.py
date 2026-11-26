import re
import numpy as np
from dataclasses import dataclass
from typing import List, Optional

from app.config import settings
from app.rag.embedder import (
    get_embedding_service,
    BaseEmbeddingService,
    STOPWORDS,
    strip_vietnamese_accents,
)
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
    Hybrid Semantic + Lexical Grounding Scorer (accent-aware & accent-folded Vietnamese).
    Combines dense cosine vector similarity with BM25-style lexical token & bigram coverage
    to enforce strict anti-hallucination guardrail while supporting unaccented Vietnamese queries.
    """
    q_raw = [t for t in re.findall(r"\w+", query.lower()) if t not in STOPWORDS]
    c_raw = set(t for t in re.findall(r"\w+", chunk_text.lower()) if t not in STOPWORDS)

    q_folded = [t for t in re.findall(r"\w+", strip_vietnamese_accents(query)) if t not in STOPWORDS]
    c_folded = set(t for t in re.findall(r"\w+", strip_vietnamese_accents(chunk_text)) if t not in STOPWORDS)

    if not q_folded or not c_folded:
        return 0.0

    # Compute both exact and accent-folded coverage
    raw_cov = (len([t for t in q_raw if t in c_raw]) / len(set(q_raw))) if q_raw else 0.0
    folded_cov = len([t for t in q_folded if t in c_folded]) / len(set(q_folded))
    coverage = max(raw_cov, folded_cov * 0.95)

    # Bigram phrase matching (accent-folded)
    q_bgs = [q_folded[i] + " " + q_folded[i + 1] for i in range(len(q_folded) - 1)]
    c_folded_text = strip_vietnamese_accents(chunk_text)
    bg_matches = sum(1 for bg in q_bgs if bg in c_folded_text)

    is_grounded = (bg_matches >= 1 and coverage >= 0.30) or (coverage >= 0.50)
    if not is_grounded:
        return round(vector_score * coverage * 0.5, 4)

    # Hybrid calibrated academic RAG confidence scale [0.55, 0.97]
    lexical_bonus = min(0.08, 0.04 * bg_matches + 0.04 * coverage)
    cal = 0.55 + max(0.0, vector_score - 0.18) * (0.38 / 0.50) + lexical_bonus
    return round(min(0.97, cal), 4)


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
        if selected_document_ids is not None and len(selected_document_ids) == 0:
            return []

        k = top_k or settings.TOP_K
        th = threshold if threshold is not None else settings.SIMILARITY_THRESHOLD

        # 1. Embed query
        query_embedding = self.embedder.embed_query(query)

        # 2. Over-fetch candidates (2x top_k) for hybrid reranking strictly within course_id & selected_document_ids
        candidate_k = min(20, max(k * 2, 6))
        raw_matches = self.vector_store.query(
            course_id=course_id,
            query_embedding=query_embedding,
            top_k=candidate_k,
            selected_document_ids=selected_document_ids,
        )

        retrieved: List[RetrievedChunk] = []
        for m in raw_matches:
            raw_score = m["similarity_score"]
            sentences = [s.strip() for s in re.split(r"[\n\.\?\!]+", m["text"]) if len(s.strip()) > 20]
            if sentences:
                s_scores = [float(np.dot(query_embedding, self.embedder.embed_query(s))) for s in sentences]
                raw_score = max(raw_score, max(s_scores))

            score = compute_grounded_similarity(query, m["text"], raw_score)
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

        # 3. Sort by hybrid grounded similarity descending and return Top-K
        retrieved.sort(key=lambda c: c.similarity_score, reverse=True)
        return retrieved[:k]
