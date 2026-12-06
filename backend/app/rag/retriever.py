import re
import numpy as np
from dataclasses import dataclass
from typing import List, Optional

from app.config import settings
from app.rag.embedder import (
    get_embedding_service,
    BaseEmbeddingService,
    LocalDeterministicEmbeddingService,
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


GENERIC_FRAMING_BIGRAMS = {
    "công thức", "cong thuc",
    "định nghĩa", "dinh nghia",
    "khái niệm", "khai niem",
    "vai trò", "vai tro",
    "nhiệm vụ", "nhiem vu",
    "đặc điểm", "dac diem",
    "nội dung", "noi dung",
    "phương pháp", "phuong phap",
    "nguyên lý", "nguyen ly",
    "tiêu chuẩn", "tieu chuan",
    "truyền thống", "truyen thong",
}


def compute_grounded_similarity(query: str, chunk_text: str, vector_score: float) -> float:
    """
    Hybrid Semantic + Lexical Grounding Scorer (accent-aware & accent-folded Vietnamese).
    Combines dense cosine vector similarity with BM25-style lexical token & bigram coverage
    to enforce strict anti-hallucination guardrail while supporting unaccented Vietnamese queries.
    """
    q_raw = [t for t in re.findall(r"\w+", query.lower()) if t not in STOPWORDS]
    c_raw_list = [t for t in re.findall(r"\w+", chunk_text.lower()) if t not in STOPWORDS]
    c_raw = set(c_raw_list)

    q_folded = [t for t in re.findall(r"\w+", strip_vietnamese_accents(query)) if t not in STOPWORDS]
    c_folded_list = [t for t in re.findall(r"\w+", strip_vietnamese_accents(chunk_text)) if t not in STOPWORDS]
    c_folded = set(c_folded_list)

    if not q_folded or not c_folded:
        return 0.0

    # Compute exact accented coverage and accent-folded coverage independently on deduplicated query tokens
    q_raw_set = set(q_raw)
    q_folded_set = set(q_folded)
    raw_cov = (len(q_raw_set & c_raw) / len(q_raw_set)) if q_raw_set else 0.0
    folded_cov = len(q_folded_set & c_folded) / len(q_folded_set)

    # Only fall back to accent-folded matching when the query itself lacks Vietnamese diacritics
    is_unaccented_query = strip_vietnamese_accents(query) == query.lower()
    if is_unaccented_query:
        active_cov = folded_cov * 0.95
        q_bgs = [q_folded[i] + " " + q_folded[i + 1] for i in range(len(q_folded) - 1)]
        c_bgs = {c_folded_list[i] + " " + c_folded_list[i + 1] for i in range(len(c_folded_list) - 1)}
    else:
        active_cov = raw_cov
        q_bgs = [q_raw[i] + " " + q_raw[i + 1] for i in range(len(q_raw) - 1)]
        c_bgs = {c_raw_list[i] + " " + c_raw_list[i + 1] for i in range(len(c_raw_list) - 1)}

    bg_matches = sum(1 for bg in q_bgs if bg in c_bgs)
    domain_bg_matches = sum(1 for bg in q_bgs if bg in c_bgs and bg not in GENERIC_FRAMING_BIGRAMS)

    is_grounded = (
        domain_bg_matches >= 1
        and active_cov >= 0.35
        and (not is_unaccented_query or vector_score >= 0.22)
    ) or (active_cov >= 0.50)
    if not is_grounded:
        return round(vector_score * active_cov * 0.5, 4)

    # Hybrid calibrated academic RAG confidence scale [0.55, 0.97]
    lexical_bonus = min(0.08, 0.04 * bg_matches + 0.04 * active_cov)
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

        # 2. Over-fetch candidates for hybrid reranking strictly within course_id & selected_document_ids
        candidate_k = min(40, max(k * 6, 24))
        raw_matches = self.vector_store.query(
            course_id=course_id,
            query_embedding=query_embedding,
            top_k=candidate_k,
            selected_document_ids=selected_document_ids,
        )

        retrieved: List[RetrievedChunk] = []
        is_local_embedder = isinstance(self.embedder, LocalDeterministicEmbeddingService)
        for m in raw_matches:
            raw_score = m["similarity_score"]
            if is_local_embedder:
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
                        doc_name=str(meta.get("doc_name", "Tài liệu môn học")),
                        document_id=int(meta.get("document_id", 0) or 0),
                        page_number=int(meta.get("page_number", 1) or 1),
                        chunk_index=int(meta.get("chunk_index", 0) or 0),
                        similarity_score=score,
                        token_count=int(meta.get("token_count", 0) or 0),
                    )
                )

        # 3. Sort by hybrid grounded similarity descending and return Top-K
        retrieved.sort(key=lambda c: c.similarity_score, reverse=True)
        return retrieved[:k]
