#!/usr/bin/env python3
"""
SmartStudy AI — System-Wide Data Consistency Auditor & Repair Utility.

Verifies and optionally repairs consistency across all 3 storage layers:
  1. Relational DB (PostgreSQL / SQLite: documents, document_chunks, rag_configs)
  2. ChromaDB Vector Store (PersistentClient or HttpClient)
  3. Physical PDF Storage (UPLOAD_DIR and legacy uploaded_pdfs/)

Usage:
  python scripts/check_data_consistency.py            # Audit only
  python scripts/check_data_consistency.py --fix      # Auto-repair orphans & mismatches
  python scripts/check_data_consistency.py --strict   # Exit non-zero if issues remain
  python scripts/check_data_consistency.py --json     # Output machine-readable JSON
"""

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List


def _bootstrap_backend_env() -> Path:
    script_dir = Path(__file__).resolve().parent
    backend_dir = script_dir.parent
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))
    os.chdir(backend_dir)
    return backend_dir


BACKEND_DIR = _bootstrap_backend_env()

from app.config import settings  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models.course import Course  # noqa: E402
from app.models.document import Document, DocumentChunk, DocumentStatus  # noqa: E402
from app.rag.vector_store import get_vector_store  # noqa: E402
from app.services.document_service import DocumentService  # noqa: E402
from app.services.rag_config_service import RAGConfigService  # noqa: E402


def _norm_path(path_str: str) -> str:
    return os.path.normcase(os.path.realpath(os.path.abspath(path_str)))


def audit_and_repair(fix: bool = False) -> Dict[str, Any]:
    db = SessionLocal()
    vector_store = get_vector_store()
    repairs: List[str] = []
    issues: List[Dict[str, Any]] = []

    try:
        rag_cfg = RAGConfigService.get_config(db)

        courses = {c.id: c for c in db.query(Course).all()}
        docs = db.query(Document).order_by(Document.id.asc()).all()

        # 1. Inspect DB documents against physical files
        docs_to_reindex: List[int] = []
        for doc in docs:
            resolved_path = DocumentService.resolve_physical_file_path(doc)
            if not resolved_path:
                issues.append({
                    "type": "missing_physical_file",
                    "document_id": doc.id,
                    "course_id": doc.course_id,
                    "file_name": doc.file_name,
                    "file_path": doc.file_path,
                })
                if fix:
                    db.query(DocumentChunk).filter(DocumentChunk.document_id == doc.id).delete()
                    db.delete(doc)
                    db.commit()
                    try:
                        vector_store.delete_by_document(document_id=doc.id)
                    except Exception:
                        pass
                    repairs.append(f"Removed orphan DB document #{doc.id} ({doc.file_name}) missing on disk.")
                continue

            if doc.file_path != resolved_path and fix:
                doc.file_path = resolved_path
                db.commit()

        docs = db.query(Document).order_by(Document.id.asc()).all()
        valid_doc_ids = {d.id for d in docs}

        # Fetch all ChromaDB metadatas once
        chroma_ids, chroma_metas = vector_store.get_all_metadatas()
        chroma_doc_counts: Counter[int] = Counter()
        orphan_chroma_doc_ids: set[int] = set()
        orphan_chroma_course_ids: set[int] = set()

        for meta in chroma_metas:
            if not isinstance(meta, dict):
                continue
            c_id = int(meta.get("course_id") or 0)
            d_id = int(meta.get("document_id") or 0)
            if d_id in valid_doc_ids and c_id in courses:
                chroma_doc_counts[d_id] += 1
            else:
                if d_id > 0:
                    orphan_chroma_doc_ids.add(d_id)
                elif c_id > 0:
                    orphan_chroma_course_ids.add(c_id)

        for od_id in sorted(orphan_chroma_doc_ids):
            issues.append({
                "type": "orphan_chromadb_vectors",
                "document_id": od_id,
            })
            if fix:
                vector_store.delete_by_document(document_id=od_id)
                repairs.append(f"Purged orphan ChromaDB vectors for deleted document_id={od_id}.")

        for oc_id in sorted(orphan_chroma_course_ids):
            issues.append({
                "type": "orphan_chromadb_course_vectors",
                "course_id": oc_id,
            })
            if fix:
                vector_store.delete_by_course(course_id=oc_id)
                repairs.append(f"Purged orphan ChromaDB vectors for deleted course_id={oc_id}.")

        # 2. Check each document's status, page_count, DB chunk_count, and Chroma vector count
        for doc in docs:
            db_chunk_count = (
                db.query(DocumentChunk)
                .filter(DocumentChunk.document_id == doc.id)
                .count()
            )
            chroma_count = int(chroma_doc_counts.get(doc.id, 0))
            needs_reindex = (
                doc.status != DocumentStatus.INDEXED
                or int(doc.total_pages or 0) <= 0
                or int(doc.total_chunks or 0) <= 0
                or int(doc.total_chunks or 0) != db_chunk_count
                or db_chunk_count != chroma_count
            )
            if needs_reindex:
                issues.append({
                    "type": "document_index_mismatch",
                    "document_id": doc.id,
                    "file_name": doc.file_name,
                    "status": doc.status.value if hasattr(doc.status, "value") else str(doc.status),
                    "total_pages": doc.total_pages,
                    "total_chunks_col": doc.total_chunks,
                    "db_chunks": db_chunk_count,
                    "chroma_vectors": chroma_count,
                })
                docs_to_reindex.append(doc.id)

        if fix and docs_to_reindex:
            for doc_id in docs_to_reindex:
                doc = db.query(Document).filter(Document.id == doc_id).first()
                if not doc:
                    continue
                resolved = DocumentService.resolve_physical_file_path(doc)
                if resolved:
                    doc.file_path = resolved
                    DocumentService._run_ingestion_pipeline(db=db, doc=doc)
                    repairs.append(f"Re-indexed document #{doc.id} ({doc.file_name}): {doc.total_pages} pages, {doc.total_chunks} chunks.")

        # 3. Check physical PDF files in UPLOAD_DIR & legacy uploaded_pdfs/
        docs = db.query(Document).all()
        known_files = set()
        for doc in docs:
            resolved = DocumentService.resolve_physical_file_path(doc)
            if resolved:
                known_files.add(_norm_path(resolved))
            elif doc.file_path:
                known_files.add(_norm_path(doc.file_path))

        scan_dirs = [Path(settings.UPLOAD_DIR), BACKEND_DIR / "data" / "uploaded_pdfs"]
        seen_scan_dirs = set()
        for scan_dir in scan_dirs:
            abs_dir = _norm_path(str(scan_dir))
            if abs_dir in seen_scan_dirs or not scan_dir.exists():
                continue
            seen_scan_dirs.add(abs_dir)
            for file_path in scan_dir.rglob("*"):
                if not file_path.is_file():
                    continue
                if file_path.name.startswith(".health_"):
                    continue
                norm_fp = _norm_path(str(file_path))
                if norm_fp not in known_files:
                    issues.append({
                        "type": "orphan_upload_file",
                        "file_path": str(file_path),
                    })
                    if fix:
                        try:
                            file_path.unlink()
                            repairs.append(f"Removed orphan upload file: {file_path}")
                        except OSError as exc:
                            repairs.append(f"Failed to remove orphan file {file_path}: {exc}")

        if fix:
            remaining_report = audit_and_repair(fix=False)
            remaining_report["repairs_applied"] = repairs
            return remaining_report

        total_db_chunks = db.query(DocumentChunk).count()
        total_chroma_vectors = len(chroma_ids)

        return {
            "consistent": len(issues) == 0,
            "summary": {
                "courses": len(courses),
                "documents": len(docs),
                "indexed_documents": sum(1 for d in docs if d.status == DocumentStatus.INDEXED),
                "db_chunks": total_db_chunks,
                "chroma_vectors": total_chroma_vectors,
                "chroma_mode": vector_store.mode,
                "upload_dir": os.path.abspath(settings.UPLOAD_DIR),
                "rag_config": {
                    "cosine_threshold": float(rag_cfg.cosine_threshold),
                    "top_k": int(rag_cfg.top_k),
                    "chunk_size": int(rag_cfg.chunk_size),
                    "chunk_overlap": int(rag_cfg.chunk_overlap),
                },
            },
            "issues_count": len(issues),
            "issues": issues,
            "repairs_applied": repairs,
        }
    finally:
        db.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="SmartStudy AI 3-layer data consistency checker")
    parser.add_argument("--fix", action="store_true", help="Automatically repair orphan records, files, and index mismatches")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any inconsistency remains")
    parser.add_argument("--json", action="store_true", help="Print output as JSON")
    args = parser.parse_args()

    report = audit_and_repair(fix=args.fix)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        s = report["summary"]
        print("=== SmartStudy AI Data Consistency Report ===")
        print(f"Courses: {s['courses']} | Documents: {s['documents']} (INDEXED: {s['indexed_documents']})")
        print(f"DB Chunks: {s['db_chunks']} | ChromaDB Vectors ({s['chroma_mode']}): {s['chroma_vectors']}")
        print(f"RAG Config (Single Source of Truth): {s['rag_config']}")
        if report["repairs_applied"]:
            print(f"\nRepairs Applied ({len(report['repairs_applied'])}):")
            for r in report["repairs_applied"]:
                print(f"  + {r}")
        if report["issues"]:
            print(f"\nIssues Detected ({report['issues_count']}):")
            for item in report["issues"]:
                print(f"  - {item}")
        else:
            print("\nStatus: CONSISTENT (0 issues across DB, ChromaDB, and uploads/)")

    if args.strict and not report["consistent"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
