#!/usr/bin/env python3
"""
SmartStudy AI — Rich & Idempotent Capstone Defense / Production Seed Script.

Seeds realistic, visually rich academic data across:
  - 15 users (2 Admins, 3 Lecturers, 10 Students with DTU MSSV)
  - 3 CMU-SE courses (SS450A, SS403B, SS433C; main demo student un-enrolled in SS433C)
  - 8 curated academic PDFs ingested through the full PageTrackedExtractor -> ChromaDB pipeline
  - 14 grounded RAG chat sessions (including guardrail trap example)
  - 7 lecturer-authored quizzes (20–25 questions) & 36+ graded attempts spanning all 4 grade buckets

Usage:
  python backend/scripts/seed_defense_data.py            # Idempotent seed (safe to re-run)
  python backend/scripts/seed_defense_data.py --reset    # Wipe all app tables, ChromaDB & uploads, then seed fresh
"""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import os
import shutil
import sys
import uuid
from pathlib import Path
from typing import Dict, List, Tuple


def _bootstrap_backend_env() -> Path:
    script_dir = Path(__file__).resolve().parent
    backend_dir = script_dir.parent
    if str(backend_dir) not in sys.path:
        sys.path.insert(0, str(backend_dir))
    os.chdir(backend_dir)
    return backend_dir


BACKEND_DIR = _bootstrap_backend_env()

from app.config import settings  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models.chat import ChatMessage, ChatSession  # noqa: E402
from app.models.course import Course, CourseEnrollment  # noqa: E402
from app.models.document import Document, DocumentChunk, DocumentStatus  # noqa: E402
from app.models.quiz import Quiz, QuizAttempt, QuizAttemptAnswer, QuizQuestion  # noqa: E402
from app.models.rag_config import RAGConfig  # noqa: E402
from app.models.role import Role, RoleEnum  # noqa: E402
from app.models.user import User  # noqa: E402
from app.rag.vector_store import get_vector_store  # noqa: E402
from app.schemas.chat import ChatQueryRequest  # noqa: E402
from app.schemas.quiz import PracticeQuizGenerateRequest, QuizAnswerSubmissionItem, QuizSubmitRequest  # noqa: E402
from app.services.chat_service import ChatService  # noqa: E402
from app.services.document_service import DocumentService  # noqa: E402
from app.services.quiz_service import QuizService  # noqa: E402
from app.services.rag_config_service import RAGConfigService  # noqa: E402


DEFENSE_USERS = [
    # 2 Admins
    {
        "email": "admin@duytan.edu.vn",
        "password": "Admin@123456",
        "full_name": "Quản trị viên Hệ thống",
        "role": RoleEnum.ADMIN.value,
        "student_code": None,
        "phone": "02363650403",
        "department": "Trung tâm CNTT — Đại học Duy Tân",
    },
    {
        "email": "admin.academic@duytan.edu.vn",
        "password": "Admin@123456",
        "full_name": "Phòng Đào tạo — Quản trị Học vụ",
        "role": RoleEnum.ADMIN.value,
        "student_code": None,
        "phone": "02363827111",
        "department": "Phòng Đào tạo Đại học — ĐH Duy Tân",
    },
    # 3 Lecturers
    {
        "email": "lecturer@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "TS. Hong Soon Goo",
        "role": RoleEnum.LECTURER.value,
        "student_code": None,
        "phone": "0905001122",
        "department": "Khoa Công nghệ Phần mềm — CMU",
    },
    {
        "email": "lecturer2@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "ThS. Nguyễn Trung Thuận",
        "role": RoleEnum.LECTURER.value,
        "student_code": None,
        "phone": "0905558758",
        "department": "Khoa Công nghệ Phần mềm — CMU",
    },
    {
        "email": "lecturer3@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "TS. Trần Kim Sanh",
        "role": RoleEnum.LECTURER.value,
        "student_code": None,
        "phone": "0987409464",
        "department": "Viện Đào tạo Quốc tế — CMU",
    },
    # 10 Students (CMU-SE K28)
    {
        "email": "student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Lê Thanh Tâm",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211101234",
        "phone": "0905110001",
        "department": "CMU-SE K28",
    },
    {
        "email": "nguyet.student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Nguyễn Thị Ánh Nguyệt",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211102345",
        "phone": "0905110002",
        "department": "CMU-SE K28",
    },
    {
        "email": "trinh.student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Trần Thị Tuyết Trinh",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211103456",
        "phone": "0905110003",
        "department": "CMU-SE K28",
    },
    {
        "email": "khang.student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Phạm Minh Khang",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211104567",
        "phone": "0905110004",
        "department": "CMU-SE K28",
    },
    {
        "email": "huy.student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Võ Quốc Huy",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211105678",
        "phone": "0905110005",
        "department": "CMU-SE K28",
    },
    {
        "email": "linh.student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Đặng Thùy Linh",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211106789",
        "phone": "0905110006",
        "department": "CMU-SE K28",
    },
    {
        "email": "bao.student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Hoàng Gia Bảo",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211107890",
        "phone": "0905110007",
        "department": "CMU-SE K28",
    },
    {
        "email": "thao.student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Bùi Phương Thảo",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211108901",
        "phone": "0905110008",
        "department": "CMU-SE K28",
    },
    {
        "email": "nam.student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Ngô Hải Nam",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211109012",
        "phone": "0905110009",
        "department": "CMU-SE K28",
    },
    {
        "email": "vy.student@duytan.edu.vn",
        "password": "Password@123",
        "full_name": "Phan Khánh Vy",
        "role": RoleEnum.STUDENT.value,
        "student_code": "28211109123",
        "phone": "0905110010",
        "department": "CMU-SE K28",
    },
]

DEFENSE_COURSES = [
    {
        "course_code": "CMU-SE 450",
        "title": "Capstone Project 1 — Software Engineering",
        "description": "Đồ án tốt nghiệp chuyên ngành Kỹ thuật Phần mềm chuẩn CMU. Ứng dụng kiến trúc RAG chống ảo giác và sinh đề thi tự động.",
        "semester": "Học kỳ 1 - 2026",
        "enrollment_code": "SS450A",
        "creator_email": "lecturer@duytan.edu.vn",
        "enrolled_emails": [
            "student@duytan.edu.vn",
            "nguyet.student@duytan.edu.vn",
            "trinh.student@duytan.edu.vn",
            "khang.student@duytan.edu.vn",
            "huy.student@duytan.edu.vn",
            "linh.student@duytan.edu.vn",
            "bao.student@duytan.edu.vn",
            "thao.student@duytan.edu.vn",
            "nam.student@duytan.edu.vn",
            "vy.student@duytan.edu.vn",
        ],
        "pdfs": [
            ("Software_Engineering_Requirements_CMU.pdf", "Giáo trình Kỹ thuật Yêu cầu & Scrum CMU"),
            ("CMU_SE450_System_Design_and_Deployment.pdf", "Thiết kế Hệ thống & Triển khai Production"),
            ("CMU_SE450_AI_RAG_and_Prompt_Engineering.pdf", "Kiến trúc AI RAG & Kỹ thuật Prompt"),
        ],
    },
    {
        "course_code": "CMU-SE 403",
        "title": "Software Architecture & Design",
        "description": "Kiến trúc phần mềm hướng thuộc tính chất lượng (Quality Attributes), Architectural Drivers và mẫu thiết kế hệ thống phân tán.",
        "semester": "Học kỳ 1 - 2026",
        "enrollment_code": "SS403B",
        "creator_email": "lecturer@duytan.edu.vn",
        "enrolled_emails": [
            "student@duytan.edu.vn",
            "nguyet.student@duytan.edu.vn",
            "trinh.student@duytan.edu.vn",
            "khang.student@duytan.edu.vn",
            "huy.student@duytan.edu.vn",
            "linh.student@duytan.edu.vn",
            "bao.student@duytan.edu.vn",
            "thao.student@duytan.edu.vn",
        ],
        "pdfs": [
            ("CMU_SE403_Lecture_1_Introduction.pdf", "Lecture 1 — Software Architecture Introduction"),
            ("CMU_SE403_Lecture_2_SA_Drivers.pdf", "Lecture 2 — Architectural Drivers & Quality Attributes"),
        ],
    },
    {
        "course_code": "CMU-SE 433",
        "title": "Software Process Quality Management",
        "description": "Quản lý quy trình và đảm bảo chất lượng phần mềm theo chuẩn CMMI, ISO 9001 và Six Sigma.",
        "semester": "Học kỳ 1 - 2026",
        "enrollment_code": "SS433C",
        "creator_email": "lecturer@duytan.edu.vn",
        # Deliberately keep student@duytan.edu.vn UN-ENROLLED so live enrollment with SS433C works during defense!
        "enrolled_emails": [
            "nguyet.student@duytan.edu.vn",
            "trinh.student@duytan.edu.vn",
            "khang.student@duytan.edu.vn",
            "huy.student@duytan.edu.vn",
            "linh.student@duytan.edu.vn",
            "nam.student@duytan.edu.vn",
            "vy.student@duytan.edu.vn",
        ],
        "pdfs": [
            ("CMU_SE433_Lecture_1_Introduction.pdf", "Lecture 1 — Process & Quality Management Overview"),
            ("CMU_SE433_Lecture_4_CMMI.pdf", "Lecture 4 — Process Improvement & CMMI"),
            ("CMU_SE433_Lecture_7_ISO_9000.pdf", "Lecture 7 — ISO 9000 Quality Management Standards"),
        ],
    },
]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _reset_all_data() -> None:
    print("Resetting relational DB, ChromaDB vector store, and upload directories...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        db.query(QuizAttemptAnswer).delete()
        db.query(QuizAttempt).delete()
        db.query(QuizQuestion).delete()
        db.query(Quiz).delete()
        db.query(ChatMessage).delete()
        db.query(ChatSession).delete()
        db.query(DocumentChunk).delete()
        db.query(Document).delete()
        db.query(CourseEnrollment).delete()
        db.query(Course).delete()
        db.query(User).delete()
        db.query(RAGConfig).delete()
        db.commit()
    finally:
        db.close()

    vs = get_vector_store()
    try:
        vs.client.delete_collection("smartstudy_course_chunks")
        vs.collection = vs.client.get_or_create_collection(
            name="smartstudy_course_chunks",
            metadata={"hnsw:space": "cosine"},
        )
    except Exception:
        ids, _ = vs.get_all_metadatas()
        if ids:
            vs.collection.delete(ids=ids)

    for folder in (Path(settings.UPLOAD_DIR), BACKEND_DIR / "data" / "uploaded_pdfs"):
        if folder.exists():
            shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


def _ensure_roles_and_rag_config(db) -> Dict[str, Role]:
    Base.metadata.create_all(bind=engine)
    roles_map: Dict[str, Role] = {}
    descriptions = {
        RoleEnum.ADMIN.value: "Full administrative privileges across platform",
        RoleEnum.LECTURER.value: "Upload documents, manage courses, create quizzes",
        RoleEnum.STUDENT.value: "Enrolled learner, queries documents, takes quizzes",
    }
    for r_enum in RoleEnum:
        role = db.query(Role).filter(Role.name == r_enum.value).first()
        if not role:
            role = Role(name=r_enum.value, description=descriptions[r_enum.value])
            db.add(role)
            db.commit()
            db.refresh(role)
        roles_map[r_enum.value] = role

    cfg = db.query(RAGConfig).filter(RAGConfig.id == 1).first()
    if not cfg:
        cfg = RAGConfig(
            id=1,
            cosine_threshold=0.50,
            top_k=4,
            chunk_size=600,
            chunk_overlap=100,
        )
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    RAGConfigService._sync_settings(cfg)
    return roles_map


def _ensure_users(db, roles_map: Dict[str, Role]) -> Dict[str, User]:
    users_by_email: Dict[str, User] = {}
    now = datetime.now(timezone.utc)
    for idx, spec in enumerate(DEFENSE_USERS):
        email = spec["email"].lower()
        user = db.query(User).filter(User.email == email).first()
        if not user:
            user = User(
                email=email,
                full_name=spec["full_name"],
                hashed_password=get_password_hash(spec["password"]),
                student_code=spec["student_code"],
                phone=spec.get("phone"),
                department=spec["department"],
                role_id=roles_map[spec["role"]].id,
                is_active=True,
                created_at=now - timedelta(days=30 - idx),
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        users_by_email[email] = user
    return users_by_email


def _ensure_courses_and_documents(
    db,
    users: Dict[str, User],
) -> Tuple[Dict[str, Course], Dict[str, List[Document]]]:
    courses_by_code: Dict[str, Course] = {}
    docs_by_code: Dict[str, List[Document]] = {}
    sample_dir = BACKEND_DIR / "data" / "sample_pdfs"
    now = datetime.now(timezone.utc)

    for c_idx, c_spec in enumerate(DEFENSE_COURSES):
        code = c_spec["course_code"]
        creator = users[c_spec["creator_email"]]
        course = db.query(Course).filter(Course.course_code == code).first()
        if not course:
            course = Course(
                course_code=code,
                title=c_spec["title"],
                description=c_spec["description"],
                semester=c_spec["semester"],
                enrollment_code=c_spec["enrollment_code"],
                creator_id=creator.id,
            )
            db.add(course)
            db.commit()
            db.refresh(course)
        elif course.enrollment_code != c_spec["enrollment_code"]:
            course.enrollment_code = c_spec["enrollment_code"]
            db.commit()
            db.refresh(course)
        courses_by_code[code] = course

        # Staggered student enrollments
        for s_idx, stu_email in enumerate(c_spec["enrolled_emails"]):
            stu = users[stu_email]
            exists = db.query(CourseEnrollment).filter(
                CourseEnrollment.course_id == course.id,
                CourseEnrollment.user_id == stu.id,
            ).first()
            if not exists:
                db.add(
                    CourseEnrollment(
                        course_id=course.id,
                        user_id=stu.id,
                        enrolled_at=now - timedelta(days=max(1, 20 - s_idx - c_idx)),
                    )
                )
                db.commit()

        # Real PDF ingestion
        course_docs: List[Document] = []
        for pdf_name, doc_title in c_spec["pdfs"]:
            src_pdf = sample_dir / pdf_name
            if not src_pdf.exists():
                raise FileNotFoundError(
                    f"Sample PDF missing: {src_pdf}. Run backend/scripts/prepare_defense_assets.py first."
                )

            file_hash = _sha256(src_pdf)
            existing_doc = db.query(Document).filter(
                Document.course_id == course.id,
                Document.file_hash == file_hash,
            ).first() or db.query(Document).filter(
                Document.course_id == course.id,
                Document.file_name == pdf_name,
            ).first()

            if (
                existing_doc
                and existing_doc.status == DocumentStatus.INDEXED
                and DocumentService.resolve_physical_file_path(existing_doc)
                and int(existing_doc.total_chunks or 0) > 0
            ):
                course_docs.append(existing_doc)
                continue

            upload_root = os.path.abspath(settings.UPLOAD_DIR)
            course_dir = os.path.join(upload_root, f"course_{course.id}")
            os.makedirs(course_dir, exist_ok=True)
            dest_path = os.path.join(course_dir, f"{uuid.uuid4().hex[:12]}_{pdf_name}")
            shutil.copy2(src_pdf, dest_path)

            if existing_doc:
                existing_doc.file_path = dest_path
                existing_doc.file_size = os.path.getsize(dest_path)
                existing_doc.file_hash = file_hash
                doc_obj = existing_doc
                db.commit()
                db.refresh(doc_obj)
            else:
                doc_obj = Document(
                    course_id=course.id,
                    uploader_id=creator.id,
                    title=doc_title,
                    file_name=pdf_name,
                    file_path=dest_path,
                    file_size=os.path.getsize(dest_path),
                    file_hash=file_hash,
                    mime_type="application/pdf",
                    status=DocumentStatus.UPLOADING,
                )
                db.add(doc_obj)
                db.commit()
                db.refresh(doc_obj)

            doc_obj = DocumentService._run_ingestion_pipeline(db=db, doc=doc_obj)
            course_docs.append(doc_obj)
        docs_by_code[code] = course_docs

    return courses_by_code, docs_by_code


def _ensure_chat_sessions(
    db,
    courses: Dict[str, Course],
    users: Dict[str, User],
    docs_by_code: Dict[str, List[Document]],
) -> None:
    now = datetime.now(timezone.utc)
    # (course_code, user_email, days_ago, title, queries)
    plans = [
        # Main demo student (CMU-SE 450 - 4 rich sessions)
        (
            "CMU-SE 450",
            "student@duytan.edu.vn",
            1,
            "Kiến trúc RAG & Chống ảo giác",
            [
                "Nguyên lý hoạt động cơ bản của hệ thống RAG gồm những bước nào?",
                "Bộ lọc GENERIC_FRAMING_BIGRAMS trong Guardrail chống ảo giác hoạt động ra sao?",
            ],
        ),
        (
            "CMU-SE 450",
            "student@duytan.edu.vn",
            3,
            "Yêu cầu phần mềm & Agile Scrum",
            [
                "Product Owner trong mô hình Scrum có nhiệm vụ gì?",
                "Yêu cầu phi chức năng (Non-Functional Requirement) gồm những tiêu chuẩn chất lượng nào?",
            ],
        ),
        (
            "CMU-SE 450",
            "student@duytan.edu.vn",
            5,
            "Thiết kế PostgreSQL, Docker & Nginx",
            [
                "Kiến trúc Docker Compose Production (docker-compose.prod.yml) gồm những dịch vụ container nào?",
                "Cơ chế thu hồi JWT token bằng token_version và giới hạn bcrypt 72 byte hoạt động như thế nào?",
            ],
        ),
        (
            "CMU-SE 450",
            "student@duytan.edu.vn",
            7,
            "Kiểm chứng Guardrail chống ảo giác",
            [
                "Chỉ số Recall@K là gì và tiêu chuẩn cam kết của đồ án là bao nhiêu?",
                "Giá vàng SJC hôm nay tại thị trường Việt Nam giao dịch ở mức bao nhiêu?",
            ],
        ),
        # Main demo student (CMU-SE 403 - 2 sessions)
        (
            "CMU-SE 403",
            "student@duytan.edu.vn",
            2,
            "Architectural Drivers & Constraints",
            [
                "What are the three categories of Architectural Drivers that shape software architecture?",
                "Why do Technical Constraints become load-bearing walls on the design space when integrating legacy systems and mandated technologies?",
            ],
        ),
        (
            "CMU-SE 403",
            "student@duytan.edu.vn",
            4,
            "Latency, Alignment & Quality Attributes",
            [
                "How does decreasing latency affect sales and ad revenue at Amazon and Google?",
                "What is Architectural Alignment and how does structure support business context?",
            ],
        ),
        # Peer students across all 3 courses so class engagement stats look vivid
        (
            "CMU-SE 450",
            "nguyet.student@duytan.edu.vn",
            2,
            "Tìm hiểu Hybrid Search Tiếng Việt",
            [
                "Cơ chế chuẩn hóa tiếng Việt không dấu (Vietnamese Accent Folding) xử lý truy vấn như thế nào?",
                "RecursivePageChunker chia nhỏ văn bản với thông số mặc định và metadata nào?",
            ],
        ),
        (
            "CMU-SE 450",
            "trinh.student@duytan.edu.vn",
            3,
            "Streaming SSE & Trình xem PDF",
            [
                "Tại sao endpoint SSE Streaming phải giải phóng SQLAlchemy Session trước khi truyền token?",
                "Hai endpoint phục vụ Trình xem trọn trang PDF gốc trong Citation Drawer là gì?",
            ],
        ),
        (
            "CMU-SE 450",
            "khang.student@duytan.edu.vn",
            4,
            "Ôn tập Quiz & Study Advisor",
            [
                "Thuật toán sinh đề thi QuizGenerator phân lô và phân bổ câu hỏi 20-30 câu như thế nào?",
                "StudyAdvisorService xếp loại học lực thang 10 và gợi ý ôn tập cá nhân hóa ra sao?",
            ],
        ),
        (
            "CMU-SE 450",
            "huy.student@duytan.edu.vn",
            6,
            "Clean Architecture & RBAC",
            [
                "Tầng Service trong Clean Architecture có đặc điểm gì?",
                "Nguyên tắc kiểm soát truy cập dựa trên vai trò RBAC là gì?",
            ],
        ),
        (
            "CMU-SE 403",
            "nguyet.student@duytan.edu.vn",
            3,
            "Functional Requirements & Decomposition",
            [
                "Why can we not use functionality as criteria for evaluating the correctness of a decomposition?",
            ],
        ),
        (
            "CMU-SE 403",
            "bao.student@duytan.edu.vn",
            5,
            "Documenting System Constraints",
            [
                "What supporting information should be included when Documenting Constraints?",
            ],
        ),
        (
            "CMU-SE 433",
            "nguyet.student@duytan.edu.vn",
            2,
            "CMMI & Process Improvement Stages",
            [
                "What are the Process Improvement Stages including Process Measurement and Process Analysis?",
                "What is the Goal-Question-Metric Paradigm in software process measurement?",
            ],
        ),
        (
            "CMU-SE 433",
            "khang.student@duytan.edu.vn",
            4,
            "ISO 9001 & Quality Models",
            [
                "Which standard in the ISO 9000 family is the only one that can be used for certification, alongside 14 other standards?",
            ],
        ),
    ]

    for course_code, stu_email, days_ago, title, queries in plans:
        course = courses[course_code]
        stu = users[stu_email]
        doc_ids = [d.id for d in docs_by_code[course_code]]
        existing = db.query(ChatSession).filter(
            ChatSession.course_id == course.id,
            ChatSession.user_id == stu.id,
            ChatSession.title == title,
        ).first()
        if existing:
            continue

        sess = ChatService.create_session(
            db=db,
            course_id=course.id,
            title=title,
            user=stu,
        )
        for q_text in queries:
            ChatService.query_rag(
                db=db,
                session_id=sess.id,
                query_req=ChatQueryRequest(
                    query=q_text,
                    selected_document_ids=doc_ids,
                ),
                user=stu,
            )

        sess_row = db.query(ChatSession).filter(ChatSession.id == sess.id).first()
        if sess_row:
            base_ts = now - timedelta(days=days_ago)
            sess_row.title = title
            sess_row.created_at = base_ts
            sess_row.updated_at = base_ts
            msgs = (
                db.query(ChatMessage)
                .filter(ChatMessage.session_id == sess_row.id)
                .order_by(ChatMessage.created_at.asc())
                .all()
            )
            for m_idx, msg in enumerate(msgs):
                msg.created_at = base_ts + timedelta(minutes=m_idx * 2 + 1)
            db.commit()


def _submit_targeted_attempt(
    db,
    quiz_id: int,
    student: User,
    target_correct_count: int,
    duration_seconds: int,
    days_ago: int,
    miss_offset: int,
) -> None:
    questions = (
        db.query(QuizQuestion)
        .filter(QuizQuestion.quiz_id == quiz_id)
        .order_by(QuizQuestion.question_index.asc())
        .all()
    )
    total_q = len(questions)
    target_correct = max(0, min(total_q, target_correct_count))
    wrong_count = total_q - target_correct

    # Prime stride 7 is coprime to 20 and 25 so every wrong index is unique & spread across topics
    wrong_indices = {(miss_offset + k * 7) % total_q for k in range(wrong_count)}
    letters = ["A", "B", "C", "D"]
    answers: List[QuizAnswerSubmissionItem] = []

    for idx, q in enumerate(questions):
        if idx not in wrong_indices:
            chosen = q.correct_option
        else:
            wrong_choices = [lt for lt in letters if lt != q.correct_option]
            chosen = wrong_choices[(idx + miss_offset) % len(wrong_choices)]
        answers.append(QuizAnswerSubmissionItem(question_id=q.id, selected_option=chosen))

    res = QuizService.submit_attempt(
        db=db,
        quiz_id=quiz_id,
        submit_req=QuizSubmitRequest(answers=answers, duration_seconds=duration_seconds),
        user=student,
    )
    att_row = db.query(QuizAttempt).filter(QuizAttempt.id == res.attempt_id).first()
    if att_row:
        att_row.completed_at = datetime.now(timezone.utc) - timedelta(
            days=days_ago,
            hours=(miss_offset % 10) + 1,
        )
        db.commit()


def _ensure_quizzes_and_attempts(
    db,
    courses: Dict[str, Course],
    users: Dict[str, User],
    docs_by_code: Dict[str, List[Document]],
) -> None:
    lecturer = users["lecturer@duytan.edu.vn"]

    # (course_code, title, num_questions, difficulty, description, attempts_plan)
    # attempts_plan entries: (student_email, target_correct, duration_sec, days_ago, miss_offset)
    quiz_specs = [
        # CMU-SE 450 (3 quizzes, 19 attempts across 10 students & all 4 grade buckets)
        (
            "CMU-SE 450",
            "Kiểm tra Chương 1–2: Yêu cầu Phần mềm & Scrum (20 câu)",
            20,
            "easy",
            "Đề kiểm tra nền tảng về Yêu cầu chức năng/phi chức năng, Clean Architecture và Scrum.",
            [
                ("student@duytan.edu.vn", 9, 690, 14, 1),    # 4.5 (Cần ôn tập)
                ("khang.student@duytan.edu.vn", 8, 760, 13, 2),  # 4.0 (Cần ôn tập)
                ("nam.student@duytan.edu.vn", 11, 610, 12, 3),   # 5.5 (Trung bình)
                ("trinh.student@duytan.edu.vn", 15, 520, 11, 4), # 7.5 (Khá)
                ("nguyet.student@duytan.edu.vn", 18, 430, 10, 5),# 9.0 (Xuất sắc)
                ("linh.student@duytan.edu.vn", 16, 480, 10, 6),  # 8.0 (Khá)
            ],
        ),
        (
            "CMU-SE 450",
            "Kiểm tra Giữa kỳ — Kiến trúc Phần mềm & RAG (20 câu)",
            20,
            "mixed",
            "Bộ đề trắc nghiệm 20 câu bám sát giáo trình CMU-SE 450, kèm trích dẫn trang PDF gốc và cố vấn ôn tập.",
            [
                ("student@duytan.edu.vn", 12, 590, 9, 2),    # 6.0 (Trung bình)
                ("student@duytan.edu.vn", 14, 540, 6, 4),    # 7.0 (Khá)
                ("student@duytan.edu.vn", 17, 450, 3, 6),    # 8.5 (Xuất sắc)
                ("nguyet.student@duytan.edu.vn", 19, 390, 5, 1), # 9.5 (Xuất sắc)
                ("trinh.student@duytan.edu.vn", 16, 510, 4, 3),  # 8.0 (Khá)
                ("khang.student@duytan.edu.vn", 12, 650, 4, 5),  # 6.0 (Trung bình)
                ("huy.student@duytan.edu.vn", 15, 530, 3, 7),    # 7.5 (Khá)
                ("bao.student@duytan.edu.vn", 9, 710, 2, 8),     # 4.5 (Cần ôn tập)
                ("thao.student@duytan.edu.vn", 17, 470, 2, 9),   # 8.5 (Xuất sắc)
                ("vy.student@duytan.edu.vn", 13, 560, 1, 10),    # 6.5 (Trung bình)
            ],
        ),
        (
            "CMU-SE 450",
            "Tổng ôn Nâng cao Capstone CMU-SE 450 (25 câu)",
            25,
            "hard",
            "Đề tổng ôn phân tích chuyên sâu kiến trúc RAG, Docker Compose Production và Benchmark 55 câu.",
            [
                ("student@duytan.edu.vn", 23, 640, 1, 3),    # 9.2 (Xuất sắc)
                ("nguyet.student@duytan.edu.vn", 22, 680, 1, 5), # 8.8 (Xuất sắc)
                ("huy.student@duytan.edu.vn", 19, 740, 1, 7),    # 7.6 (Khá)
            ],
        ),
        # CMU-SE 403 (2 quizzes, 10 attempts across 8 students)
        (
            "CMU-SE 403",
            "Đề ôn tập Architectural Drivers & Quality Attributes (20 câu)",
            20,
            "mixed",
            "Đề luyện tập 20 câu tổng hợp từ Lecture 1 và Lecture 2 môn Software Architecture.",
            [
                ("student@duytan.edu.vn", 11, 610, 8, 1),    # 5.5 (Trung bình)
                ("student@duytan.edu.vn", 15, 490, 4, 3),    # 7.5 (Khá)
                ("nguyet.student@duytan.edu.vn", 18, 420, 5, 2), # 9.0 (Xuất sắc)
                ("trinh.student@duytan.edu.vn", 16, 470, 5, 4),  # 8.0 (Khá)
                ("khang.student@duytan.edu.vn", 9, 680, 3, 5),   # 4.5 (Cần ôn tập)
                ("huy.student@duytan.edu.vn", 14, 520, 3, 6),    # 7.0 (Khá)
                ("linh.student@duytan.edu.vn", 17, 460, 2, 7),   # 8.5 (Xuất sắc)
                ("bao.student@duytan.edu.vn", 12, 590, 2, 8),    # 6.0 (Trung bình)
                ("thao.student@duytan.edu.vn", 15, 510, 1, 9),   # 7.5 (Khá)
            ],
        ),
        (
            "CMU-SE 403",
            "Đề nâng cao Technical & Business Constraints (20 câu)",
            20,
            "hard",
            "Phân tích ràng buộc kỹ thuật, đánh đổi thuộc tính chất lượng và Architectural Alignment.",
            [
                ("student@duytan.edu.vn", 18, 430, 1, 2),    # 9.0 (Xuất sắc)
            ],
        ),
        # CMU-SE 433 (2 quizzes, 8 attempts among 7 enrolled classmates — student@duytan.edu.vn NOT enrolled)
        (
            "CMU-SE 433",
            "Kiểm tra Quy trình Phần mềm & CMMI (20 câu)",
            20,
            "mixed",
            "Đánh giá hiểu biết về các mô hình chất lượng CMMI, SPQM, GQM và cải tiến quy trình.",
            [
                ("nguyet.student@duytan.edu.vn", 18, 440, 6, 1), # 9.0 (Xuất sắc)
                ("trinh.student@duytan.edu.vn", 15, 520, 5, 2),  # 7.5 (Khá)
                ("khang.student@duytan.edu.vn", 9, 670, 4, 3),   # 4.5 (Cần ôn tập)
                ("huy.student@duytan.edu.vn", 16, 490, 3, 4),    # 8.0 (Khá)
                ("linh.student@duytan.edu.vn", 13, 550, 2, 5),   # 6.5 (Trung bình)
            ],
        ),
        (
            "CMU-SE 433",
            "Đề ôn tập Tiêu chuẩn ISO 9000 & Quality Control (20 câu)",
            20,
            "medium",
            "Kiểm tra tiêu chuẩn ISO 9001:2000, Process Control và trách nhiệm quản lý chất lượng.",
            [
                ("nam.student@duytan.edu.vn", 14, 510, 3, 2),    # 7.0 (Khá)
                ("vy.student@duytan.edu.vn", 17, 460, 2, 4),     # 8.5 (Xuất sắc)
                ("nguyet.student@duytan.edu.vn", 19, 400, 1, 6), # 9.5 (Xuất sắc)
            ],
        ),
    ]

    for course_code, quiz_title, num_q, difficulty, quiz_desc, attempts_plan in quiz_specs:
        course = courses[course_code]
        doc_ids = [d.id for d in docs_by_code[course_code]]
        quiz = db.query(Quiz).filter(
            Quiz.course_id == course.id,
            Quiz.title == quiz_title,
        ).first()

        if not quiz:
            quiz_resp = QuizService.generate_practice_quiz_strict(
                db=db,
                req=PracticeQuizGenerateRequest(
                    course_id=course.id,
                    selected_document_ids=doc_ids,
                    num_questions=num_q,
                    difficulty=difficulty,
                    title=quiz_title,
                    description=quiz_desc,
                ),
                user=lecturer,
            )
            quiz = db.query(Quiz).filter(Quiz.id == quiz_resp.id).first()

        required_by_stu: Dict[str, List[Tuple[int, int, int, int]]] = {}
        for email, score_target, dur, days_ago, offset in attempts_plan:
            required_by_stu.setdefault(email, []).append((score_target, dur, days_ago, offset))

        for email, target_runs in required_by_stu.items():
            stu = users[email]
            existing_count = db.query(QuizAttempt).filter(
                QuizAttempt.quiz_id == quiz.id,
                QuizAttempt.user_id == stu.id,
            ).count()
            for score_target, dur, days_ago, offset in target_runs[existing_count:]:
                _submit_targeted_attempt(
                    db=db,
                    quiz_id=quiz.id,
                    student=stu,
                    target_correct_count=score_target,
                    duration_seconds=dur,
                    days_ago=days_ago,
                    miss_offset=offset,
                )


def run_seed(reset: bool = False) -> None:
    if reset:
        _reset_all_data()

    db = SessionLocal()
    try:
        roles_map = _ensure_roles_and_rag_config(db)
        users = _ensure_users(db, roles_map)
        courses, docs_by_code = _ensure_courses_and_documents(db, users)
        _ensure_chat_sessions(db, courses, users, docs_by_code)
        _ensure_quizzes_and_attempts(db, courses, users, docs_by_code)

        print("\n=== Defense Seed Completed Successfully ===")
        print(f"Users: {db.query(User).count()} | Courses: {db.query(Course).count()} | Documents: {db.query(Document).count()}")
        print(f"DB Chunks: {db.query(DocumentChunk).count()} | ChromaDB Vectors: {get_vector_store().collection.count()}")
        print(f"Chat Sessions: {db.query(ChatSession).count()} ({db.query(ChatMessage).count()} messages)")
        print(f"Quizzes: {db.query(Quiz).count()} | Graded Attempts: {db.query(QuizAttempt).count()}")
        for code, c in courses.items():
            enrolled_cnt = db.query(CourseEnrollment).filter(CourseEnrollment.course_id == c.id).count()
            print(f"  - {code}: '{c.title}' | code={c.enrollment_code} | docs={len(docs_by_code[code])} | enrolled={enrolled_cnt}")
    finally:
        db.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed SmartStudy AI capstone defense dataset")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Wipe existing database tables, ChromaDB collection, and uploaded PDFs before seeding",
    )
    args = parser.parse_args()
    run_seed(reset=args.reset)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
