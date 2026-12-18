import io
import os
import pymupdf
import pytest

from app.models.document import Document
from app.rag.evaluator import BenchmarkEvaluator, docs_match, normalize_doc_name, normalize_page
from app.rag.retriever import RetrievedChunk
from app.rag.vector_store import get_vector_store


def _auth_headers(client, email: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def _make_pdf_bytes(text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_textbox(pymupdf.Rect(40, 40, 550, 780), text, fontsize=10)
    data = doc.tobytes()
    doc.close()
    return data


def test_change_password_flow_and_validations(client):
    reg_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "changepwd_test@duytan.edu.vn",
            "full_name": "Change Password Tester",
            "password": "Password@123",
            "role_name": "STUDENT",
        },
    )
    assert reg_res.status_code == 201
    login_before = client.post(
        "/api/v1/auth/login",
        json={"email": "changepwd_test@duytan.edu.vn", "password": "Password@123"},
    ).json()
    old_access = login_before["access_token"]
    old_refresh = login_before["refresh_token"]
    stu_headers = {"Authorization": f"Bearer {old_access}"}

    # Wrong current password -> 400 with Vietnamese error
    wrong_cur = client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "WrongPassword99",
            "new_password": "NewPassword@123",
            "confirm_password": "NewPassword@123",
        },
        headers=stu_headers,
    )
    assert wrong_cur.status_code == 400
    assert "Mật khẩu hiện tại không chính xác" in wrong_cur.json()["detail"]

    # Too short new password -> 400
    short_pwd = client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "Password@123",
            "new_password": "123",
            "confirm_password": "123",
        },
        headers=stu_headers,
    )
    assert short_pwd.status_code == 400

    # Confirm mismatch -> 400
    mismatch = client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "Password@123",
            "new_password": "NewPassword@123",
            "confirm_password": "DifferentPassword@123",
        },
        headers=stu_headers,
    )
    assert mismatch.status_code == 400

    # Same as old password -> 400
    same_pwd = client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "Password@123",
            "new_password": "Password@123",
            "confirm_password": "Password@123",
        },
        headers=stu_headers,
    )
    assert same_pwd.status_code == 400

    # Valid change password -> 200 and revokes prior access/refresh tokens while issuing fresh ones
    ok_res = client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "Password@123",
            "new_password": "StudentNew@2026",
            "confirm_password": "StudentNew@2026",
        },
        headers=stu_headers,
    )
    assert ok_res.status_code == 200
    ok_data = ok_res.json()
    assert ok_data["status"] == "success"
    assert ok_data["access_token"]
    assert ok_data["refresh_token"]

    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {old_access}"}).status_code == 401
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh}).status_code == 401
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {ok_data['access_token']}"}).status_code == 200

    # Old password fails login, new password succeeds
    assert client.post(
        "/api/v1/auth/login",
        json={"email": "changepwd_test@duytan.edu.vn", "password": "Password@123"},
    ).status_code == 401
    assert client.post(
        "/api/v1/auth/login",
        json={"email": "changepwd_test@duytan.edu.vn", "password": "StudentNew@2026"},
    ).status_code == 200


def test_admin_create_lecturer_reset_password_and_rbac_403(client):
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")

    # Student & Lecturer strictly blocked from creating users or resetting passwords -> 403
    for non_admin in (stu_headers, lec_headers):
        res_block = client.post(
            "/api/v1/admin/users",
            json={
                "full_name": "Unauthorized Lecturer",
                "email": "unauth_lec@duytan.edu.vn",
                "password": "Password@123",
                "role": "LECTURER",
            },
            headers=non_admin,
        )
        assert res_block.status_code == 403

    # Admin creates new Lecturer with explicit password -> 201, no hashed_password leaked
    create_lec = client.post(
        "/api/v1/admin/users",
        json={
            "full_name": "TS. Trần Minh Tuấn",
            "email": "new_lecturer@duytan.edu.vn",
            "password": "Lecturer@2026",
            "role": "LECTURER",
            "is_active": True,
        },
        headers=adm_headers,
    )
    assert create_lec.status_code == 201
    lec_data = create_lec.json()
    assert lec_data["email"] == "new_lecturer@duytan.edu.vn"
    assert lec_data["role"]["name"] == "LECTURER"
    assert "hashed_password" not in lec_data

    # Duplicate email -> 409 Conflict
    dup_res = client.post(
        "/api/v1/admin/users",
        json={
            "full_name": "Duplicate Lecturer",
            "email": "NEW_LECTURER@duytan.edu.vn",
            "password": "Lecturer@2026",
            "role": "LECTURER",
        },
        headers=adm_headers,
    )
    assert dup_res.status_code == 409

    # Admin creates user without password -> auto-generates strong password usable to login
    auto_pwd_res = client.post(
        "/api/v1/admin/users",
        json={
            "full_name": "ThS. Auto Pass",
            "email": "autopass_lec@duytan.edu.vn",
            "role": "LECTURER",
        },
        headers=adm_headers,
    )
    assert auto_pwd_res.status_code == 201
    auto_data = auto_pwd_res.json()
    assert auto_data["generated_password"]
    assert len(auto_data["generated_password"]) >= 8
    assert client.post(
        "/api/v1/auth/login",
        json={"email": "autopass_lec@duytan.edu.vn", "password": auto_data["generated_password"]},
    ).status_code == 200

    # Newly created Lecturer logs in and creates a course successfully
    new_lec_headers = _auth_headers(client, "new_lecturer@duytan.edu.vn", "Lecturer@2026")
    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-NEW-LEC", "title": "Môn Học Giảng Viên Mới"},
        headers=new_lec_headers,
    )
    assert c_res.status_code == 201

    # Admin resets password for new_lecturer -> revokes existing lecturer access & refresh tokens
    lec_login_before = client.post(
        "/api/v1/auth/login",
        json={"email": "new_lecturer@duytan.edu.vn", "password": "Lecturer@2026"},
    ).json()
    reset_res = client.put(
        f"/api/v1/admin/users/{lec_data['id']}/reset-password",
        json={"new_password": "ResetPass@2026"},
        headers=adm_headers,
    )
    assert reset_res.status_code == 200
    assert client.get("/api/v1/auth/me", headers=new_lec_headers).status_code == 401
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": lec_login_before["refresh_token"]}).status_code == 401
    assert client.post(
        "/api/v1/auth/login",
        json={"email": "new_lecturer@duytan.edu.vn", "password": "ResetPass@2026"},
    ).status_code == 200

    # Admin self-lockout protection
    me_id = client.get("/api/v1/auth/me", headers=adm_headers).json()["id"]
    assert client.put(
        f"/api/v1/admin/users/{me_id}/status",
        json={"is_active": False},
        headers=adm_headers,
    ).status_code == 400
    assert client.put(
        f"/api/v1/admin/users/{me_id}/role",
        json={"role_name": "STUDENT"},
        headers=adm_headers,
    ).status_code == 400


def test_strict_rbac_and_course_management_endpoints(client):
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")

    # Student cannot create course -> 403
    assert client.post(
        "/api/v1/courses/",
        json={"course_code": "STU-HACK", "title": "Hack Course"},
        headers=stu_headers,
    ).status_code == 403

    # Lecturer creates course
    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-RBAC-900", "title": "RBAC Course Management"},
        headers=lec_headers,
    )
    assert c_res.status_code == 201
    course_id = c_res.json()["id"]
    old_code = c_res.json()["enrollment_code"]

    # Student enrolls
    assert client.post(
        "/api/v1/courses/enroll",
        json={"enrollment_code": old_code},
        headers=stu_headers,
    ).status_code == 200

    # Student cannot upload PDF via /documents/upload or /courses/{id}/documents -> 403
    pdf_bytes = _make_pdf_bytes("Software Architecture layered patterns for enterprise web services.")
    assert client.post(
        "/api/v1/documents/upload",
        data={"course_id": str(course_id)},
        files={"file": ("hack.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
        headers=stu_headers,
    ).status_code == 403

    # Student cannot update course, regenerate code, or remove student -> 403
    assert client.put(
        f"/api/v1/courses/{course_id}",
        json={"title": "Hacked"},
        headers=stu_headers,
    ).status_code == 403
    assert client.post(f"/api/v1/courses/{course_id}/regenerate-code", headers=stu_headers).status_code == 403

    # Lecturer & Student blocked from Admin RAG config -> 403
    assert client.get("/api/v1/admin/rag-config", headers=stu_headers).status_code == 403
    assert client.get("/api/v1/admin/rag-config", headers=lec_headers).status_code == 403
    assert client.put("/api/v1/admin/rag-config", json={"top_k": 5}, headers=lec_headers).status_code == 403
    assert client.get("/api/v1/admin/rag-config", headers=adm_headers).status_code == 200

    # Lecturer updates course & regenerates enrollment code & removes student
    upd = client.put(
        f"/api/v1/courses/{course_id}",
        json={"title": "RBAC Course Updated", "semester": "HK2-2026"},
        headers=lec_headers,
    )
    assert upd.status_code == 200
    assert upd.json()["title"] == "RBAC Course Updated"

    regen = client.post(f"/api/v1/courses/{course_id}/regenerate-code", headers=lec_headers)
    assert regen.status_code == 200
    assert regen.json()["enrollment_code"] != old_code

    stu_id = client.get("/api/v1/auth/me", headers=stu_headers).json()["id"]
    rem = client.delete(f"/api/v1/courses/{course_id}/students/{stu_id}", headers=lec_headers)
    assert rem.status_code == 200
    assert len(client.get(f"/api/v1/courses/{course_id}/students", headers=lec_headers).json()) == 0


def test_upload_status_lifecycle_never_stuck_on_failure(client, db_session, monkeypatch):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-UPLOAD-STATE", "title": "Upload State Machine Test"},
        headers=lec_headers,
    )
    course_id = c_res.json()["id"]

    try:
        # 1. Valid PDF via /documents/upload -> immediately INDEXED with lifecycle_status == 'indexed'
        pdf_bytes = _make_pdf_bytes(
            "Retrieval-Augmented Generation grounds responses strictly in uploaded lecture slides with page numbers."
        )
        ok_up = client.post(
            "/api/v1/documents/upload",
            data={"course_id": str(course_id)},
            files={"file": ("Valid_Upload.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
            headers=lec_headers,
        )
        assert ok_up.status_code == 201
        ok_data = ok_up.json()
        assert ok_data["status"] == "INDEXED"
        assert ok_data["lifecycle_status"] == "indexed"
        assert ok_data["total_pages"] == 1
        assert ok_data["total_chunks"] >= 1

        # 2. Simulate vector store crash during ingestion -> DB row MUST transition to FAILED, never stuck in UPLOADING/PROCESSING
        from app.rag import vector_store as vs_mod

        class FailingVectorStore:
            def delete_by_document(self, document_id: int):
                pass

            def add_chunks(self, *args, **kwargs):
                raise RuntimeError("Simulated ChromaDB disk failure")

        monkeypatch.setattr("app.services.document_service.get_vector_store", lambda: FailingVectorStore())

        pdf_fail = _make_pdf_bytes("Another valid lecture page with enough text characters for extraction validation.")
        fail_up = client.post(
            f"/api/v1/courses/{course_id}/documents",
            files={"file": ("Fail_During_Vector.pdf", io.BytesIO(pdf_fail), "application/pdf")},
            headers=lec_headers,
        )
        assert fail_up.status_code == 500

        # Verify DB status via GET /documents?course_id=...
        docs_list = client.get(f"/api/v1/documents?course_id={course_id}", headers=lec_headers).json()
        failed_row = next(d for d in docs_list if d["file_name"] == "Fail_During_Vector.pdf")
        assert failed_row["status"] == "FAILED"
        assert failed_row["lifecycle_status"] == "failed"
        assert "Simulated ChromaDB disk failure" in (failed_row["error_message"] or "")
    finally:
        get_vector_store().delete_by_course(course_id=course_id)


def test_benchmark_normalization_alias_mapping_and_course_scope_warning(client):
    # 1. Unit assertions for filename normalization (uuid_ prefix + paths + case) and int page casting
    assert normalize_doc_name("uploads/course_1/0265a5e5_Software_Engineering_Requirements_CMU.pdf") == "software_engineering_requirements_cmu.pdf"
    assert normalize_page("2") == 2
    assert docs_match(
        "Software_Engineering_Requirements_CMU.pdf",
        "0265a5e5_software_engineering_requirements_cmu.pdf",
    )

    # Evaluator matches str page "2" == int page 2 and uuid-prefixed filename
    class StubRet:
        def retrieve(self, query: str, course_id: int, top_k: int = 4):
            return [
                RetrievedChunk(
                    text="Scrum Master facilitates events.",
                    doc_name="ab12cd34_Software_Engineering_Requirements_CMU.pdf",
                    document_id=1,
                    page_number=2,
                    chunk_index=0,
                    similarity_score=0.91,
                    token_count=5,
                )
            ]

    class StubGen:
        def generate(self, query: str, chunks):
            return {
                "text": "Scrum Master facilitates events [1].",
                "citations": [
                    {
                        "index": 1,
                        "document_name": chunks[0].doc_name,
                        "page_number": "2",
                    }
                ],
                "has_insufficient_info": False,
                "latency_ms": 1.0,
            }

    rep = BenchmarkEvaluator(retriever=StubRet(), generator=StubGen()).run_benchmark(
        test_dataset=[
            {
                "question_id": "Q_NORM",
                "question_text": "What does Scrum Master do?",
                "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
                "expected_page_number": "2",
                "is_unanswerable": False,
            }
        ],
        course_id=1,
        top_k=4,
    )
    assert rep.recall_at_k == 100.0
    assert rep.citation_accuracy == 100.0

    # 2. End-to-end API tests: SHA-256 renamed course (SE.pdf) + incompatible course warning + persisted RAG Config
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")

    # Update RAG config via Admin API
    cfg_res = client.put(
        "/api/v1/admin/rag-config",
        json={"cosine_threshold": 0.50, "top_k": 4, "chunk_size": 600},
        headers=adm_headers,
    )
    assert cfg_res.status_code == 200

    # Course A: renamed SE.pdf with identical SHA-256 to Software_Engineering_Requirements_CMU.pdf
    c_alias = client.post(
        "/api/v1/courses/",
        json={"course_code": "ACCEPT-TEST", "title": "Renamed Copy Verification"},
        headers=lec_headers,
    ).json()
    c_alias_id = c_alias["id"]

    # Course B: unrelated lecture PDF
    c_other = client.post(
        "/api/v1/courses/",
        json={"course_code": "OTHER-433", "title": "Process Quality Course"},
        headers=lec_headers,
    ).json()
    c_other_id = c_other["id"]

    try:
        sample_pdf_path = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
        with open(sample_pdf_path, "rb") as f:
            up_alias = client.post(
                f"/api/v1/courses/{c_alias_id}/documents",
                files={"file": ("SE.pdf", f, "application/pdf")},
                headers=lec_headers,
            )
        assert up_alias.status_code == 201

        other_pdf = _make_pdf_bytes(
            "Six Sigma DMAIC process improvement methodology focuses on defect reduction and statistical quality control."
        )
        up_other = client.post(
            f"/api/v1/courses/{c_other_id}/documents",
            files={"file": ("Six_Sigma_Notes.pdf", io.BytesIO(other_pdf), "application/pdf")},
            headers=lec_headers,
        )
        assert up_other.status_code == 201

        # Benchmark on Course A -> auto-maps SE.pdf via SHA-256, Citation > 0% matching Recall!
        eval_alias = client.post(f"/api/v1/evaluation/run?course_id={c_alias_id}", headers=adm_headers)
        assert eval_alias.status_code == 200
        a_rep = eval_alias.json()
        assert a_rep["dataset_compatible"] is True
        assert a_rep["recall_at_k"] >= 85.0
        assert a_rep["citation_accuracy"] >= 85.0
        assert "SE.pdf" in (a_rep["warning_message"] or "")
        assert a_rep["applied_top_k"] == 4
        assert a_rep["applied_cosine_threshold"] == 0.5

        # Benchmark on Course B -> incompatible dataset warning instead of misleading 0%
        eval_other = client.post(f"/api/v1/evaluation/run?course_id={c_other_id}", headers=adm_headers)
        assert eval_other.status_code == 200
        o_rep = eval_other.json()
        assert o_rep["dataset_compatible"] is False
        assert o_rep["total_questions"] == 0
        assert "Software_Engineering_Requirements_CMU.pdf" in o_rep["missing_reference_docs"]
        assert "chưa có bộ Ground-Truth riêng" in (o_rep["warning_message"] or "")
    finally:
        get_vector_store().delete_by_course(course_id=c_alias_id)
        get_vector_store().delete_by_course(course_id=c_other_id)
