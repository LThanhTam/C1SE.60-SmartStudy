import json
import os
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.course import Course
from app.schemas.evaluation import EvaluationSummaryReport
from app.rag.evaluator import BenchmarkEvaluator
from app.core.rbac import require_roles

router = APIRouter()


@router.post("/run", response_model=EvaluationSummaryReport)
def run_benchmark_evaluation(
    course_id: int = Query(..., description="ID of the course with ingested materials"),
    dataset_path: Optional[str] = Query(None, description="Custom ground-truth JSON path"),
    top_k: int = Query(4, ge=1, le=10),
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(["ADMIN", "LECTURER"])),
):
    """
    RAG Benchmark & Evaluation Runner (FR20 / Section 5):
    Evaluates Recall@K, Citation Accuracy, Hallucination Rate,
    Unanswerable Question Detection, and Latencies on Ground-Truth test set.
    """
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Không tìm thấy môn học.")

    # Resolve dataset path
    default_path = os.path.join("data", "ground_truth_eval.json")
    path_to_use = dataset_path or default_path

    if not os.path.exists(path_to_use):
        # Fallback to sample generated benchmark if file not yet written
        raise HTTPException(
            status_code=400,
            detail=f"Tập dữ liệu kiểm thử Ground-Truth chưa tồn tại tại: {path_to_use}"
        )

    with open(path_to_use, "r", encoding="utf-8") as f:
        test_data = json.load(f)

    evaluator = BenchmarkEvaluator()
    report = evaluator.run_benchmark(
        test_dataset=test_data,
        course_id=course_id,
        top_k=top_k,
    )
    return report
