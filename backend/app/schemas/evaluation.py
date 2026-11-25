from typing import List, Optional
from pydantic import BaseModel


class BenchmarkMetricItem(BaseModel):
    question_id: str
    question_text: str
    expected_doc: str
    expected_page: int
    retrieved_docs: List[str]
    retrieved_pages: List[int]
    recall_hit: bool
    citation_accuracy: bool
    is_unanswerable: bool
    correctly_flagged_unanswerable: bool
    latency_ms: float
    answer_preview: str


class EvaluationSummaryReport(BaseModel):
    total_questions: int
    recall_at_k: float  # Percentage, e.g. 92.5%
    citation_accuracy: float  # Percentage, e.g. 95.0%
    hallucination_rate: float  # Percentage, e.g. 2.5%
    unanswerable_detection_rate: float  # Percentage, e.g. 100.0%
    mean_latency_ms: float
    median_latency_ms: float
    p95_latency_ms: float
    details: Optional[List[BenchmarkMetricItem]] = []
