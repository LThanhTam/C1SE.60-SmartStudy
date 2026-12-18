#!/usr/bin/env python3
"""
SmartStudy AI — Live End-to-End Pre-Flight Check (Production & Defense Readiness).

Executes 8 live HTTP checks against a running backend or Nginx reverse proxy:
  1. GET /api/v1/health (Database, ChromaDB, Storage, RAGConfig)
  2. Real login (Admin, Lecturer, Student), Profile PATCH + restore, RBAC 403 guards
  3. Admin provisions temp Lecturer -> logs in -> Admin deletes temp Lecturer
  4. Invalid enrollment code rejected -> Student enrolls with SS433C -> restored un-enrolled
  5. Upload sample_upload_lecture.pdf -> INDEXED -> /file (inline + Range) -> /pages/1/render (PNG) -> delete -> 404
  6. RAG Chat SSE Streaming: grounded answer with citations + trap question blocked by Guardrail -> cleanup
  7. Generate 20-question Quiz -> submit mix of right/wrong -> verify score & Study Advisor -> cleanup
  8. Run Live Benchmark (POST /api/v1/evaluation/run) on CMU-SE 450 (55+ questions)

Usage:
  python scripts/preflight_check.py --base-url http://127.0.0.1:8000
  python scripts/preflight_check.py --base-url http://localhost
"""

import argparse
import json
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx


REPO_ROOT = Path(__file__).resolve().parent.parent
DEMO_PDF_PATH = REPO_ROOT / "demo_assets" / "sample_upload_lecture.pdf"


def _auth_header(token: str) -> Dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _login(client: httpx.Client, email: str, password: str) -> Tuple[str, Dict[str, Any]]:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    if res.status_code != 200:
        raise AssertionError(f"Login failed for {email}: HTTP {res.status_code} - {res.text}")
    payload = res.json()
    return payload["access_token"], payload["user"]


def _parse_sse_events(client: httpx.Client, url: str, body: Dict[str, Any], headers: Dict[str, str]) -> List[Tuple[str, Dict[str, Any]]]:
    events: List[Tuple[str, Dict[str, Any]]] = []
    current_event = "message"
    data_lines: List[str] = []

    with client.stream("POST", url, json=body, headers=headers, timeout=90.0) as res:
        if res.status_code != 200:
            raw = res.read().decode("utf-8", errors="replace")
            raise AssertionError(f"SSE request failed: HTTP {res.status_code} - {raw}")

        for line in res.iter_lines():
            if line == "":
                if data_lines:
                    raw_data = "\n".join(data_lines)
                    try:
                        parsed = json.loads(raw_data)
                    except json.JSONDecodeError:
                        parsed = {"raw": raw_data}
                    events.append((current_event, parsed))
                current_event = "message"
                data_lines = []
                continue
            if line.startswith("event:"):
                current_event = line[6:].strip()
            elif line.startswith("data:"):
                data_lines.append(line[5:].strip())

        if data_lines:
            raw_data = "\n".join(data_lines)
            try:
                parsed = json.loads(raw_data)
            except json.JSONDecodeError:
                parsed = {"raw": raw_data}
            events.append((current_event, parsed))

    return events


def run_preflight(
    base_url: str,
    admin_email: str,
    admin_password: str,
    lecturer_email: str,
    lecturer_password: str,
    student_email: str,
    student_password: str,
) -> int:
    clean_base = base_url.rstrip("/")
    if not DEMO_PDF_PATH.exists():
        print(f"[FAIL] Demo PDF not found at {DEMO_PDF_PATH}. Run backend/scripts/prepare_defense_assets.py first.")
        return 1

    print(f"=== SmartStudy AI Pre-Flight Check ({clean_base}) ===")
    failures = 0

    with httpx.Client(base_url=clean_base, timeout=60.0) as client:
        # ------------------------------------------------------------------
        # Check 1: Healthcheck (Database + ChromaDB + Storage)
        # ------------------------------------------------------------------
        try:
            r_health = client.get("/api/v1/health")
            assert r_health.status_code == 200, f"Expected 200, got {r_health.status_code}: {r_health.text}"
            h = r_health.json()
            assert h["status"] == "healthy", f"Unexpected health status: {h}"
            assert h["components"]["database"]["status"] == "ok", f"DB error: {h['components']}"
            assert h["components"]["chromadb"]["status"] == "ok", f"ChromaDB error: {h['components']}"
            assert h["components"]["storage"]["status"] == "ok", f"Storage error: {h['components']}"
            print(
                f"[PASS] 1/8 Healthcheck OK (db={h['components']['database']['dialect']}, "
                f"chroma={h['components']['chromadb']['mode']}:{h['components']['chromadb']['vector_count']} vectors)"
            )
        except Exception as exc:
            print(f"[FAIL] 1/8 Healthcheck: {exc}")
            return 1

        # ------------------------------------------------------------------
        # Check 2: 3-Role Login, Profile Update & RBAC Escalation Guards
        # ------------------------------------------------------------------
        adm_tok, _ = _login(client, admin_email, admin_password)
        lec_tok, _ = _login(client, lecturer_email, lecturer_password)
        stu_tok, stu_user = _login(client, student_email, student_password)
        adm_hdr = _auth_header(adm_tok)
        lec_hdr = _auth_header(lec_tok)
        stu_hdr = _auth_header(stu_tok)

        orig_phone = stu_user.get("phone")
        try:
            patch_res = client.patch("/api/v1/users/me", json={"phone": "0905999888"}, headers=stu_hdr)
            assert patch_res.status_code == 200, f"PATCH /users/me failed: {patch_res.status_code}"
            assert patch_res.json()["phone"] == "0905999888"

            # Verify RBAC escalation blocks (403)
            assert client.get("/api/v1/admin/users", headers=stu_hdr).status_code == 403, "Student accessed /admin/users!"
            assert client.get("/api/v1/admin/users", headers=lec_hdr).status_code == 403, "Lecturer accessed /admin/users!"

            courses_lec = client.get("/api/v1/courses/", headers=lec_hdr).json()
            c450 = next((c for c in courses_lec if c["course_code"] == "CMU-SE 450"), None)
            c433 = next((c for c in courses_lec if c["course_code"] == "CMU-SE 433"), None)
            assert c450 is not None and c433 is not None, "Missing seeded CMU-SE 450 or CMU-SE 433 courses"

            assert client.post(f"/api/v1/evaluation/run?course_id={c450['id']}", headers=stu_hdr).status_code == 403
            with open(DEMO_PDF_PATH, "rb") as f_up:
                stu_up = client.post(
                    "/api/v1/documents/upload",
                    data={"course_id": str(c450["id"])},
                    files={"file": ("blocked.pdf", f_up, "application/pdf")},
                    headers=stu_hdr,
                )
            assert stu_up.status_code == 403, f"Student upload should be 403, got {stu_up.status_code}"
            print("[PASS] 2/8 3-Role Auth, Profile Update & RBAC Escalation Guards (403)")
        except Exception as exc:
            failures += 1
            print(f"[FAIL] 2/8 Auth & RBAC: {exc}")
        finally:
            client.patch("/api/v1/users/me", json={"phone": orig_phone}, headers=stu_hdr)

        # ------------------------------------------------------------------
        # Check 3: Admin Lecturer Provisioning -> Login -> Cleanup
        # ------------------------------------------------------------------
        temp_lec_id: Optional[str] = None
        temp_email = f"preflight_lec_{uuid.uuid4().hex[:6]}@duytan.edu.vn"
        try:
            create_res = client.post(
                "/api/v1/admin/users",
                json={
                    "email": temp_email,
                    "full_name": "Giảng viên Kiểm thử Preflight",
                    "password": "Password@123",
                    "role": "LECTURER",
                },
                headers=adm_hdr,
            )
            assert create_res.status_code == 201, f"Create lecturer failed: {create_res.status_code} {create_res.text}"
            temp_lec_id = create_res.json()["id"]
            temp_tok, _ = _login(client, temp_email, "Password@123")
            me_res = client.get("/api/v1/auth/me", headers=_auth_header(temp_tok))
            assert me_res.status_code == 200 and me_res.json()["role"]["name"] == "LECTURER"
            print("[PASS] 3/8 Admin Lecturer Provisioning & Verification (+ cleanup)")
        except Exception as exc:
            failures += 1
            print(f"[FAIL] 3/8 Admin Lecturer Provisioning: {exc}")
        finally:
            if temp_lec_id:
                del_u = client.delete(f"/api/v1/admin/users/{temp_lec_id}", headers=adm_hdr)
                if del_u.status_code != 200:
                    failures += 1
                    print(f"[FAIL] 3/8 Cleanup temp lecturer failed: {del_u.status_code} {del_u.text}")

        # ------------------------------------------------------------------
        # Check 4: Enrollment Code Validation & Live Join + Restore
        # ------------------------------------------------------------------
        enrolled_for_test = False
        try:
            bad_enr = client.post("/api/v1/courses/enroll", json={"enrollment_code": "BAD999"}, headers=stu_hdr)
            assert bad_enr.status_code == 404, f"Expected 404 for invalid enroll code, got {bad_enr.status_code}"

            ok_enr = client.post("/api/v1/courses/enroll", json={"enrollment_code": "SS433C"}, headers=stu_hdr)
            assert ok_enr.status_code == 200, f"Enroll SS433C failed: {ok_enr.status_code} {ok_enr.text}"
            enrolled_for_test = True
            print("[PASS] 4/8 Enrollment Code Reject (404) & SS433C Join (+ restored for live demo)")
        except Exception as exc:
            failures += 1
            print(f"[FAIL] 4/8 Enrollment Flow: {exc}")
        finally:
            if enrolled_for_test:
                rem = client.delete(
                    f"/api/v1/courses/{c433['id']}/students/{stu_user['id']}",
                    headers=lec_hdr,
                )
                if rem.status_code != 200:
                    failures += 1
                    print(f"[FAIL] 4/8 Failed restoring student enrollment state: {rem.status_code}")

        # ------------------------------------------------------------------
        # Check 5: PDF Upload -> INDEXED -> Full PDF File/Range + PNG Render -> Delete -> 404
        # ------------------------------------------------------------------
        uploaded_doc_id: Optional[int] = None
        try:
            with open(DEMO_PDF_PATH, "rb") as f_pdf:
                up = client.post(
                    f"/api/v1/courses/{c450['id']}/documents",
                    files={"file": ("sample_upload_lecture.pdf", f_pdf, "application/pdf")},
                    headers=lec_hdr,
                )
            assert up.status_code == 201, f"Upload failed: {up.status_code} {up.text}"
            up_data = up.json()
            uploaded_doc_id = up_data["id"]
            assert up_data["lifecycle_status"] == "indexed"
            assert up_data["total_pages"] > 0 and up_data["total_chunks"] > 0

            # Full PDF inline stream + HTTP Range
            r_file = client.get(f"/api/v1/documents/{uploaded_doc_id}/file", headers=stu_hdr)
            assert r_file.status_code == 200
            assert r_file.headers["content-type"].startswith("application/pdf")
            assert "inline" in r_file.headers.get("content-disposition", "").lower()
            assert r_file.content.startswith(b"%PDF-")

            r_range = client.get(
                f"/api/v1/documents/{uploaded_doc_id}/file",
                headers={**stu_hdr, "Range": "bytes=0-511"},
            )
            assert r_range.status_code in (200, 206) and r_range.content.startswith(b"%PDF-")

            # Full page text + PyMuPDF PNG render fallback
            r_txt = client.get(f"/api/v1/documents/{uploaded_doc_id}/pages/1", headers=stu_hdr)
            assert r_txt.status_code == 200 and r_txt.json()["char_count"] > 0

            r_png = client.get(f"/api/v1/documents/{uploaded_doc_id}/pages/1/render?dpi=150", headers=stu_hdr)
            assert r_png.status_code == 200
            assert r_png.headers["content-type"] == "image/png"
            assert r_png.content[:8] == b"\x89PNG\r\n\x1a\n"
            print("[PASS] 5/8 PDF Lifecycle: Upload -> INDEXED -> Inline/Range PDF & PNG Render -> Clean Delete")
        except Exception as exc:
            failures += 1
            print(f"[FAIL] 5/8 PDF Lifecycle & Viewer: {exc}")
        finally:
            if uploaded_doc_id is not None:
                d_res = client.delete(f"/api/v1/documents/{uploaded_doc_id}", headers=lec_hdr)
                if d_res.status_code != 204:
                    failures += 1
                    print(f"[FAIL] 5/8 Cleanup uploaded doc failed: {d_res.status_code}")
                else:
                    gone = client.get(f"/api/v1/documents/{uploaded_doc_id}", headers=lec_hdr)
                    if gone.status_code != 404:
                        failures += 1
                        print(f"[FAIL] 5/8 Expected 404 after delete, got {gone.status_code}")

        # ------------------------------------------------------------------
        # Check 6: RAG Chat SSE Streaming + Anti-Hallucination Guardrail
        # ------------------------------------------------------------------
        temp_sess_id: Optional[str] = None
        try:
            docs_450 = client.get(f"/api/v1/courses/{c450['id']}/documents", headers=stu_hdr).json()
            indexed_ids = [d["id"] for d in docs_450 if d.get("lifecycle_status") == "indexed"]
            assert len(indexed_ids) >= 3, f"Expected >= 3 indexed docs in CMU-SE 450, got {len(indexed_ids)}"

            s_res = client.post(
                f"/api/v1/courses/{c450['id']}/chat-sessions",
                json={"title": "[PREFLIGHT] Temp RAG Check"},
                headers=stu_hdr,
            )
            assert s_res.status_code == 201
            temp_sess_id = s_res.json()["id"]

            # 6a. Grounded SSE query
            evs_ok = _parse_sse_events(
                client,
                f"/api/v1/chat-sessions/{temp_sess_id}/query/stream",
                {"query": "Product Owner trong mô hình Scrum có nhiệm vụ gì?", "selected_document_ids": indexed_ids},
                stu_hdr,
            )
            ev_names = [e[0] for e in evs_ok]
            assert "start" in ev_names and "token" in ev_names and "done" in ev_names, f"Missing SSE events: {ev_names}"
            done_ok = next(p for name, p in evs_ok if name == "done")
            assert done_ok["has_insufficient_info"] is False
            assert len(done_ok["citations"]) >= 1
            assert done_ok["citations"][0].get("document_id") and done_ok["citations"][0].get("page_number")

            # 6b. Out-of-scope trap SSE query
            evs_trap = _parse_sse_events(
                client,
                f"/api/v1/chat-sessions/{temp_sess_id}/query/stream",
                {"query": "Giá vàng hôm nay trên thị trường Việt Nam là bao nhiêu?", "selected_document_ids": indexed_ids},
                stu_hdr,
            )
            done_trap = next(p for name, p in evs_trap if name == "done")
            assert done_trap["has_insufficient_info"] is True, f"Trap failed guardrail: {done_trap}"
            assert done_trap["citations"] == []
            print("[PASS] 6/8 RAG Chat SSE Streaming (Grounded Citations + Guardrail Trap Blocked)")
        except Exception as exc:
            failures += 1
            print(f"[FAIL] 6/8 RAG Chat SSE Streaming: {exc}")
        finally:
            if temp_sess_id:
                client.delete(f"/api/v1/chat-sessions/{temp_sess_id}", headers=stu_hdr)

        # ------------------------------------------------------------------
        # Check 7: 20-Question Quiz Generation -> Submit -> Study Advisor -> Cleanup
        # ------------------------------------------------------------------
        temp_quiz_id: Optional[int] = None
        try:
            docs_450 = client.get(f"/api/v1/courses/{c450['id']}/documents", headers=stu_hdr).json()
            indexed_ids = [d["id"] for d in docs_450 if d.get("lifecycle_status") == "indexed"]

            q_gen = client.post(
                "/api/v1/quizzes/generate",
                json={
                    "course_id": c450["id"],
                    "selected_document_ids": indexed_ids,
                    "num_questions": 20,
                    "difficulty": "mixed",
                    "title": "[PREFLIGHT] Quiz 20 câu tạm",
                },
                headers=stu_hdr,
            )
            assert q_gen.status_code == 201, f"Quiz generate failed: {q_gen.status_code} {q_gen.text}"
            q_data = q_gen.json()
            temp_quiz_id = q_data["id"]
            questions = q_data["questions"]
            assert len(questions) == 20, f"Expected 20 questions, got {len(questions)}"

            # Submit alternating options so there are both correct and wrong answers
            sub_answers = [
                {"question_id": q["id"], "selected_option": ["A", "B", "C", "D"][idx % 4]}
                for idx, q in enumerate(questions)
            ]
            sub_res = client.post(
                f"/api/v1/quizzes/{temp_quiz_id}/submit",
                json={"answers": sub_answers, "duration_seconds": 180},
                headers=stu_hdr,
            )
            assert sub_res.status_code == 200, f"Quiz submit failed: {sub_res.status_code} {sub_res.text}"
            sub_data = sub_res.json()
            assert sub_data["total_questions"] == 20
            assert 0.0 <= sub_data["score_scale_10"] <= 10.0
            advice = sub_data.get("study_advice") or {}
            assert advice.get("overall_summary")
            if sub_data["wrong_count"] > 0:
                weak = advice.get("weak_topics") or []
                assert len(weak) >= 1, f"Expected non-empty weak_topics, got {advice}"
                assert len(weak[0].get("documents_and_pages") or []) >= 1, f"Missing documents_and_pages in {weak[0]}"
                pages_detail = weak[0].get("pages_detail") or []
                assert len(pages_detail) >= 1 and len(pages_detail[0].get("pages") or []) >= 1, (
                    f"Missing pages_detail in {weak[0]}"
                )
            print(
                f"[PASS] 7/8 Quiz 20 Questions + Grading ({sub_data['score']}/20, "
                f"{sub_data['score_scale_10']}/10) + Study Advisor"
            )
        except Exception as exc:
            failures += 1
            print(f"[FAIL] 7/8 Quiz & Study Advisor: {exc}")
        finally:
            if temp_quiz_id is not None:
                client.delete(f"/api/v1/quizzes/{temp_quiz_id}", headers=stu_hdr)

        # ------------------------------------------------------------------
        # Check 8: Live Benchmark (55+ Questions on CMU-SE 450)
        # ------------------------------------------------------------------
        try:
            ev_res = client.post(f"/api/v1/evaluation/run?course_id={c450['id']}", headers=adm_hdr)
            assert ev_res.status_code == 200, f"Benchmark failed: {ev_res.status_code} {ev_res.text}"
            rep = ev_res.json()
            assert rep["dataset_compatible"] is True, f"Dataset incompatible: {rep.get('warning_message')}"
            assert rep["total_questions"] >= 50, f"Expected >=50 questions, got {rep['total_questions']}"
            assert rep["recall_at_k"] >= 85.0, f"Recall too low: {rep['recall_at_k']}%"
            assert rep["citation_accuracy"] >= 90.0, f"Citation accuracy too low: {rep['citation_accuracy']}%"
            assert rep["hallucination_rate"] <= 5.0, f"Hallucination too high: {rep['hallucination_rate']}%"
            assert rep["unanswerable_detection_rate"] >= 90.0, f"Trap detection too low: {rep['unanswerable_detection_rate']}%"
            print(
                f"[PASS] 8/8 Live Benchmark ({rep['total_questions']} Qs): "
                f"Recall@K={rep['recall_at_k']}% | Citation={rep['citation_accuracy']}% | "
                f"Hallucination={rep['hallucination_rate']}% | Trap={rep['unanswerable_detection_rate']}%"
            )
        except Exception as exc:
            failures += 1
            print(f"[FAIL] 8/8 Live Benchmark: {exc}")

    print("\n=== Pre-Flight Summary ===")
    if failures == 0:
        print("RESULT: ALL 8/8 CHECKS PASSED — READY FOR DEPLOY & DEFENSE")
        return 0
    print(f"RESULT: {failures} CHECK(S) FAILED")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="SmartStudy AI live pre-flight verification")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="Target backend or Nginx base URL")
    parser.add_argument("--admin-email", default="admin@duytan.edu.vn")
    parser.add_argument("--admin-password", default="Admin@123456")
    parser.add_argument("--lecturer-email", default="lecturer@duytan.edu.vn")
    parser.add_argument("--lecturer-password", default="Password@123")
    parser.add_argument("--student-email", default="student@duytan.edu.vn")
    parser.add_argument("--student-password", default="Password@123")
    args = parser.parse_args()

    return run_preflight(
        base_url=args.base_url,
        admin_email=args.admin_email,
        admin_password=args.admin_password,
        lecturer_email=args.lecturer_email,
        lecturer_password=args.lecturer_password,
        student_email=args.student_email,
        student_password=args.student_password,
    )


if __name__ == "__main__":
    raise SystemExit(main())
