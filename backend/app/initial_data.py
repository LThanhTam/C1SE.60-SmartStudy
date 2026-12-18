import logging
import random
import re
import string
from sqlalchemy import func, text
from sqlalchemy.orm import Session
from app.config import settings
from app.database import engine, SessionLocal, Base
from app.models.role import Role, RoleEnum
from app.models.user import User
from app.models.rag_config import RAGConfig  # noqa: F401
from app.core.security import get_password_hash, MAX_BCRYPT_PASSWORD_BYTES
from app.services.rag_config_service import RAGConfigService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _ensure_sqlite_columns() -> None:
    """
    Lightweight idempotent migration helper so existing smartstudy.db files
    seamlessly gain newly added columns without requiring manual DB deletion.
    """
    if not str(engine.url).startswith("sqlite"):
        return

    migrations = {
        "users": [
            ("student_code", "VARCHAR(30)"),
            ("phone", "VARCHAR(20)"),
            ("department", "VARCHAR(120)"),
            ("token_version", "INTEGER DEFAULT 0 NOT NULL"),
        ],
        "documents": [
            ("file_hash", "VARCHAR(64)"),
        ],
        "quizzes": [
            ("difficulty", "VARCHAR(20) DEFAULT 'mixed' NOT NULL"),
            ("selected_document_ids", "JSON"),
        ],
        "quiz_questions": [
            ("question_index", "INTEGER DEFAULT 1 NOT NULL"),
            ("correct_option", "VARCHAR(4) DEFAULT 'A' NOT NULL"),
            ("topic", "VARCHAR(255) DEFAULT 'Kiến thức trọng tâm bài giảng' NOT NULL"),
            ("source_document_id", "INTEGER"),
            ("source_snippet", "TEXT"),
        ],
        "quiz_attempts": [
            ("score_scale_10", "FLOAT DEFAULT 0.0 NOT NULL"),
            ("grade_label", "VARCHAR(50) DEFAULT 'Cần ôn tập kỹ' NOT NULL"),
            ("study_advice", "JSON"),
        ],
    }

    with engine.begin() as conn:
        for table_name, cols in migrations.items():
            try:
                existing_rows = conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
                existing_names = {r[1] for r in existing_rows}
                for col_name, col_def in cols:
                    if existing_rows and col_name not in existing_names:
                        conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_def}"))
                        logger.info(f"Migrated column {table_name}.{col_name}")
            except Exception as exc:
                logger.warning(f"Schema check warning on {table_name}: {exc}")


def init_db(db: Session) -> None:
    # Create tables & ensure columns exist
    Base.metadata.create_all(bind=engine)
    _ensure_sqlite_columns()

    # Seed Roles
    default_roles = [
        (RoleEnum.ADMIN, "Full administrative privileges across platform"),
        (RoleEnum.LECTURER, "Upload documents, manage courses, create quizzes"),
        (RoleEnum.STUDENT, "Enrolled learner, queries documents, takes quizzes"),
    ]

    for role_name, description in default_roles:
        role = db.query(Role).filter(Role.name == role_name.value).first()
        if not role:
            role = Role(name=role_name.value, description=description)
            db.add(role)
            logger.info(f"Seeded role: {role_name.value}")
    db.commit()

    # Bootstrap a single production Admin via env vars even when SEED_DEMO_USERS=false
    init_admin_email = (settings.INITIAL_ADMIN_EMAIL or "").strip().lower()
    init_admin_password = settings.INITIAL_ADMIN_PASSWORD or ""
    if init_admin_email and init_admin_password:
        if len(init_admin_password) < 8 or len(init_admin_password.encode("utf-8")) > MAX_BCRYPT_PASSWORD_BYTES:
            raise RuntimeError(
                "INITIAL_ADMIN_PASSWORD must be 8 characters minimum and at most 72 UTF-8 bytes."
            )
        admin_role = db.query(Role).filter(Role.name == RoleEnum.ADMIN.value).first()
        if admin_role:
            has_admin = db.query(User).filter(User.role_id == admin_role.id).first() is not None
            email_exists = db.query(User).filter(func.lower(User.email) == init_admin_email).first() is not None
            if not has_admin and not email_exists:
                db.add(
                    User(
                        email=init_admin_email,
                        full_name="System Administrator",
                        hashed_password=get_password_hash(init_admin_password),
                        role_id=admin_role.id,
                        is_active=True,
                    )
                )
                db.commit()
                logger.info(f"Bootstrapped initial admin user: {init_admin_email}")

    if settings.SEED_DEMO_USERS:
        # Seed Default Admin (only if no admin exists yet, avoiding duplicates with defense seed)
        admin_role = db.query(Role).filter(Role.name == RoleEnum.ADMIN.value).first()
        admin_email = "admin@smartstudy.edu.vn"
        admin_user = (
            db.query(User).filter(User.role_id == admin_role.id).first()
            if admin_role
            else None
        )
        if not admin_user and admin_role:
            admin_user = User(
                email=admin_email,
                full_name="System Administrator",
                hashed_password=get_password_hash("Admin@123456"),
                role_id=admin_role.id,
                is_active=True
            )
            db.add(admin_user)
            logger.info(f"Seeded default admin user: {admin_email}")

        # Seed Default Student (only if no student exists yet)
        student_role = db.query(Role).filter(Role.name == RoleEnum.STUDENT.value).first()
        student_email = "student1@duytan.edu.vn"
        student_user = (
            db.query(User).filter(User.role_id == student_role.id).first()
            if student_role
            else None
        )
        if not student_user and student_role:
            student_user = User(
                email=student_email,
                full_name="Lê Thanh Tâm (Sinh viên)",
                hashed_password=get_password_hash("Password@123"),
                role_id=student_role.id,
                is_active=True
            )
            db.add(student_user)
            logger.info(f"Seeded default student user: {student_email}")

        # Seed Default Lecturer (only if no lecturer exists yet)
        lecturer_role = db.query(Role).filter(Role.name == RoleEnum.LECTURER.value).first()
        lecturer_email = "lecturer1@duytan.edu.vn"
        lecturer_user = (
            db.query(User).filter(User.role_id == lecturer_role.id).first()
            if lecturer_role
            else None
        )
        if not lecturer_user and lecturer_role:
            lecturer_user = User(
                email=lecturer_email,
                full_name="TS. Hong Soon Goo (Giảng viên)",
                hashed_password=get_password_hash("Password@123"),
                role_id=lecturer_role.id,
                is_active=True
            )
            db.add(lecturer_user)
            logger.info(f"Seeded default lecturer user: {lecturer_email}")

        db.commit()

        # Seed Default Course if none exists
        from app.models.course import Course, CourseEnrollment
        course = db.query(Course).first()
        if not course and lecturer_user:
            course = Course(
                course_code="CMU-SE 450",
                title="Capstone Project 1 - Kỹ thuật phần mềm",
                description="Đồ án tốt nghiệp chuyên ngành Kỹ thuật Phần mềm chuẩn CMU. Hệ thống học tập ứng dụng RAG.",
                semester="Học kỳ 1 - 2026",
                enrollment_code="SS450A",
                creator_id=lecturer_user.id,
            )
            db.add(course)
            db.commit()
            db.refresh(course)
            logger.info(f"Seeded default course: {course.course_code}")

            if student_user:
                enrollment = CourseEnrollment(course_id=course.id, user_id=student_user.id)
                db.add(enrollment)
                db.commit()
                logger.info(f"Enrolled default student into course {course.course_code}")

    _ensure_course_enrollment_codes(db)

    # Ensure RAGConfig singleton exists and sync settings
    RAGConfigService.get_config(db)


def _ensure_course_enrollment_codes(db: Session) -> None:
    """Ensure every existing course has a valid, unique 6-character uppercase enrollment_code."""
    from app.models.course import Course

    courses = db.query(Course).order_by(Course.id.asc()).all()
    if not courses:
        return

    used_codes = set()
    changed = False
    chars = string.ascii_uppercase + string.digits
    for c in courses:
        current = (c.enrollment_code or "").strip().upper()
        if re.fullmatch(r"[A-Z0-9]{6}", current) and current not in used_codes:
            if c.enrollment_code != current:
                c.enrollment_code = current
                changed = True
            used_codes.add(current)
            continue

        new_code = "".join(random.choice(chars) for _ in range(6))
        while new_code in used_codes:
            new_code = "".join(random.choice(chars) for _ in range(6))
        c.enrollment_code = new_code
        used_codes.add(new_code)
        changed = True
        logger.info(f"Assigned 6-char enrollment_code {new_code} to course {c.course_code}")

    if changed:
        db.commit()


def main() -> None:
    logger.info("Initializing database schema and seed data...")
    db = SessionLocal()
    try:
        init_db(db)
        logger.info("Database initialization completed successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
