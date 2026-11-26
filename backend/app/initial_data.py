import logging
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from app.database import engine, SessionLocal, Base
from app.models.role import Role, RoleEnum
from app.models.user import User
from app.core.security import get_password_hash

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


def _ensure_attempt_answer_unique_index(bind=engine) -> None:
    """Add the per-question answer constraint to existing databases when safe."""
    if not inspect(bind).has_table("quiz_attempt_answers"):
        return

    with bind.begin() as conn:
        has_duplicates = conn.execute(text(
            "SELECT 1 FROM quiz_attempt_answers "
            "GROUP BY attempt_id, question_id HAVING COUNT(*) > 1 LIMIT 1"
        )).first()
        if has_duplicates:
            logger.warning("Skipping quiz answer uniqueness index because duplicate rows already exist")
            return

        conn.execute(text(
            "CREATE UNIQUE INDEX IF NOT EXISTS uq_attempt_question_answer "
            "ON quiz_attempt_answers (attempt_id, question_id)"
        ))


def init_db(db: Session) -> None:
    # Create tables & ensure columns exist
    Base.metadata.create_all(bind=engine)
    _ensure_sqlite_columns()
    _ensure_attempt_answer_unique_index()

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

    # Seed Default Admin
    admin_role = db.query(Role).filter(Role.name == RoleEnum.ADMIN.value).first()
    admin_email = "admin@smartstudy.edu.vn"
    admin_user = db.query(User).filter(User.email == admin_email).first()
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

    # Seed Default Student
    student_role = db.query(Role).filter(Role.name == RoleEnum.STUDENT.value).first()
    student_email = "student1@duytan.edu.vn"
    student_user = db.query(User).filter(User.email == student_email).first()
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

    # Seed Default Lecturer
    lecturer_role = db.query(Role).filter(Role.name == RoleEnum.LECTURER.value).first()
    lecturer_email = "lecturer1@duytan.edu.vn"
    lecturer_user = db.query(User).filter(User.email == lecturer_email).first()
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
