import io
import json
import os
from pathlib import Path
import uuid
import pymupdf
import pytest

from app.models.document import Document, DocumentChunk
from app.rag.retriever import compute_grounded_similarity
from app.rag.vector_store import get_vector_store
from app.services.document_service import DocumentService


def _auth_headers(client, email: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def _make_multipage_pdf_bytes(page1_text: str, page2_text: str) -> bytes:
    doc = pymupdf.open()
    for page_text in (page1_text, page2_text):
        page = doc.new_page()
        page.insert_textbox(pymupdf.Rect(40, 40, 550, 780), page_text, fontsize=10)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _create_course_and_enroll(client, lec_headers: dict, stu_headers: dict, code: str) -> int:
    c_res = client.post(
        "/api/v1/courses/",
        json={
            "course_code": code,
            "title": f"Course {code}",
            "description": "Document & Evaluation Testing Course",
        },
        headers=lec_headers,
    )
    assert c_res.status_code == 201
    course_id = c_res.json()["id"]
    enroll_code = c_res.json()["enrollment_code"]

    enr_res = client.post(
        "/api/v1/courses/enroll",
        json={"enrollment_code": enroll_code},
        headers=stu_headers,
    )
    assert enr_res.status_code == 200
    return course_id


def test_merge_page_chunks_overlap_deduplication():
    assert DocumentService._merge_page_chunks([]) == ""
    assert DocumentService._merge_page_chunks(["  only one chunk  "]) == "only one chunk"

    # Overlap >= 16 characters should be merged cleanly without duplication
    overlap = "SHARED_BOUNDARY_OVERLAP_TEXT_12345"
    c1 = f"First segment content leading into {overlap}"
    c2 = f"{overlap} continuing into second segment."
    merged = DocumentService._merge_page_chunks([c1, c2])
    assert merged == f"First segment content leading into {overlap} continuing into second segment."
    assert merged.count(overlap) == 1

    # Duplicate chunk fully contained in merged should be skipped
    merged_dup = DocumentService._merge_page_chunks([c1, overlap, c2])
    assert merged_dup == merged

    # Non-overlapping chunks (or overlap <= 15 chars) join with newline, ignoring blank chunks
    joined = DocumentService._merge_page_chunks(["Alpha paragraph.", "   ", "Beta paragraph."])
    assert joined == "Alpha paragraph.\nBeta paragraph."


def test_document_page_content_pdf_and_missing_disk_fallback(client, db_session):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    course_id = _create_course_and_enroll(client, lec_headers, stu_headers, "CMU-DOC-PAGE")

    # Build a dense page 1 (> 900 chars) so RecursivePageChunker (600 chars, 100 overlap) creates >= 2 overlapping chunks
    sentences = [
        f"Section {i}: Software architecture quality attributes include reliability, maintainability, and strict RBAC traceability."
        for i in range(1, 12)
    ]
    page1_text = " ".join(sentences)
    page2_text = (
        "Page two discusses Retrieval-Augmented Generation, Cosine Similarity scoring, and page-level citation auditing."
    )
    pdf_bytes = _make_multipage_pdf_bytes(page1_text, page2_text)

    try:
        up_res = client.post(
            f"/api/v1/courses/{course_id}/documents",
            files={"file": ("MultiPage_Fallback_Test.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
            headers=lec_headers,
        )
        assert up_res.status_code == 201
        doc_id = up_res.json()["id"]
        assert up_res.json()["total_pages"] == 2
        assert up_res.json()["total_chunks"] >= 3

        # 1. Primary path: physical PDF exists on disk
        pdf_page1 = client.get(f"/api/v1/documents/{doc_id}/pages/1", headers=stu_headers)
        assert pdf_page1.status_code == 200
        pdf_data = pdf_page1.json()
        assert pdf_data["source"] == "pdf"
        assert pdf_data["total_pages"] == 2
        assert pdf_data["page_number"] == 1
        assert pdf_data["char_count"] == len(pdf_data["full_text"])
        assert "Section 1:" in pdf_data["full_text"]
        assert "Section 11:" in pdf_data["full_text"]

        # 2. Remove physical PDF on disk to trigger fallback to _merge_page_chunks
        db_doc = db_session.query(Document).filter(Document.id == doc_id).first()
        assert db_doc is not None and os.path.exists(db_doc.file_path)
        os.remove(db_doc.file_path)
        assert not os.path.exists(db_doc.file_path)

        db_chunks_p1 = (
            db_session.query(DocumentChunk)
            .filter(DocumentChunk.document_id == doc_id, DocumentChunk.page_number == 1)
            .order_by(DocumentChunk.chunk_index.asc())
            .all()
        )
        assert len(db_chunks_p1) >= 2

        fallback_page1 = client.get(f"/api/v1/documents/{doc_id}/pages/1", headers=stu_headers)
        assert fallback_page1.status_code == 200
        fb_data = fallback_page1.json()
        assert fb_data["source"] == "chunks"
        assert fb_data["document_id"] == doc_id
        assert fb_data["total_pages"] == 2
        assert fb_data["char_count"] == len(fb_data["full_text"])
        assert fb_data["full_text"] == DocumentService._merge_page_chunks([c.content for c in db_chunks_p1])
        assert "Section 1:" in fb_data["full_text"]
        assert "Section 11:" in fb_data["full_text"]
        # Ensure overlapping boundary sentences are not duplicated across merged chunks
        assert fb_data["full_text"].count("Section 6:") == 1

        # 3. Out-of-range page when PDF is missing on disk -> 404
        missing_page = client.get(f"/api/v1/documents/{doc_id}/pages/99", headers=stu_headers)
        assert missing_page.status_code == 404
    finally:
        get_vector_store().delete_by_course(course_id=course_id)


def test_document_page_invalid_numbers_download_headers_and_rbac(client, db_session):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    course_id = _create_course_and_enroll(client, lec_headers, stu_headers, "CMU-DOC-RBAC")

    # Register another enrolled student, an unenrolled student, and provision another lecturer via Admin
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    for email in ("enrolled_peer@duytan.edu.vn", "outsider_doc@duytan.edu.vn"):
        reg = client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "full_name": email.split("@")[0],
                "password": "Password@123",
                "role_name": "STUDENT",
            },
        )
        assert reg.status_code == 201
    other_lec = client.post(
        "/api/v1/admin/users",
        json={
            "email": "other_lecturer@duytan.edu.vn",
            "full_name": "other_lecturer",
            "password": "Password@123",
            "role": "LECTURER",
        },
        headers=adm_headers,
    )
    assert other_lec.status_code == 201
    peer_headers = _auth_headers(client, "enrolled_peer@duytan.edu.vn", "Password@123")
    outsider_headers = _auth_headers(client, "outsider_doc@duytan.edu.vn", "Password@123")
    other_lec_headers = _auth_headers(client, "other_lecturer@duytan.edu.vn", "Password@123")

    course_info = client.get(f"/api/v1/courses/{course_id}", headers=lec_headers).json()
    client.post(
        "/api/v1/courses/enroll",
        json={"enrollment_code": course_info["enrollment_code"]},
        headers=peer_headers,
    )

    sample_pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
    with open(sample_pdf_path, "rb") as f:
        up_res = client.post(
            f"/api/v1/courses/{course_id}/documents",
            files={"file": ("Software_Engineering_Requirements_CMU.pdf", f, "application/pdf")},
            headers=lec_headers,
        )
    assert up_res.status_code == 201
    doc_id = up_res.json()["id"]

    # Lecturer uploads a second multi-page PDF to test missing disk download & RBAC
    extra_pdf = _make_multipage_pdf_bytes(
        "Lecturer extra note page 1: Requirements elicitation involves interviews, prototyping, and workshops.",
        "Lecturer extra note page 2: Traceability matrices connect stakeholder needs to verification test cases.",
    )
    extra_up = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("Extra_Note.pdf", io.BytesIO(extra_pdf), "application/pdf")},
        headers=lec_headers,
    )
    assert extra_up.status_code == 201
    extra_doc_id = extra_up.json()["id"]

    try:
        # Invalid page numbers (0, -1, out-of-range)
        assert client.get(f"/api/v1/documents/{doc_id}/pages/0", headers=stu_headers).status_code == 400
        assert client.get(f"/api/v1/documents/{doc_id}/pages/-1", headers=stu_headers).status_code == 400
        assert client.get(f"/api/v1/documents/{doc_id}/pages/6", headers=stu_headers).status_code == 404
        assert client.get("/api/v1/documents/999999/pages/1", headers=stu_headers).status_code == 404

        # Download attachment vs inline
        dl_default = client.get(f"/api/v1/documents/{doc_id}/download", headers=stu_headers)
        assert dl_default.status_code == 200
        assert dl_default.headers["content-type"].startswith("application/pdf")
        assert dl_default.headers["content-disposition"].lower().startswith("attachment")

        dl_inline = client.get(f"/api/v1/documents/{doc_id}/download?inline=true", headers=stu_headers)
        assert dl_inline.status_code == 200
        assert dl_inline.headers["content-disposition"].lower().startswith("inline")

        # Unauthorized access (unenrolled student & non-creator lecturer) -> 403
        for bad_headers in (outsider_headers, other_lec_headers):
            assert client.get(f"/api/v1/documents/{doc_id}", headers=bad_headers).status_code == 403
            assert client.get(f"/api/v1/documents/{doc_id}/pages/1", headers=bad_headers).status_code == 403
            assert client.get(f"/api/v1/documents/{doc_id}/download", headers=bad_headers).status_code == 403
            assert client.post(f"/api/v1/documents/{doc_id}/reindex", headers=bad_headers).status_code == 403
            assert client.delete(f"/api/v1/documents/{doc_id}", headers=bad_headers).status_code == 403

        # Enrolled students (both peer and student1) cannot upload, reindex, or delete documents -> 403
        assert client.post(
            f"/api/v1/courses/{course_id}/documents",
            files={"file": ("Stu_Block.pdf", io.BytesIO(extra_pdf), "application/pdf")},
            headers=stu_headers,
        ).status_code == 403
        assert client.post(f"/api/v1/documents/{extra_doc_id}/reindex", headers=peer_headers).status_code == 403
        assert client.delete(f"/api/v1/documents/{extra_doc_id}", headers=peer_headers).status_code == 403
        assert client.post(f"/api/v1/documents/{doc_id}/reindex", headers=stu_headers).status_code == 403
        assert client.delete(f"/api/v1/documents/{doc_id}", headers=stu_headers).status_code == 403

        # Non-existent document -> 404
        assert client.get("/api/v1/documents/999999", headers=lec_headers).status_code == 404
        assert client.get("/api/v1/documents/999999/download", headers=lec_headers).status_code == 404

        # Physical file missing on download -> 404
        db_doc = db_session.query(Document).filter(Document.id == extra_doc_id).first()
        assert db_doc is not None and os.path.exists(db_doc.file_path)
        os.remove(db_doc.file_path)
        assert client.get(f"/api/v1/documents/{extra_doc_id}/download", headers=stu_headers).status_code == 404
    finally:
        get_vector_store().delete_by_course(course_id=course_id)


def test_evaluation_run_endpoint_rbac_errors_and_success(client, tmp_path):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")

    course_id = _create_course_and_enroll(client, lec_headers, stu_headers, "CMU-EVAL-HTTP")
    for sample_name in (
        "Software_Engineering_Requirements_CMU.pdf",
        "CMU_SE450_System_Design_and_Deployment.pdf",
        "CMU_SE450_AI_RAG_and_Prompt_Engineering.pdf",
    ):
        sample_pdf_path = os.path.join("data", "sample_pdfs", sample_name)
        with open(sample_pdf_path, "rb") as f:
            up_res = client.post(
                f"/api/v1/courses/{course_id}/documents",
                files={"file": (sample_name, f, "application/pdf")},
                headers=lec_headers,
            )
        assert up_res.status_code == 201

    outside_ds = tmp_path / "outside_eval.json"
    outside_ds.write_text("[]", encoding="utf-8")

    custom_ds = Path("data") / f"_test_custom_eval_{uuid.uuid4().hex[:8]}.json"
    custom_ds.write_text(
        json.dumps(
            [
                {
                    "question_id": "C01",
                    "question_text": "Vai trò của Product Owner và Scrum Master trong Scrum là gì?",
                    "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
                    "expected_page_number": 2,
                    "is_unanswerable": False,
                },
                {
                    "question_id": "C02_TRAP",
                    "question_text": "Công thức tính điện trở tương đương của đoạn mạch nối tiếp là gì?",
                    "expected_source_doc": "",
                    "expected_page_number": 0,
                    "is_unanswerable": True,
                },
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    try:
        # Unauthenticated -> 401
        assert client.post(f"/api/v1/evaluation/run?course_id={course_id}").status_code == 401

        # Student & Lecturer RBAC -> 403 (Admin-only endpoint)
        assert client.post(f"/api/v1/evaluation/run?course_id={course_id}", headers=stu_headers).status_code == 403
        assert client.post(f"/api/v1/evaluation/run?course_id={course_id}", headers=lec_headers).status_code == 403

        # Invalid course_id -> 404
        bad_course_res = client.post("/api/v1/evaluation/run?course_id=999999", headers=adm_headers)
        assert bad_course_res.status_code == 404

        # Non-existent dataset path -> 400
        bad_ds_res = client.post(
            f"/api/v1/evaluation/run?course_id={course_id}&dataset_path=data/nonexistent_eval.json",
            headers=adm_headers,
        )
        assert bad_ds_res.status_code == 400

        # Traversal & outside-data paths -> 400
        for bad_path in ("../app/config.py", "data/../app/config.py", str(outside_ds)):
            trav_res = client.post(
                "/api/v1/evaluation/run",
                params={"course_id": course_id, "dataset_path": bad_path},
                headers=adm_headers,
            )
            assert trav_res.status_code == 400

        # Deterministic custom dataset run inside data/ by Admin -> 200
        custom_eval = client.post(
            "/api/v1/evaluation/run",
            params={"course_id": course_id, "top_k": 4, "dataset_path": str(custom_ds)},
            headers=adm_headers,
        )
        assert custom_eval.status_code == 200
        c_report = custom_eval.json()
        assert c_report["total_questions"] == 2
        assert c_report["recall_at_k"] == 100.0
        assert c_report["citation_accuracy"] == 100.0
        assert c_report["hallucination_rate"] == 0.0
        assert c_report["unanswerable_detection_rate"] == 100.0
        assert len(c_report["details"]) == 2

        # Default ground_truth_eval.json run by Admin -> 200
        adm_eval = client.post(f"/api/v1/evaluation/run?course_id={course_id}&top_k=4", headers=adm_headers)
        assert adm_eval.status_code == 200
        report = adm_eval.json()
        assert report["total_questions"] >= 50
        assert report["recall_at_k"] >= 85.0
        assert report["citation_accuracy"] >= 90.0
        assert report["hallucination_rate"] <= 5.0
        assert report["unanswerable_detection_rate"] >= 90.0
        assert report["mean_latency_ms"] >= 0.0
        assert len(report["details"]) == report["total_questions"]
    finally:
        if custom_ds.exists():
            custom_ds.unlink()
        get_vector_store().delete_by_course(course_id=course_id)


def test_compute_grounded_similarity_accent_trap_and_unaccented_guard():
    scrum_chunk = (
        "BÀI GIẢNG: MÔ HÌNH PHÁT TRIỂN AGILE SCRUM - CHƯƠNG 2\n"
        "Khóa học: CMU-SE 450 - Đại học Duy Tân\n"
        "1. Ba vai trò cốt lõi trong Scrum (Scrum Roles)\n"
        "- Product Owner (PO): Chịu trách nhiệm tối đa hóa giá trị của sản phẩm, quản lý và sắp xếp độ ưu tiên của Product Backlog.\n"
        "- Scrum Master (SM): Đảm bảo nhóm tuân thủ đúng quy trình Scrum, loại bỏ các trở ngại (impediments) và hỗ trợ nhóm.\n"
        "- Developer Team: Đội ngũ kỹ sư trực tiếp phân tích, thiết kế, lập trình và kiểm thử để chuyển đổi backlog thành sản phẩm hoàn thành.\n"
        "2. Bốn sự kiện chính trong Sprint (Scrum Events)\n"
        "- Sprint Planning: Lập kế hoạch công việc cam kết hoàn thành trong Sprint."
    )

    # (a) Accented out-of-domain trap query (Q21_TRAP) with 0 bigrams must stay ungrounded (< 0.50)
    trap_score = compute_grounded_similarity(
        "Thủ đô của nước Cộng hòa Pháp là thành phố nào?",
        scrum_chunk,
        vector_score=0.25,
    )
    assert trap_score < 0.50

    # (b) Valid unaccented Vietnamese query must remain grounded (>= 0.50)
    unaccented_score = compute_grounded_similarity(
        "vai tro cua product owner va scrum master trong quy trinh scrum",
        scrum_chunk,
        vector_score=0.35,
    )
    assert unaccented_score >= 0.50

    # (c) Valid accented Vietnamese query must remain grounded (>= 0.50)
    accented_score = compute_grounded_similarity(
        "Vai trò của Product Owner và Scrum Master là gì?",
        scrum_chunk,
        vector_score=0.35,
    )
    assert accented_score >= 0.50


def test_upload_rejects_oversize_stream_and_inflight_duplicate(client, db_session, monkeypatch):
    import hashlib
    from app.config import settings
    from app.models.document import DocumentStatus

    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    course_id = _create_course_and_enroll(client, lec_headers, stu_headers, "CMU-UP-GUARD")

    # 1. Oversize stream (> MAX_UPLOAD_SIZE_MB) -> 400
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_MB", 1)
    big_pdf = b"%PDF-1.4\n" + (b"A" * (1024 * 1024 + 256))
    oversize_res = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("Big.pdf", io.BytesIO(big_pdf), "application/pdf")},
        headers=lec_headers,
    )
    assert oversize_res.status_code == 400
    assert "vượt quá giới hạn" in oversize_res.json()["detail"]

    # 2. Duplicate SHA-256 while existing doc is PROCESSING -> 409 without deleting in-flight row
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_MB", 25)
    small_pdf = _make_multipage_pdf_bytes("Page 1 processing content.", "Page 2 processing content.")
    file_hash = hashlib.sha256(small_pdf).hexdigest()
    lec_me = client.get("/api/v1/auth/me", headers=lec_headers).json()
    inflight = Document(
        course_id=course_id,
        uploader_id=lec_me["id"],
        title="Inflight Doc",
        file_name="Inflight.pdf",
        file_path="uploads/inflight_dummy.pdf",
        file_size=len(small_pdf),
        file_hash=file_hash,
        mime_type="application/pdf",
        status=DocumentStatus.PROCESSING,
    )
    db_session.add(inflight)
    db_session.commit()
    inflight_id = inflight.id

    dup_inflight = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("Inflight.pdf", io.BytesIO(small_pdf), "application/pdf")},
        headers=lec_headers,
    )
    assert dup_inflight.status_code == 409
    assert db_session.query(Document).filter(Document.id == inflight_id).first() is not None
