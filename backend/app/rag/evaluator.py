import inspect
import os
import re
import statistics
import time
from typing import List, Dict, Any, Optional, Tuple

from app.schemas.evaluation import BenchmarkMetricItem, EvaluationSummaryReport
from app.rag.retriever import CourseScopedRetriever
from app.rag.generator import GroundedAnswerGenerator


def normalize_doc_name(name: str) -> str:
    """
    Normalize a PDF document name for reliable comparison:
    - Strip POSIX/Windows directory paths
    - Strip leading 8-32 char hex UUID prefix (e.g. '0265a5e5_File.pdf' -> 'File.pdf')
    - Lowercase and collapse whitespace
    """
    if not name:
        return ""
    base = os.path.basename(str(name).replace("\\", "/")).strip()
    base = re.sub(r"^[0-9a-fA-F]{8,32}_+", "", base)
    return re.sub(r"\s+", " ", base.lower()).strip()


def normalize_page(val: Any) -> int:
    try:
        return int(val)
    except (TypeError, ValueError):
        return 0


def docs_match(expected_doc: str, actual_doc: str, alias_doc: Optional[str] = None) -> bool:
    def _pair_matches(a: str, b: str) -> bool:
        na = normalize_doc_name(a)
        nb = normalize_doc_name(b)
        if not na or not nb:
            return False
        if na == nb:
            return True
        sa = na[:-4] if na.endswith(".pdf") else na
        sb = nb[:-4] if nb.endswith(".pdf") else nb
        if sa == sb:
            return True
        return len(sa) >= 3 and len(sb) >= 3 and (sa in sb or sb in sa)

    if _pair_matches(expected_doc, actual_doc):
        return True
    if alias_doc and _pair_matches(alias_doc, actual_doc):
        return True
    return False


class BenchmarkEvaluator:
    def __init__(
        self,
        retriever: Optional[CourseScopedRetriever] = None,
        generator: Optional[GroundedAnswerGenerator] = None,
    ):
        self.retriever = retriever or CourseScopedRetriever()
        self.generator = generator or GroundedAnswerGenerator()

    def _retrieve_chunks(
        self,
        query: str,
        course_id: int,
        top_k: int,
        threshold: Optional[float],
        selected_document_ids: Optional[List[int]],
    ):
        sig = inspect.signature(self.retriever.retrieve)
        kwargs: Dict[str, Any] = {
            "query": query,
            "course_id": course_id,
            "top_k": top_k,
        }
        if "threshold" in sig.parameters and threshold is not None:
            kwargs["threshold"] = threshold
        if "selected_document_ids" in sig.parameters and selected_document_ids is not None:
            kwargs["selected_document_ids"] = selected_document_ids
        return self.retriever.retrieve(**kwargs)

    def run_benchmark(
        self,
        test_dataset: List[Dict[str, Any]],
        course_id: int,
        top_k: int = 4,
        threshold: Optional[float] = None,
        selected_document_ids: Optional[List[int]] = None,
        doc_alias_map: Optional[Dict[str, str]] = None,
    ) -> EvaluationSummaryReport:
        results: List[BenchmarkMetricItem] = []
        latencies: List[float] = []

        recall_hits = 0
        citation_hits = 0
        hallucinations = 0
        unanswerable_total = 0
        unanswerable_caught = 0

        alias_lookup = {
            normalize_doc_name(k): v
            for k, v in (doc_alias_map or {}).items()
            if k and v
        }

        for item in test_dataset:
            qid = item["question_id"]
            qtext = item["question_text"]
            expected_doc = str(item.get("expected_source_doc", "") or "")
            expected_page = normalize_page(item.get("expected_page_number", 0))
            is_unanswerable = bool(item.get("is_unanswerable", False))
            alias_doc = alias_lookup.get(normalize_doc_name(expected_doc))

            t0 = time.perf_counter()
            retrieved_chunks = self._retrieve_chunks(
                query=qtext,
                course_id=course_id,
                top_k=top_k,
                threshold=threshold,
                selected_document_ids=selected_document_ids,
            )
            answer_dict = self.generator.generate(qtext, retrieved_chunks)
            latency_ms = round((time.perf_counter() - t0) * 1000, 2)
            latencies.append(latency_ms)

            retrieved_docs = [str(c.doc_name) for c in retrieved_chunks]
            retrieved_pages = [normalize_page(c.page_number) for c in retrieved_chunks]
            top_sim = round(
                max((float(getattr(c, "similarity_score", 0.0) or 0.0) for c in retrieved_chunks), default=0.0),
                4,
            )
            cited_docs: List[str] = []
            cited_pages: List[int] = []

            # 1. Recall@K evaluation
            if is_unanswerable:
                unanswerable_total += 1
                recall_hit = False
                correctly_flagged = bool(answer_dict.get("has_insufficient_info"))
                if correctly_flagged:
                    unanswerable_caught += 1
                else:
                    hallucinations += 1  # Answered an unanswerable question with hallucinated facts
                citation_acc = True  # Not applicable, marked as compliant
            else:
                if expected_page > 0:
                    recall_hit = any(
                        (normalize_page(p) == expected_page and (
                            not expected_doc or docs_match(expected_doc, d, alias_doc=alias_doc)
                        ))
                        for d, p in zip(retrieved_docs, retrieved_pages)
                    )
                elif expected_doc:
                    recall_hit = any(
                        docs_match(expected_doc, d, alias_doc=alias_doc)
                        for d in retrieved_docs
                    )
                else:
                    recall_hit = len(retrieved_chunks) > 0

                if recall_hit:
                    recall_hits += 1

                # 2. Citation Accuracy evaluation (checks inline [n] or [Doc - Trang X] citations)
                raw_answer_text = answer_dict.get("text", "") or ""
                used_indices = [int(m) for m in re.findall(r"\[(\d+)\]", raw_answer_text)]
                unique_used_indices = list(dict.fromkeys(used_indices))
                citation_by_index: Dict[int, Tuple[str, int]] = {
                    int(c.get("index", idx)): (
                        str(c.get("document_name", "") or ""),
                        normalize_page(c.get("page_number", 0)),
                    )
                    for idx, c in enumerate(answer_dict.get("citations", []), 1)
                }

                cited_tuples: List[Tuple[str, int]] = []
                if unique_used_indices:
                    has_valid_inline = all(idx in citation_by_index for idx in unique_used_indices)
                    if has_valid_inline:
                        cited_tuples = [citation_by_index[idx] for idx in unique_used_indices]
                else:
                    named_matches = re.findall(
                        r"\[([^\[\]\n]+?)\s*[-–,]\s*[Tt]rang\s*(\d+)\]",
                        raw_answer_text,
                    )
                    if named_matches:
                        cited_tuples = [
                            (d_raw.strip(), normalize_page(p_raw))
                            for d_raw, p_raw in named_matches
                        ]

                cited_docs = [d for d, _ in cited_tuples]
                cited_pages = [p for _, p in cited_tuples]

                if cited_tuples and not answer_dict.get("has_insufficient_info", False):
                    if expected_page > 0:
                        citation_acc = any(
                            (normalize_page(p) == expected_page and (
                                not expected_doc or docs_match(expected_doc, d, alias_doc=alias_doc)
                            ))
                            for d, p in cited_tuples
                        )
                    elif expected_doc:
                        citation_acc = any(
                            docs_match(expected_doc, d, alias_doc=alias_doc)
                            for d, _ in cited_tuples
                        )
                    else:
                        citation_acc = True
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
                    cited_docs=cited_docs,
                    cited_pages=cited_pages,
                    top_similarity_score=top_sim,
                    recall_hit=recall_hit,
                    citation_accuracy=citation_acc,
                    is_unanswerable=is_unanswerable,
                    correctly_flagged_unanswerable=correctly_flagged,
                    latency_ms=latency_ms,
                    answer_preview=(answer_dict.get("text", "") or "")[:120] + "...",
                )
            )

        total_q = len(test_dataset)
        answerable_count = max(1, total_q - unanswerable_total)
        recall_pct = round((recall_hits / answerable_count) * 100, 2)
        citation_pct = round((citation_hits / answerable_count) * 100, 2)
        hallucination_pct = round((hallucinations / max(1, total_q)) * 100, 2)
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
