import io
import pymupdf

from app.rag.vector_store import get_vector_store


def _auth_headers(client, email: str, password: str) -> dict:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def _make_pdf_bytes() -> bytes:
    doc = pymupdf.open()
    for idx in range(2):
        page = doc.new_page()
        page.insert_textbox(
            pymupdf.Rect(40, 40, 550, 780),
            f"Page {idx + 1}: Software Architecture and RAG grounding verification lecture material.",
            fontsize=11,
        )
    data = doc.tobytes()
    doc.close()
    return data


def test_detailed_v1_health_endpoint(client):
    res = client.get("/api/v1/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["components"]["database"]["status"] == "ok"
    assert data["components"]["chromadb"]["status"] == "ok"
    assert data["components"]["storage"]["status"] == "ok"
    assert "cosine_threshold" in data["rag_config"]
    assert "top_k" in data["rag_config"]


def test_pdf_inline_file_range_and_pymupdf_png_render(client):
    lec_headers = _auth_headers(client, "lecturer1@duytan.edu.vn", "Password@123")
    stu_headers = _auth_headers(client, "student1@duytan.edu.vn", "Password@123")
    adm_headers = _auth_headers(client, "admin@smartstudy.edu.vn", "Admin@123456")

    # Create isolated outsider student
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "outsider_pdf_render@duytan.edu.vn",
            "full_name": "Outsider Render",
            "password": "Password@123",
            "role_name": "STUDENT",
        },
    )
    out_headers = _auth_headers(client, "outsider_pdf_render@duytan.edu.vn", "Password@123")

    c_res = client.post(
        "/api/v1/courses/",
        json={"course_code": "CMU-PDF-VIEW", "title": "PDF Viewer Test Course"},
        headers=lec_headers,
    )
    assert c_res.status_code == 201
    course_id = c_res.json()["id"]
    enroll_code = c_res.json()["enrollment_code"]

    assert client.post("/api/v1/courses/enroll", json={"enrollment_code": enroll_code}, headers=stu_headers).status_code == 200

    up_res = client.post(
        f"/api/v1/courses/{course_id}/documents",
        files={"file": ("Viewer_Slides.pdf", io.BytesIO(_make_pdf_bytes()), "application/pdf")},
        headers=lec_headers,
    )
    assert up_res.status_code == 201
    doc_id = up_res.json()["id"]

    try:
        # 1. /file & /preview inline PDF + HTTP Range check
        for path in (f"/api/v1/documents/{doc_id}/file", f"/api/v1/documents/{doc_id}/preview"):
            res = client.get(path, headers=stu_headers)
            assert res.status_code == 200
            assert res.headers["content-type"].startswith("application/pdf")
            assert res.headers["content-disposition"].lower().startswith("inline")
            assert res.content.startswith(b"%PDF-")

            range_res = client.get(path, headers={**stu_headers, "Range": "bytes=0-127"})
            assert range_res.status_code in (200, 206)
            assert range_res.content.startswith(b"%PDF-")

        # 2. /pages/{n}/render -> crisp PNG image with X-Total-Pages header
        png_res = client.get(f"/api/v1/documents/{doc_id}/pages/2/render?dpi=120", headers=stu_headers)
        assert png_res.status_code == 200
        assert png_res.headers["content-type"] == "image/png"
        assert png_res.headers.get("x-total-pages") == "2"
        assert png_res.content[:8] == b"\x89PNG\r\n\x1a\n"

        # 3. Out of range / invalid page numbers
        assert client.get(f"/api/v1/documents/{doc_id}/pages/99/render", headers=stu_headers).status_code == 404
        assert client.get(f"/api/v1/documents/{doc_id}/pages/0/render", headers=stu_headers).status_code == 400

        # 4. Unauthenticated (401) & unenrolled outsider (403)
        assert client.get(f"/api/v1/documents/{doc_id}/file").status_code == 401
        assert client.get(f"/api/v1/documents/{doc_id}/pages/1/render").status_code == 401
        assert client.get(f"/api/v1/documents/{doc_id}/file", headers=out_headers).status_code == 403
        assert client.get(f"/api/v1/documents/{doc_id}/pages/1/render", headers=out_headers).status_code == 403

        # 5. Admin delete temporary user cleanly
        users = client.get("/api/v1/admin/users?search=outsider_pdf_render", headers=adm_headers).json()
        assert len(users) == 1
        del_res = client.delete(f"/api/v1/admin/users/{users[0]['id']}", headers=adm_headers)
        assert del_res.status_code == 200
    finally:
        get_vector_store().delete_by_course(course_id=course_id)
