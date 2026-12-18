from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


class RAGConfigResponse(BaseModel):
    cosine_threshold: float
    top_k: int
    chunk_size: int
    chunk_overlap: int
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class RAGConfigUpdate(BaseModel):
    cosine_threshold: Optional[float] = Field(None, ge=0.30, le=0.90)
    top_k: Optional[int] = Field(None, ge=1, le=10)
    chunk_size: Optional[int] = Field(None, ge=200, le=1200)
    chunk_overlap: Optional[int] = Field(None, ge=20, le=400)


class BenchmarkMetricItem(BaseModel):
    question_id: str
    question_text: str
    expected_doc: str
    expected_page: int
    retrieved_docs: List[str]
    retrieved_pages: List[int]
    cited_docs: List[str] = []
    cited_pages: List[int] = []
    top_similarity_score: float = 0.0
    raw_top_similarity_score: float = 0.0
    recall_hit: bool
    citation_accuracy: bool
    is_unanswerable: bool
    correctly_flagged_unanswerable: bool
    guardrail_triggered: bool = False
    guardrail_outcome: str = "grounded_answer"
    trap_category: Optional[str] = None
    latency_ms: float
    answer_preview: str


class EvaluationSummaryReport(BaseModel):
    course_id: Optional[int] = None
    course_code: Optional[str] = None
    course_title: Optional[str] = None
    dataset_name: str = "CMU-SE 450 Ground-Truth (58 câu)"
    evaluation_mode: str = "mock"
    indexed_documents_count: int = 0
    indexed_chunks_count: int = 0
    indexed_document_names: List[str] = []
    applied_top_k: int = 4
    applied_cosine_threshold: float = 0.50
    applied_chunk_size: int = 600
    dataset_compatible: bool = True
    missing_reference_docs: List[str] = []
    warning_message: Optional[str] = None
    total_questions: int
    answerable_questions: int = 0
    unanswerable_questions: int = 0
    out_of_domain_traps_total: int = 0
    out_of_domain_traps_blocked: int = 0
    near_domain_traps_total: int = 0
    near_domain_traps_blocked: int = 0
    guardrail_true_rejects: int = 0
    guardrail_false_answers: int = 0
    guardrail_false_refusals: int = 0
    ungrounded_citation_count: int = 0
    recall_at_k: float  # Percentage, e.g. 92.5%
    citation_accuracy: float  # Percentage, e.g. 95.0%
    hallucination_rate: float  # Percentage, e.g. 2.5%
    unanswerable_detection_rate: float  # Percentage, e.g. 100.0%
    false_refusal_rate: float = 0.0
    guardrail_precision: float = 100.0
    guardrail_f1_score: float = 100.0
    avg_in_scope_similarity: float = 0.0
    min_in_scope_similarity: float = 0.0
    max_in_scope_similarity: float = 0.0
    avg_trap_similarity: float = 0.0
    max_trap_similarity: float = 0.0
    cosine_safety_margin: float = 0.0
    mean_latency_ms: float
    median_latency_ms: float
    p95_latency_ms: float
    details: Optional[List[BenchmarkMetricItem]] = []
