#!/usr/bin/env python3
"""
Generate & curate real academic PDFs for SmartStudy AI defense & production seeding.

- Preserves backend/data/sample_pdfs/Software_Engineering_Requirements_CMU.pdf untouched.
- Generates CMU_SE450_System_Design_and_Deployment.pdf (4 pages) and
  CMU_SE450_AI_RAG_and_Prompt_Engineering.pdf (4 pages) into backend/data/sample_pdfs/.
- Copies real DTU CMU-SE 403 & CMU-SE 433 lecture slides into backend/data/sample_pdfs/ if present.
- Generates demo_assets/sample_upload_lecture.pdf (3 pages) for live upload demos & preflight checks.
"""

import os
import shutil
from pathlib import Path
from typing import List, Optional, Tuple
import pymupdf


SCRIPT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPT_DIR.parent
REPO_ROOT = BACKEND_DIR.parent
SAMPLE_PDF_DIR = BACKEND_DIR / "data" / "sample_pdfs"
DEMO_ASSETS_DIR = REPO_ROOT / "demo_assets"


def _resolve_unicode_font() -> Tuple[Optional[str], str]:
    candidates = [
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path, "custom_sans"
    return None, "helv"


def _write_multipage_pdf(output_path: Path, pages_content: List[str]) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    font_file, font_name = _resolve_unicode_font()
    doc = pymupdf.open()

    for page_text in pages_content:
        page = doc.new_page(width=595, height=842)  # A4 portrait
        rect = pymupdf.Rect(46, 46, 549, 796)
        kwargs = {"fontsize": 10.5, "lineheight": 1.35, "fontname": font_name}
        if font_file:
            kwargs["fontfile"] = font_file
        rc = page.insert_textbox(rect, page_text.strip(), **kwargs)
        if rc < 0:
            raise RuntimeError(f"Text overflow on {output_path.name} (remaining={rc})")

    doc.save(str(output_path))
    doc.close()


SYSTEM_DESIGN_PAGES = [
    """BÀI GIẢNG CHUYÊN ĐỀ: THIẾT KẾ HỆ THỐNG & TRIỂN KHAI PRODUCTION - CHƯƠNG 1
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Thiết kế Cơ sở Dữ liệu Quan hệ PostgreSQL & SQLAlchemy ORM
Hệ thống SmartStudy AI quản lý toàn bộ nghiệp vụ học tập trên 13 bảng chuẩn hóa (Normalized Relational Tables), bao gồm: roles, users, courses, course_enrollments, documents, document_chunks, chat_sessions, chat_messages, quizzes, quiz_questions, quiz_attempts, quiz_attempt_answers và rag_configs.

2. Toàn vẹn Dữ liệu ACID & Chiến lược Đánh chỉ mục (Indexing)
- Ràng buộc UniqueConstraint(course_id, user_id) trên bảng course_enrollments ngăn chặn ghi danh trùng lặp khi có nhiều yêu cầu đồng thời.
- Cơ chế chống trùng lặp tài liệu theo mã băm SHA-256 (file_hash) trong phạm vi từng course_id giúp tránh lưu trữ và nhúng vector dư thừa.
- B-Tree Index được gắn trên các cột truy vấn tần suất cao như users.email, courses.course_code, courses.enrollment_code, documents.course_id và document_chunks.document_id.

3. Hỗ trợ Kép SQLite WAL & PostgreSQL 16
- Môi trường phát triển cục bộ sử dụng SQLite với cấu hình PRAGMA journal_mode=WAL và busy_timeout=5000 để tránh lỗi khóa ghi.
- Môi trường Production triển khai trên PostgreSQL 16 Alpine qua driver psycopg2-binary với kết nối pool_pre_ping=True bảo đảm tính sẵn sàng cao.""",

    """BÀI GIẢNG CHUYÊN ĐỀ: THIẾT KẾ HỆ THỐNG & TRIỂN KHAI PRODUCTION - CHƯƠNG 2
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Kiến trúc API FastAPI 3 Tầng (Routers - Services - Models)
- Tầng Router (/api/v1/*) chỉ tiếp nhận HTTP request và kiểm tra định dạng dữ liệu đầu vào bằng Pydantic v2 Schemas.
- Tầng Service (AuthService, CourseService, DocumentService, ChatService, QuizService) xử lý toàn bộ quy tắc nghiệp vụ độc lập với tầng giao vận.

2. Bảo mật Xác thực JWT, Bcrypt & Kiểm soát Quyền RBAC
- Mật khẩu người dùng được băm bằng thuật toán bcrypt 12 vòng muối (salt rounds) và kiểm tra chặt giới hạn 72 byte UTF-8 (MAX_BCRYPT_PASSWORD_BYTES = 72).
- Hệ thống cấp phát Access Token (hiệu lực 60 phút) và Refresh Token (7 ngày) ký thuật toán HS256, tích hợp cơ chế token_version để thu hồi token ngay lập tức khi đổi hoặc đặt lại mật khẩu.
- Phân quyền RBAC chặt chẽ qua dependency require_roles: ADMIN quản trị toàn hệ thống, LECTURER quản lý môn học do mình tạo, STUDENT chỉ truy cập môn học đã ghi danh.

3. Luồng Phản hồi Thời gian Thực Server-Sent Events (SSE Streaming)
- Endpoint POST /api/v1/chat-sessions/{id}/query/stream giải phóng kết nối SQLAlchemy Session TRƯỚC KHI bắt đầu truyền từng token SSE (event: start, token, done) nhằm ngăn chặn cạn kiệt connection pool.""",

    """BÀI GIẢNG CHUYÊN ĐỀ: THIẾT KẾ HỆ THỐNG & TRIỂN KHAI PRODUCTION - CHƯƠNG 3
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Đóng gói Đa Container với Docker Compose Production
Kiến trúc triển khai chuẩn Production trong docker-compose.prod.yml điều phối 4 dịch vụ tách biệt:
- postgres: PostgreSQL 16 Alpine lưu trữ dữ liệu quan hệ trên volume bền vững pg_data.
- chromadb: Dịch vụ ChromaDB HTTP Server độc lập (cổng 8000) với volume chroma_data giúp chạy nhiều Gunicorn worker an toàn không xung đột khóa file.
- backend: FastAPI chạy trên Gunicorn + UvicornWorker dưới quyền người dùng non-root (appuser), gắn volume uploads_data.
- frontend: Nginx 1.27 Alpine phục vụ bản dựng React 19 Vite tối ưu và làm Reverse Proxy.

2. Cấu hình Nginx Reverse Proxy cho RAG Streaming & PDF Lớn
- Thiết lập client_max_body_size 30M cho phép giảng viên tải lên giáo trình PDF dung lượng đến 25MB mà không gặp lỗi HTTP 413.
- Tắt bộ đệm proxy_buffering off, proxy_cache off và đặt proxy_read_timeout 300s để truyền token SSE mượt mà và sinh đề Quiz 20-30 câu không bị timeout.
- Kích hoạt try_files $uri $uri/ /index.html hỗ trợ làm mới trang (F5) trên React SPA và header X-Frame-Options: SAMEORIGIN để nhúng iframe PDF cùng tên miền.

3. Trình xem Trọn trang PDF Gốc trong Citation Drawer
- Endpoint GET /api/v1/documents/{id}/file hỗ trợ Content-Disposition: inline và HTTP Range requests (206 Partial Content).
- Endpoint dự phòng GET /api/v1/documents/{id}/pages/{page}/render kết xuất trực tiếp ảnh PNG 150 DPI qua PyMuPDF khi trình duyệt chặn nhúng PDF.""",

    """BÀI GIẢNG CHUYÊN ĐỀ: THIẾT KẾ HỆ THỐNG & TRIỂN KHAI PRODUCTION - CHƯƠNG 4
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Quy trình Tích hợp Liên tục CI/CD (GitHub Actions)
- Job Backend tự động cài đặt phụ thuộc trên Python 3.12 và chạy toàn bộ bộ kiểm thử Pytest Suite.
- Job Frontend chạy trên Node.js 24 lần lượt kiểm tra mã tĩnh oxlint, chạy Vitest unit tests và biên dịch TypeScript Production Build (tsc -b && vite build).

2. Giám sát Sức khỏe Hệ thống & Nhất quán Dữ liệu 3 Lớp
- Endpoint GET /api/v1/health thực hiện kiểm tra sống đồng thời kết nối cơ sở dữ liệu (SELECT 1), trạng thái ChromaDB vector collection, quyền ghi thư mục uploads và cấu hình RAGConfig đang hoạt động.
- Công cụ scripts/check_data_consistency.py kiểm tra và tự động dọn dẹp dữ liệu mồ côi giữa 3 lớp lưu trữ: PostgreSQL/SQLite, ChromaDB và thư mục lưu file PDF uploads/.

3. Chiến lược Sao lưu (Backup) & Khôi phục Trước Bảo vệ
- Script scripts/backup.sh thực hiện trích xuất pg_dump cơ sở dữ liệu kết hợp nén dữ liệu ChromaDB và thư mục uploads thành gói .tar.gz theo dấu thời gian, tự động kiểm tra tính toàn vẹn archive và luân chuyển lưu trữ 7 ngày gần nhất.""",
]

AI_RAG_PAGES = [
    """BÀI GIẢNG CHUYÊN ĐỀ: KIẾN TRÚC AI RAG & KỸ THUẬT PROMPT - CHƯƠNG 1
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Tìm kiếm Ngữ nghĩa Lai (Hybrid Semantic & Lexical Search)
Hệ thống truy xuất CourseScopedRetriever vận hành theo quy trình 2 giai đoạn nhằm đạt độ chính xác cao trên cả câu hỏi tiếng Việt có dấu lẫn không dấu:
- Giai đoạn 1 (Dense Vector Over-fetch): Truy vấn ChromaDB theo cosine space trong phạm vi course_id và selected_document_ids với số lượng ứng viên candidate_k = min(40, max(top_k * 6, 24)).
- Giai đoạn 2 (Hybrid Reranking & Grounding): Hàm compute_grounded_similarity kết hợp điểm tương đồng vector với tỷ lệ phủ từ khóa và bigram chuyên ngành để sắp xếp lại Top-K kết quả tốt nhất.

2. Chuẩn hóa Tiếng Việt Không Dấu (Vietnamese Accent Folding)
- Hàm strip_vietnamese_accents áp dụng chuẩn hóa Unicode NFKD kết hợp chuyển đổi ký tự đ/Đ sang d trước khi tạo token cầu nối mang tiền tố vi:.
- Nhờ cơ chế này, sinh viên nhập truy vấn không dấu như "yeu cau chuc nang" vẫn khớp chính xác với tài liệu tiếng Việt có dấu "Yêu cầu chức năng".

3. Bộ Nhúng Vector (Embedding Providers)
- LocalDeterministicEmbeddingService tạo vector 384 chiều chuẩn hóa L2 từ token gốc, subword 3-gram và token bỏ dấu, chạy hoàn toàn ngoại tuyến với độ trễ dưới 50ms.
- OpenAIEmbeddingService hỗ trợ mô hình text-embedding-3-small (1536 chiều) qua HTTP API có sắp xếp chỉ mục batch chuẩn xác.""",

    """BÀI GIẢNG CHUYÊN ĐỀ: KIẾN TRÚC AI RAG & KỸ THUẬT PROMPT - CHƯƠNG 2
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Trích xuất Văn bản Theo Trang & Làm sạch Unicode NFKC
- Bộ trích xuất PageTrackedExtractor sử dụng thư viện PyMuPDF đọc từng trang 1-indexed và áp dụng chuẩn hóa Unicode NFKC cùng loại bỏ ký tự điều khiển ẩn.
- Để đảm bảo chất lượng dữ liệu đầu vào, hệ thống tự động từ chối file PDF scan chỉ chứa ảnh hoặc có tổng số ký tự hợp lệ nhỏ hơn 50 ký tự (EmptyTextLayerError).

2. Phân mảnh Theo Trang (RecursivePageChunker)
- Văn bản của từng trang được chia nhỏ độc lập theo danh sách dấu phân tách ưu tiên (\\n\\n, \\n, ". ", " ") với kích thước mặc định chunk_size = 600 ký tự và gối đầu chunk_overlap = 100 ký tự.
- Mỗi chunk luôn lưu trữ đầy đủ metadata gồm course_id, document_id, doc_name, page_number và chunk_index, tuyệt đối không gộp chéo giữa hai trang khác nhau.

3. Truy vết Trích dẫn Trực tiếp (Traceable Citations)
- Câu trả lời do AI sinh ra gắn các thẻ trích dẫn đánh số [1], [2] ánh xạ tới đúng đoạn trích nguyên văn (verbatim snippet), tên file PDF và số trang thực tế.
- Khi người dùng bấm vào thẻ trích dẫn, Citation Drawer làm nổi bật đoạn trích và mở trực tiếp trang PDF gốc tương ứng.""",

    """BÀI GIẢNG CHUYÊN ĐỀ: KIẾN TRÚC AI RAG & KỸ THUẬT PROMPT - CHƯƠNG 3
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Kỹ thuật Prompt Bám sát Ngữ cảnh (Grounded Prompt Engineering)
- GroundedPromptBuilder truyền chỉ thị hệ thống nghiêm ngặt yêu cầu mô hình ngôn ngữ (Gemini 2.0 Flash hoặc OpenAI GPT-4o-mini) chỉ sử dụng thông tin nằm trong các khối ngữ cảnh [Tài liệu | Trang] được cung cấp.
- Chuẩn hóa định dạng trích dẫn đầu ra bằng biểu thức chính quy để quy nhất mọi biến thể như [Nguồn 1] hoặc [1][1] thành thẻ chuẩn [1].

2. Cơ chế Guardrail Đa tầng Chống Ảo Giác (Anti-Hallucination Guardrail)
- Bộ lọc từ ghép khung chung (GENERIC_FRAMING_BIGRAMS) loại bỏ các cặp từ chung chung như "công thức", "định nghĩa", "vai trò", "khái niệm" khi tính điểm khớp chủ đề, ngăn chặn bẫy câu hỏi ngoài lề.
- Một đoạn trích chỉ được công nhận hợp lệ khi có ít nhất 1 bigram chuyên ngành kèm độ phủ từ khóa >= 0.35, hoặc độ phủ từ khóa >= 0.50, đồng thời vượt qua ngưỡng cosine_threshold (mặc định 0.50) từ bảng rag_configs.

3. Thông điệp Từ chối An toàn Khi Thiếu Dữ kiện
- Nếu không có chunk nào vượt ngưỡng cosine_threshold hoặc truy vấn nằm ngoài phạm vi môn học, hệ thống bắt buộc trả về thông điệp chuẩn: "Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này." kèm danh sách citations rỗng.""",

    """BÀI GIẢNG CHUYÊN ĐỀ: KIẾN TRÚC AI RAG & KỸ THUẬT PROMPT - CHƯƠNG 4
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Sinh Đề Thi Trắc nghiệm Phân tầng 20-30 Câu (QuizGenerator)
- Thuật toán lấy mẫu phân tầng xoay vòng (stratified_sample_chunks) rải đều câu hỏi qua tất cả các tài liệu và các trang đã chọn theo từng lô 10 câu (BATCH_SIZE = 10) để không bị cắt cụt JSON.
- Hỗ trợ 4 chế độ độ khó: easy (Nhận biết), medium (Thông hiểu), hard (Vận dụng/Phân tích kể cả câu phủ định KHÔNG ĐÚNG) và mixed (Hỗn hợp 30/40/30).
- Mỗi câu hỏi bắt buộc vượt qua kiểm định Pydantic với đúng 4 phương án A/B/C/D không trùng lặp và lưu vết source_document_id cùng source_page.

2. Cố vấn Học tập Cá nhân hóa (StudyAdvisorService)
- Sau khi sinh viên nộp bài, hệ thống tự động chấm điểm quy đổi thang 10 và xếp loại học lực (Xuất sắc >= 8.5, Khá >= 7.0, Trung bình >= 5.0, Cần ôn tập kỹ < 5.0).
- Các câu trả lời sai được gom nhóm theo chủ đề (topic), tên tài liệu gốc và số trang cụ thể để gợi ý lộ trình ôn tập chính xác tới từng trang giáo trình.""",
]

DEMO_UPLOAD_PAGES = [
    """BÀI GIẢNG BỔ SUNG: KIỂM THỬ TỰ ĐỘNG & ĐẢM BẢO CHẤT LƯỢNG (QA) - CHƯƠNG 1
Khóa học: CMU-SE 450 - Tài liệu Demo Upload Trực tiếp

1. Vai trò của Kiểm thử Tự động với Pytest và Vitest
Kiểm thử tự động giúp phát hiện sớm lỗi hồi quy (regression bugs) trước khi hợp nhất mã nguồn vào nhánh chính và triển khai lên máy chủ Production.
- Backend sử dụng Pytest cùng TestClient và cơ sở dữ liệu SQLite in-memory cô lập hoàn toàn để kiểm chứng RBAC, Auth JWT, Ingestion PDF, RAG Citation và Quiz 20-30 câu.
- Frontend sử dụng Vitest và React Testing Library để kiểm thử tương tác giao diện Citation Drawer, SSE Streaming và luồng phân quyền 3 vai trò.

2. Nguyên tắc Cô lập Môi trường Kiểm thử (Test Isolation)
Mọi bài kiểm thử tự động phải sử dụng thư mục tạm (tempfile) cho ChromaDB và thư mục upload nhằm không làm nhiễm bẩn dữ liệu demo hoặc cơ sở dữ liệu sản phẩm.""",

    """BÀI GIẢNG BỔ SUNG: QUY TRÌNH PRE-FLIGHT CHECK TRƯỚC DEPLOY - CHƯƠNG 2
Khóa học: CMU-SE 450 - Tài liệu Demo Upload Trực tiếp

1. Kiểm tra Sức khỏe Dịch vụ Đầu cuối (End-to-End Health Verification)
Trước khi bảo vệ đồ án hoặc phát hành phiên bản mới, kỹ sư DevOps thực thi kịch bản preflight_check.py để xác thực toàn bộ hệ thống đang chạy thật:
- Xác nhận GET /api/v1/health trả về HTTP 200 cùng trạng thái sẵn sàng của PostgreSQL, ChromaDB và thư mục lưu trữ uploads.
- Kiểm chứng luồng đăng nhập thật của 3 vai trò (Admin, Lecturer, Student) và chặn leo thang quyền trái phép với mã lỗi HTTP 403.

2. Kiểm định Vòng đời Tài liệu PDF (Upload -> Index -> View -> Delete)
- Tải lên file PDF mẫu, xác nhận trạng thái chuyển sang INDEXED với tổng số trang và chunks lớn hơn 0.
- Kiểm tra xem trọn trang PDF gốc qua HTTP Range và PyMuPDF PNG Render, sau đó xóa sạch dữ liệu kiểm thử khỏi cả 3 lớp lưu trữ.""",

    """BÀI GIẢNG BỔ SUNG: TIÊU CHÍ NGHIỆM THU CAPSTONE 1 (CMU-SE 450) - CHƯƠNG 3
Khóa học: CMU-SE 450 - Tài liệu Demo Upload Trực tiếp

1. Chỉ số Chất lượng Hệ thống RAG (Benchmark Acceptance Criteria)
Khi thực thi đánh giá tự động trên bộ dữ liệu chuẩn Ground-Truth (55 câu hỏi gồm cả câu hỏi bẫy ngoài phạm vi), hệ thống SmartStudy AI phải đạt các ngưỡng cam kết:
- Độ bao phủ truy xuất Recall@4 >= 85% trên các câu hỏi có câu trả lời trong giáo trình.
- Độ chính xác trích dẫn Citation Accuracy >= 90% đối chiếu chính xác tên tài liệu và số trang.
- Tỷ lệ ảo giác Hallucination Rate <= 5% và tỷ lệ phát hiện câu hỏi bẫy >= 90%.

2. Sẵn sàng Triển khai VPS & Trình diễn Hội đồng
Toàn bộ dịch vụ được đóng gói chuẩn Docker Compose kèm tài liệu DEPLOY_AND_DEMO_GUIDE.md và script sao lưu backup.sh phục vụ vận hành ổn định lâu dài.""",
]


def prepare_all_assets() -> None:
    SAMPLE_PDF_DIR.mkdir(parents=True, exist_ok=True)
    DEMO_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Generate 2 new CMU-SE 450 PDFs (leave Software_Engineering_Requirements_CMU.pdf untouched)
    _write_multipage_pdf(
        SAMPLE_PDF_DIR / "CMU_SE450_System_Design_and_Deployment.pdf",
        SYSTEM_DESIGN_PAGES,
    )
    _write_multipage_pdf(
        SAMPLE_PDF_DIR / "CMU_SE450_AI_RAG_and_Prompt_Engineering.pdf",
        AI_RAG_PAGES,
    )

    # 2. Generate clean live-upload demo PDF
    _write_multipage_pdf(
        DEMO_ASSETS_DIR / "sample_upload_lecture.pdf",
        DEMO_UPLOAD_PAGES,
    )

    # 3. Copy real CMU-SE 403 & CMU-SE 433 PDFs into backend/data/sample_pdfs/ if present in uploads/
    curated_copies = [
        (
            BACKEND_DIR / "uploads" / "course_1" / "e168a8e957e5_Lecture_1_-_Introduction.pdf",
            SAMPLE_PDF_DIR / "CMU_SE403_Lecture_1_Introduction.pdf",
        ),
        (
            BACKEND_DIR / "uploads" / "course_1" / "1dd600bee277_Lecture_2_-_SA_Drivers.pdf",
            SAMPLE_PDF_DIR / "CMU_SE403_Lecture_2_SA_Drivers.pdf",
        ),
        (
            BACKEND_DIR / "uploads" / "course_3" / "1414d8371abd_Lecture_01_-_Introduction.pdf",
            SAMPLE_PDF_DIR / "CMU_SE433_Lecture_1_Introduction.pdf",
        ),
        (
            BACKEND_DIR / "uploads" / "course_3" / "298051b218ad_Lecture_04_-_Process_Improvement_-_CMMI.pdf",
            SAMPLE_PDF_DIR / "CMU_SE433_Lecture_4_CMMI.pdf",
        ),
        (
            BACKEND_DIR / "uploads" / "course_3" / "39f478a12109_Lecture_07_-_ISO_9000.pdf",
            SAMPLE_PDF_DIR / "CMU_SE433_Lecture_7_ISO_9000.pdf",
        ),
    ]
    for src, dst in curated_copies:
        if src.exists():
            shutil.copy2(src, dst)
        elif not dst.exists():
            raise FileNotFoundError(f"Missing source PDF {src} and target {dst}")

    print("Prepared defense PDFs successfully:")
    for p in sorted(SAMPLE_PDF_DIR.glob("*.pdf")):
        print(f"  - backend/data/sample_pdfs/{p.name} ({p.stat().st_size} bytes)")
    demo_p = DEMO_ASSETS_DIR / "sample_upload_lecture.pdf"
    print(f"  - demo_assets/{demo_p.name} ({demo_p.stat().st_size} bytes)")


if __name__ == "__main__":
    prepare_all_assets()
