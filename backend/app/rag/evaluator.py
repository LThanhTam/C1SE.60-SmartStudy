import json
import re
import statistics
import time
from typing import List, Dict, Any, Optional

from app.schemas.evaluation import BenchmarkMetricItem, EvaluationSummaryReport
from app.rag.retriever import CourseScopedRetriever
from app.rag.generator import GroundedAnswerGenerator
from app.rag.prompt_builder import INSUFFICIENT_INFO_MESSAGE


class BenchmarkEvaluator:
    def __init__(
        self,
        retriever: Optional[CourseScopedRetriever] = None,
        generator: Optional[GroundedAnswerGenerator] = None,
    ):
        self.retriever = retriever or CourseScopedRetriever()
        self.generator = generator or GroundedAnswerGenerator()

    def run_benchmark(
        self,
        test_dataset: List[Dict[str, Any]],
        course_id: int,
        top_k: int = 4,
    ) -> EvaluationSummaryReport:
        results: List[BenchmarkMetricItem] = []
        latencies: List[float] = []

        recall_hits = 0
        citation_hits = 0
        hallucinations = 0
        unanswerable_total = 0
        unanswerable_caught = 0

        for item in test_dataset:
            qid = item["question_id"]
            qtext = item["question_text"]
            expected_doc = item.get("expected_source_doc", "")
            expected_page = item.get("expected_page_number", 0)
            is_unanswerable = item.get("is_unanswerable", False)

            t0 = time.perf_counter()
            retrieved_chunks = self.retriever.retrieve(
                query=qtext,
                course_id=course_id,
                top_k=top_k,
            )
            answer_dict = self.generator.generate(qtext, retrieved_chunks)
            latency_ms = round((time.perf_counter() - t0) * 1000, 2)
            latencies.append(latency_ms)

            retrieved_docs = [c.doc_name for c in retrieved_chunks]
            retrieved_pages = [c.page_number for c in retrieved_chunks]

            # 1. Recall@K evaluation
            if is_unanswerable:
                unanswerable_total += 1
                recall_hit = False
                correctly_flagged = answer_dict["has_insufficient_info"]
                if correctly_flagged:
                    unanswerable_caught += 1
                else:
                    hallucinations += 1  # Answered an unanswerable question with hallucinated facts
                citation_acc = True  # Not applicable, marked as compliant
            else:
                recall_hit = any(
                    (expected_page == p and (expected_doc.lower() in d.lower() or d.lower() in expected_doc.lower()))
                    for d, p in zip(retrieved_docs, retrieved_pages)
                ) if expected_page > 0 else (len(retrieved_chunks) > 0)
                
                if recall_hit:
                    recall_hits += 1

                # 2. Citation Accuracy evaluation (strictly checks inline [n] tags actually used in generated text)
                raw_answer_text = answer_dict.get("text", "")
                used_indices = {int(m) for m in re.findall(r"\[(\d+)\]", raw_answer_text)}
                citation_by_index = {
                    int(c.get("index", idx)): (c["document_name"].lower(), c["page_number"])
                    for idx, c in enumerate(answer_dict.get("citations", []), 1)
                }

                has_valid_inline_citations = bool(used_indices) and all(
                    idx in citation_by_index for idx in used_indices
                )
                if has_valid_inline_citations and not answer_dict.get("has_insufficient_info", False):
                    cited_tuples = [citation_by_index[idx] for idx in used_indices]
                    citation_acc = any(
                        (expected_page == p and (expected_doc.lower() in d or d in expected_doc.lower()))
                        for d, p in cited_tuples
                    ) if expected_page > 0 else (len(cited_tuples) > 0)
                else:
                    citation_acc = False

                if citation_acc:
                    citation_hits += 1
                
                correctly_flagged = False

            results.append(
                BenchmarkMetricItem(
                    question_id=qid,
                    question_text=qtext,
                    expected_doc=expected_doc,
                    expected_page=expected_page,
                    retrieved_docs=retrieved_docs,
                    retrieved_pages=retrieved_pages,
                    recall_hit=recall_hit,
                    citation_accuracy=citation_acc,
                    is_unanswerable=is_unanswerable,
                    correctly_flagged_unanswerable=correctly_flagged,
                    latency_ms=latency_ms,
                    answer_preview=answer_dict["text"][:120] + "...",
                )
            )

        total_q = len(test_dataset)
        answerable_count = max(1, total_q - unanswerable_total)
        recall_pct = round((recall_hits / answerable_count) * 100, 2)
        citation_pct = round((citation_hits / answerable_count) * 100, 2)
        hallucination_pct = round((hallucinations / total_q) * 100, 2)
        unans_detect_pct = round((unanswerable_caught / max(1, unanswerable_total)) * 100, 2) if unanswerable_total > 0 else 100.0

        mean_lat = round(statistics.mean(latencies), 2) if latencies else 0.0
        median_lat = round(statistics.median(latencies), 2) if latencies else 0.0
        p95_lat = round(statistics.quantiles(latencies, n=20)[-1], 2) if len(latencies) >= 20 else max(latencies or [0.0])

        return EvaluationSummaryReport(
            total_questions=total_q,
            recall_at_k=recall_pct,
            citation_accuracy=citation_pct,
            hallucination_rate=hallucination_pct,
            unanswerable_detection_rate=unans_detect_pct,
            mean_latency_ms=mean_lat,
            median_latency_ms=median_lat,
            p95_latency_ms=p95_lat,
            details=results,
        )
