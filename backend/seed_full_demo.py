import os
import shutil
from app.database import SessionLocal, Base, engine
from app.models.role import Role, RoleEnum
from app.models.user import User
from app.models.course import Course, CourseEnrollment
from app.models.document import Document, DocumentChunk, DocumentStatus
from app.models.quiz import Quiz, QuizQuestion
from app.core.security import get_password_hash
from app.rag.extractor import PageTrackedExtractor
from app.rag.chunker import RecursivePageChunker
from app.rag.embedder import get_embedding_service
from app.rag.vector_store import get_vector_store
from app.rag.quiz_generator import QuizGenerator
from app.config import settings


def seed_demo_data():
    db = SessionLocal()
    try:
        # 1. Ensure Roles & Users
        admin_role = db.query(Role).filter(Role.name == RoleEnum.ADMIN.value).first()
        lecturer_role = db.query(Role).filter(Role.name == RoleEnum.LECTURER.value).first()
        student_role = db.query(Role).filter(Role.name == RoleEnum.STUDENT.value).first()

        lecturer = db.query(User).filter(User.email == "lecturer1@duytan.edu.vn").first()
        student = db.query(User).filter(User.email == "student1@duytan.edu.vn").first()

        # 2. Create Course
        course_code = "CMU-SE 450"
        course = db.query(Course).filter(Course.course_code == course_code).first()
        if not course:
            course = Course(
                course_code=course_code,
                title="Capstone Project 1 - Kỹ thuật phần mềm",
                description="Đồ án tốt nghiệp chuyên ngành Kỹ thuật Phần mềm chuẩn CMU. Hệ thống học tập ứng dụng RAG.",
                semester="Học kỳ 1 - 2026",
                enrollment_code="SS450A",
                creator_id=lecturer.id,
            )
            db.add(course)
            db.commit()
            db.refresh(course)
            print(f"Created Course: {course.title} (Code: {course.enrollment_code})")

        # 3. Enroll Student
        enrolled = db.query(CourseEnrollment).filter(
            CourseEnrollment.course_id == course.id,
            CourseEnrollment.user_id == student.id
        ).first()
        if not enrolled:
            enrollment = CourseEnrollment(course_id=course.id, user_id=student.id)
            db.add(enrollment)
            db.commit()
            print("Enrolled student into CMU-SE 450.")

        # 4. Ingest Sample PDF
        pdf_source = os.path.join("data", "sample_pdfs", "Software_Engineering_Requirements_CMU.pdf")
        doc_record = db.query(Document).filter(
            Document.course_id == course.id,
            Document.file_name == "Software_Engineering_Requirements_CMU.pdf"
        ).first()

        if not doc_record and os.path.exists(pdf_source):
            course_dir = os.path.join(settings.UPLOAD_DIR, f"course_{course.id}")
            os.makedirs(course_dir, exist_ok=True)
            dest_path = os.path.join(course_dir, "Software_Engineering_Requirements_CMU.pdf")
            shutil.copyfile(pdf_source, dest_path)
            file_size = os.path.getsize(dest_path)

            doc_record = Document(
                course_id=course.id,
                uploader_id=lecturer.id,
                title="Giáo trình Kỹ thuật yêu cầu & Scrum CMU",
                file_name="Software_Engineering_Requirements_CMU.pdf",
                file_path=dest_path,
                file_size=file_size,
                mime_type="application/pdf",
                status=DocumentStatus.PROCESSING,
            )
            db.add(doc_record)
            db.commit()
            db.refresh(doc_record)

            pages = PageTrackedExtractor.extract_pages(dest_path)
            doc_record.total_pages = len(pages)

            chunker = RecursivePageChunker(chunk_size=settings.CHUNK_SIZE, chunk_overlap=settings.CHUNK_OVERLAP)
            chunks = chunker.chunk_pages(pages, course_id=course.id, document_id=doc_record.id, doc_name=doc_record.file_name)
            doc_record.total_chunks = len(chunks)

            embedder = get_embedding_service()
            embeddings = embedder.embed_documents([c.text for c in chunks])

            vector_store = get_vector_store()
            vector_ids = vector_store.add_chunks(chunks, embeddings)

            for idx, c in enumerate(chunks):
                db_chunk = DocumentChunk(
                    document_id=doc_record.id,
                    course_id=course.id,
                    chunk_index=c.chunk_index,
                    page_number=c.page_number,
                    content=c.text,
                    token_count=c.token_count,
                    vector_id=vector_ids[idx] if idx < len(vector_ids) else None,
                )
                db.add(db_chunk)

            doc_record.status = DocumentStatus.INDEXED
            db.commit()
            print(f"Ingested PDF into Vector DB: {doc_record.total_chunks} chunks across {doc_record.total_pages} pages.")

        # 5. Create Practice Quiz
        quiz = db.query(Quiz).filter(Quiz.course_id == course.id).first()
        if not quiz and doc_record:
            db_chunks = db.query(DocumentChunk).filter(DocumentChunk.course_id == course.id).all()
            raw_q = QuizGenerator.generate_questions_from_chunks(db_chunks, num_questions=5)
            quiz = Quiz(
                course_id=course.id,
                creator_id=lecturer.id,
                title="Quiz Ôn tập Kỹ thuật Yêu cầu & Kiến trúc CMU",
                description="Bộ câu hỏi trắc nghiệm tự động sinh từ giáo trình với giải thích và số trang bài giảng.",
                total_questions=len(raw_q),
            )
            db.add(quiz)
            db.commit()
            db.refresh(quiz)

            for q_item in raw_q:
                q_row = QuizQuestion(
                    quiz_id=quiz.id,
                    question_text=q_item["question_text"],
                    options=q_item["options"],
                    correct_option_index=q_item["correct_option_index"],
                    explanation=q_item["explanation"],
                    source_document=q_item["source_document"],
                    source_page=q_item["source_page"],
                )
                db.add(q_row)
            db.commit()
            print(f"Created Practice Quiz with {len(raw_q)} questions.")

        print("Full Demo Data Seeded Successfully!")
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_data()
