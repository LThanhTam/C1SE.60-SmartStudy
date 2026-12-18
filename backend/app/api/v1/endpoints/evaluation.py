import hashlib
import json
import os
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.user import User
from app.models.course import Course
from app.models.document import Document, DocumentStatus
from app.schemas.evaluation import EvaluationSummaryReport
from app.rag.evaluator import BenchmarkEvaluator, docs_match, normalize_doc_name
from app.rag.generator import GroundedAnswerGenerator, GroundedMockLLMService
from app.services.rag_config_service import RAGConfigService
from app.core.rbac import require_role

router = APIRouter()


def _compute_file_sha256(path: Optional[str]) -> Optional[str]:
    if not path or not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _resolve_dataset_path(dataset_path: Optional[str]) -> str:
    data_root = os.path.realpath(os.path.abspath("data"))
    if not dataset_path:
        return os.path.realpath(os.path.join(data_root, "ground_truth_eval.json"))

    if "\x00" in dataset_path:
        raise HTTPException(
            status_code=400,
            detail="Đường dẫn dataset_path không hợp lệ: chỉ cho phép file .json bên trong thư mục data/.",
        )

    raw = dataset_path.strip()
    norm_rel = raw.replace("\\", "/")
    if os.path.isabs(raw) or norm_rel == "data" or norm_rel.startswith("data/"):
        candidate = os.path.abspath(raw)
    else:
        candidate = os.path.abspath(os.path.join(data_root, raw))

    resolved = os.path.realpath(candidate)
    try:
        in_data_dir = os.path.commonpath([data_root, resolved]) == data_root and resolved != data_root
    except ValueError:
        in_data_dir = False

    if not in_data_dir or not resolved.lower().endswith(".json"):
        raise HTTPException(
            status_code=400,
            detail="Đường dẫn dataset_path không hợp lệ: chỉ cho phép file .json bên trong thư mục data/.",
        )
    return resolved


@router.post("/run", response_model=EvaluationSummaryReport)
def run_benchmark_evaluation(
    course_id: int = Query(..., description="ID of the course with ingested materials"),
    dataset_path: Optional[str] = Query(None, description="Custom ground-truth JSON path"),
    top_k: Optional[int] = Query(None, ge=1, le=10),
    cosine_threshold: Optional[float] = Query(None, ge=0.0, le=1.0),
    llm_mode: str = Query(
        "extractive",
        pattern="^(extractive|live)$",
        description="Use 'extractive' for deterministic bulk benchmark without burning external RPM quota, or 'live' to call external LLM",
    ),
    db: Session = Depends(get_db),
    admin: User = Depends(require_role("admin")),
):
    """
    RAG Benchmark & Evaluation Runner (Admin only):
    Evaluates Recall@K, Citation Accuracy, Hallucination Rate,
    Unanswerable Question Detection, and Latencies on Ground-Truth test set,
    strictly scoped to the course's active INDEXED documents and persisted RAG config.
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

    rag_cfg = RAGConfigService.get_config(db)
    effective_top_k = top_k if top_k is not None else rag_cfg.top_k
    effective_threshold = cosine_threshold if cosine_threshold is not None else rag_cfg.cosine_threshold

    auto_course_datasets = {
        "CMU-SE 403": "ground_truth_eval_se403.json",
        "CMU-SE 433": "ground_truth_eval_se433.json",
    }
    resolved_auto_ds = None
    if not dataset_path:
        candidate_rel = auto_course_datasets.get((course.course_code or "").strip().upper())
        if candidate_rel:
            candidate_path = _resolve_dataset_path(candidate_rel)
            if os.path.exists(candidate_path):
                resolved_auto_ds = candidate_path

    path_to_use = resolved_auto_ds or _resolve_dataset_path(dataset_path)

    if not os.path.exists(path_to_use):
        raise HTTPException(
            status_code=400,
            detail=f"Tập dữ liệu kiểm thử Ground-Truth chưa tồn tại tại: {os.path.basename(path_to_use)}"
        )

    try:
        with open(path_to_use, "r", encoding="utf-8") as f:
            test_data = json.load(f)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Tập dữ liệu kiểm thử Ground-Truth không phải JSON hợp lệ.",
        )

    indexed_docs = (
        db.query(Document)
        .filter(Document.course_id == course_id, Document.status == DocumentStatus.INDEXED)
        .order_by(Document.id.asc())
        .all()
    )
    active_doc_ids = [d.id for d in indexed_docs]
    active_doc_names = [d.file_name for d in indexed_docs]
    total_chunks = sum(int(d.total_chunks or 0) for d in indexed_docs)

    # Check compatibility between dataset expected_source_doc and course's actual INDEXED documents
    required_docs = list(dict.fromkeys(
        str(item.get("expected_source_doc") or item.get("expected_doc") or "").strip()
        for item in test_data
        if not item.get("is_unanswerable") and str(item.get("expected_source_doc") or item.get("expected_doc") or "").strip()
    ))

    doc_alias_map: Dict[str, str] = {}
    mapped_notes: List[str] = []
    matched_docs: set[str] = set()
    missing_docs: List[str] = []

    course_doc_hashes: Dict[int, Optional[str]] = {}
    for req_doc in required_docs:
        if any(docs_match(req_doc, name) for name in active_doc_names):
            matched_docs.add(req_doc)
            continue

        # Attempt SHA-256 content match against sample_pdfs/{req_doc} (handles renamed uploads like SE.pdf)
        sample_candidate = os.path.join("data", "sample_pdfs", os.path.basename(req_doc))
        ref_hash = _compute_file_sha256(sample_candidate)
        matched_doc: Optional[Document] = None
        if ref_hash:
            for d in indexed_docs:
                if d.id not in course_doc_hashes:
                    course_doc_hashes[d.id] = d.file_hash or _compute_file_sha256(d.file_path)
                if course_doc_hashes[d.id] == ref_hash:
                    matched_doc = d
                    break

        if matched_doc is not None:
            doc_alias_map[normalize_doc_name(req_doc)] = matched_doc.file_name
            matched_docs.add(req_doc)
            mapped_notes.append(
                f"Tài liệu '{matched_doc.file_name}' trong môn {course.course_code} trùng mã SHA-256 với tài liệu chuẩn '{req_doc}' nên đã được ánh xạ tự động để chấm Citation."
            )
        else:
            missing_docs.append(req_doc)

    effective_test_data = test_data
    if not dataset_path and matched_docs and missing_docs:
        # Partial course benchmark: scope evaluation to matched reference documents + trap questions
        effective_test_data = [
            item
            for item in test_data
            if item.get("is_unanswerable")
            or str(item.get("expected_source_doc") or item.get("expected_doc") or "").strip() in matched_docs
        ]

    if dataset_path:
        dataset_name = os.path.basename(path_to_use)
    elif resolved_auto_ds:
        dataset_name = f"{course.course_code} Ground-Truth ({len(effective_test_data)} câu)"
    else:
        dataset_name = f"CMU-SE 450 Ground-Truth ({len(effective_test_data)} câu)"

    if len(indexed_docs) == 0 or (not dataset_path and len(matched_docs) == 0 and len(required_docs) > 0):
        if len(indexed_docs) == 0:
            warn_msg = (
                f"Môn học {course.course_code} ({course.title}) chưa có tài liệu PDF nào ở trạng thái Đã lập chỉ mục (INDEXED). "
                f"Không thể chạy bộ kiểm thử '{dataset_name}'."
            )
        else:
            current_list = ", ".join(active_doc_names)
            missing_list = ", ".join(missing_docs)
            warn_msg = (
                f"Cảnh báo phạm vi Benchmark: Môn học '{course.course_code}' hiện có {len(indexed_docs)} tài liệu ({current_list}) "
                f"và chưa có bộ Ground-Truth riêng. Bộ kiểm thử mặc định '{dataset_name}' yêu cầu tài liệu tham chiếu [{missing_list}] "
                f"nên không áp dụng trực tiếp cho môn học này (tránh chấm sai lệch Citation = 0%)."
            )
        return EvaluationSummaryReport(
            course_id=course.id,
            course_code=course.course_code,
            course_title=course.title,
            dataset_name=dataset_name,
            evaluation_mode=settings.LLM_PROVIDER.lower(),
            indexed_documents_count=len(indexed_docs),
            indexed_chunks_count=total_chunks,
            indexed_document_names=active_doc_names,
            applied_top_k=effective_top_k,
            applied_cosine_threshold=effective_threshold,
            applied_chunk_size=rag_cfg.chunk_size,
            dataset_compatible=False,
            missing_reference_docs=missing_docs,
            warning_message=warn_msg,
            total_questions=0,
            recall_at_k=0.0,
            citation_accuracy=0.0,
            hallucination_rate=0.0,
            unanswerable_detection_rate=0.0,
            mean_latency_ms=0.0,
            median_latency_ms=0.0,
            p95_latency_ms=0.0,
            details=[],
        )

    use_live = llm_mode.lower() == "live" and settings.LLM_PROVIDER.lower() != "mock"
    bench_generator = (
        GroundedAnswerGenerator()
        if use_live
        else GroundedAnswerGenerator(llm_service=GroundedMockLLMService())
    )
    evaluator = BenchmarkEvaluator(generator=bench_generator)
    report = evaluator.run_benchmark(
        test_dataset=effective_test_data,
        course_id=course_id,
        top_k=effective_top_k,
        threshold=effective_threshold,
        selected_document_ids=active_doc_ids,
        doc_alias_map=doc_alias_map,
    )
    report.course_id = course.id
    report.course_code = course.course_code
    report.course_title = course.title
    report.dataset_name = dataset_name
    report.evaluation_mode = settings.LLM_PROVIDER.lower() if use_live else "mock"
    report.indexed_documents_count = len(indexed_docs)
    report.indexed_chunks_count = total_chunks
    report.indexed_document_names = active_doc_names
    report.applied_top_k = effective_top_k
    report.applied_cosine_threshold = effective_threshold
    report.applied_chunk_size = rag_cfg.chunk_size
    report.dataset_compatible = True
    report.missing_reference_docs = missing_docs
    if mapped_notes:
        report.warning_message = " ".join(mapped_notes)
    return report
