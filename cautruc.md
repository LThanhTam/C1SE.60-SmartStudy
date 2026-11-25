# 📘 Cấu Trúc Dự Án & Kiến Trúc Backend — SmartStudy AI (`C1SE.60`)

Tài liệu này mô tả chi tiết cấu trúc tổng thể của dự án **SmartStudy AI** và đi sâu giải thích **từng thư mục, từng file và luồng hoạt động của phần Backend** theo cách dễ hiểu nhất cho người mới bắt đầu làm quen với dự án.

---

## 1. Tổng Quan Cấu Trúc Dự Án (Root Directory)

```text
C1SE.60-SmartStudy/
├── backend/                     # ⚙️ MÃ NGUỒN BACKEND (FastAPI + SQLAlchemy + ChromaDB + RAG) -> TRỌNG TÂM
├── frontend/                    # 🎨 Giao diện người dùng (React 19 + Vite + TypeScript + Tailwind CSS)
├── computer-mcp/                # 🤖 Module MCP Server phụ trợ (nếu dùng tích hợp công cụ tự động hóa)
├── setup_env.bat                # 🚀 Script Windows cài đặt môi trường ảo & thư viện lần đầu (1-Click)
├── start_all.bat                # ▶️ Script bật đồng thời cả Backend (8000) và Frontend (5173)
├── start_backend.bat            # ▶️ Script bật riêng Backend
├── start_frontend.bat           # ▶️ Script bật riêng Frontend
├── README.md                    # 📄 Giới thiệu tổng quan dự án & kết quả Benchmark
├── HUONG_DAN_CHAY_DU_AN.md      # 📄 Hướng dẫn cài đặt và chạy dự án
├── GIT_GUIDE_C1SE60.md          # 📄 Quy trình làm việc Git của nhóm C1SE.60
└── cautruc.md                   # 📘 Tài liệu cấu trúc dự án & kiến trúc Backend (chính là file này)
```

### Công nghệ cốt lõi của Backend
| Thành phần | Công nghệ / Thư viện | Vai trò |
| :--- | :--- | :--- |
| **Web Framework** | **FastAPI** + **Uvicorn** | Xây dựng REST API hiệu năng cao, tự sinh tài liệu Swagger UI (`/docs`), hỗ trợ SSE Streaming |
| **ORM & CSDL Quan hệ** | **SQLAlchemy 2.0** + **SQLite 3** (Dev) / **PostgreSQL** (Prod) | Lưu trữ User, Role, Course, Enrollment, Document, Chunk, Chat, Quiz |
| **Vector Database** | **ChromaDB** (`PersistentClient`, không gian Cosine) | Lưu vector embedding của giáo trình PDF, tìm kiếm ngữ nghĩa siêu nhanh (~2.2ms) |
| **Xác thực & Bảo mật** | **PyJWT** (HS256) + **Bcrypt** (12 rounds) | Mã hóa mật khẩu, cấp phát Access/Refresh Token, phân quyền RBAC |
| **Validate Dữ liệu** | **Pydantic v2** + **pydantic-settings** | Kiểm tra dữ liệu JSON đầu vào/đầu ra và đọc cấu hình từ file `.env` |
| **Xử lý PDF** | **PyMuPDF (`fitz`)** + **pypdf** (Fallback) | Bóc tách văn bản từng trang giữ nguyên số trang (1-indexed) và chuẩn hóa tiếng Việt NFKC |
| **AI / LLM** | **Local / OpenAI / Gemini** (`httpx`) | Hỗ trợ chạy hoàn toàn Offline (`local`/`mock`) hoặc kết nối OpenAI (`gpt-4o-mini`) / Gemini (`gemini-1.5-flash`) |
| **Kiểm thử tự động** | **Pytest** + **FastAPI TestClient** | Kiểm thử đơn vị & tích hợp (Auth, RBAC, Ingestion, RAG, Quiz, Benchmark) |

---

## 2. Sơ Đồ Cây Thư Mục Chi Tiết Của Backend (`backend/`)

```text
backend/
├── .env.example                 # Mẫu file biến môi trường (copy thành `.env` để tùy chỉnh API Key, DB...)
├── requirements.txt             # Danh sách toàn bộ thư viện Python cần cài đặt
├── pytest.ini                   # Cấu hình chạy bộ test tự động Pytest
├── seed_full_demo.py            # Script nạp sẵn dữ liệu demo đầy đủ (Môn học + PDF mẫu + Quiz mẫu)
│
├── app/                         # 📦 GÓI MÃ NGUỒN CHÍNH CỦA ỨNG DỤNG BACKEND
│   ├── main.py                  # Điểm khởi đầu (Entry point): khởi tạo FastAPI, CORS, Lifespan, gắn Router
│   ├── config.py                # Quản lý toàn bộ cấu hình ứng dụng từ `.env` (JWT, DB, RAG, Upload limits)
│   ├── database.py              # Thiết lập SQLAlchemy Engine, SessionLocal, Base và Dependency `get_db()`
│   ├── initial_data.py          # Tự động tạo bảng DB & nạp dữ liệu nền (3 Roles, 3 tài khoản mẫu, môn CMU-SE 450)
│   │
│   ├── core/                    # 🔐 TẦNG BẢO MẬT & PHÂN QUYỀN (Security & RBAC)
│   │   ├── __init__.py
│   │   ├── security.py          # Băm/kiểm tra mật khẩu Bcrypt; tạo & giải mã JWT Access/Refresh Token
│   │   └── rbac.py              # Các cổng gác FastAPI Dependency: `get_current_user`, `get_current_active_user`, `require_roles`
│   │
│   ├── models/                  # 🗄️ TẦNG CƠ SỞ DỮ LIỆU (SQLAlchemy ORM - Định nghĩa các bảng SQL)
│   │   ├── __init__.py
│   │   ├── role.py              # Bảng `roles` & `RoleEnum` (ADMIN, LECTURER, STUDENT)
│   │   ├── user.py              # Bảng `users` (UUID, email, hashed_password, role_id, is_active)
│   │   ├── course.py            # Bảng `courses` (Môn học) & `course_enrollments` (Ghi danh lớp)
│   │   ├── document.py          # Bảng `documents` (File PDF + trạng thái) & `document_chunks` (Đoạn văn bản)
│   │   ├── chat.py              # Bảng `chat_sessions` (Phiên hỏi đáp) & `chat_messages` (Tin nhắn + citations JSON)
│   │   └── quiz.py              # Bảng `quizzes`, `quiz_questions`, `quiz_attempts`
│   │
│   ├── schemas/                 # 📋 TẦNG ĐỊNH DẠNG DỮ LIỆU (Pydantic DTO - Validate Input & Serialize Output)
│   │   ├── __init__.py
│   │   ├── role.py              # RoleBase, RoleResponse
│   │   ├── user.py              # UserCreate, StudentRegisterRequest (MSSV DTU), UserUpdateRole/Status, UserResponse
│   │   ├── auth.py              # LoginRequest, Token, TokenRefresh, TokenPayload
│   │   ├── course.py            # CourseCreate, CourseUpdate, CourseEnroll, CourseResponse
│   │   ├── document.py          # DocumentBase, DocumentResponse (kèm computed fields `page_count`, `lifecycle_status`)
│   │   ├── chat.py              # CitationItem, ChatQueryRequest, ChatMessageResponse, ChatSessionCreate/Update/Response
│   │   ├── quiz.py              # QuizGenerateRequest, QuizResponse, QuizSubmitRequest, QuizResultResponse, QuizAttemptResponse
│   │   └── evaluation.py        # BenchmarkMetricItem, EvaluationSummaryReport
│   │
│   ├── api/                     # 🌐 TẦNG GIAO TIẾP HTTP (REST API Controllers)
│   │   └── v1/
│   │       ├── api.py           # Bộ định tuyến tổng gom 7 router con dưới tiền tố `/api/v1`
│   │       └── endpoints/
│   │           ├── auth.py      # /api/v1/auth/*       (Đăng ký, Đăng ký SV DTU, Đăng nhập, Refresh, /me)
│   │           ├── admin.py     # /api/v1/admin/*      (Quản trị user, đổi role, khóa/mở tài khoản)
│   │           ├── courses.py   # /api/v1/courses/*    (Tạo/Xem/Xóa môn học, Ghi danh mã lớp, DS sinh viên)
│   │           ├── documents.py # /api/v1/courses/{id}/documents & /documents/{id}/* (Upload, Reindex, Download, Delete)
│   │           ├── rag_chat.py  # /api/v1/courses/{id}/chat-sessions & /chat-sessions/{id}/* (Query & SSE Stream)
│   │           ├── quizzes.py   # /api/v1/courses/{id}/quizzes & /quizzes/{id}/* (Sinh đề, Nộp bài, Lịch sử)
│   │           └── evaluation.py# /api/v1/evaluation/run (Chạy đo lường định lượng RAG Benchmark)
│   │
│   ├── services/                # 🧠 TẦNG NGHIỆP VỤ (Business Logic & Orchestration)
│   │   ├── __init__.py
│   │   ├── auth_service.py      # Logic đăng ký (chặn ADMIN, check MSSV K27-K32), đăng nhập, refresh token
│   │   ├── user_service.py      # Logic quản trị tài khoản cho Admin Portal
│   │   ├── course_service.py    # Logic tạo/xóa môn (dọn đồng bộ ChromaDB + file đĩa + SQL), kiểm tra quyền ghi danh
│   │   ├── document_service.py  # Bảo mật upload PDF (%PDF-, SHA-256, Path Traversal) & điều phối Ingestion 7 bước
│   │   ├── chat_service.py      # Điều phối hỏi đáp RAG đồng bộ và phát luồng SSE Streaming (`start`/`token`/`done`)
│   │   ├── quiz_service.py      # Điều phối sinh đề từ chunks, chấm điểm tự động và thống kê lịch sử làm bài
│   │   └── study_advisor_service.py # Cố vấn học tập AI phân tích lỗ hổng kiến thức theo chủ đề & số trang
│   │
│   └── rag/                     # 🤖 TẦNG LÕI TRÍ TUỆ NHÂN TẠO & RAG PIPELINE (80% In-House Code)
│       ├── __init__.py
│       ├── extractor.py         # Bước 1 Ingestion: Bóc tách PDF theo trang (PyMuPDF + pypdf), chuẩn hóa NFKC, chặn file scan
│       ├── chunker.py           # Bước 2 Ingestion: Cắt đoạn đệ quy (~600 ký tự, overlap 80-100) giữ nguyên số trang
│       ├── embedder.py          # Bước 3 Ingestion: Chuyển văn bản thành Vector (Local 384d offline hoặc OpenAI 1536d)
│       ├── vector_store.py      # Bước 4 Ingestion: Lưu trữ & truy vấn ChromaDB cách ly theo `course_id` & `document_id`
│       ├── retriever.py         # Truy xuất Top-K + Sentence-level Max Cosine + Lá chắn chống ảo giác (`compute_grounded_similarity`)
│       ├── prompt_builder.py    # Lắp ráp System Prompt ràng buộc nghiêm ngặt & định dạng `[Nguồn 1]`, `[Nguồn 2]`
│       ├── generator.py         # Gọi LLM (Mock/OpenAI/Gemini), chuẩn hóa thẻ trích dẫn `[1]` và ánh xạ `CitationItem`
│       ├── quiz_generator.py    # Sinh đề trắc nghiệm phân tầng theo lô (10 câu/lô), xác thực JSON & tổng hợp dự phòng
│       └── evaluator.py         # Chạy Ground-Truth Benchmark tính Recall@K, Citation Accuracy, Hallucination, Latency
│
├── data/                        # 💾 THƯ MỤC LƯU DỮ LIỆU THỰC TẾ
│   ├── ground_truth_eval.json   # Bộ 25 câu hỏi chuẩn (Ground-Truth) dùng đánh giá RAG Benchmark
│   ├── sample_pdfs/             # Giáo trình PDF mẫu (`Software_Engineering_Requirements_CMU.pdf`)
│   ├── uploaded_pdfs/           # File PDF người dùng tải lên (chia theo thư mục `course_{id}/`)
│   └── chroma_db/               # Dữ liệu Vector Database của ChromaDB lưu bền vững trên ổ đĩa
│
└── tests/                       # 🧪 BỘ KIỂM THỬ TỰ ĐỘNG (Pytest)
    ├── conftest.py              # Thiết lập DB SQLite trong RAM (`:memory:`) và thư mục Chroma/Upload tạm cho test
    ├── test_auth.py             # Test đăng ký, đăng nhập, JWT, Refresh token
    ├── test_rbac.py             # Test phân quyền ADMIN / LECTURER / STUDENT
    ├── test_admin.py            # Test các API quản trị người dùng
    ├── test_courses_and_quizzes.py # Test quản lý môn học, ghi danh và Quiz cơ bản
    ├── test_document_ingestion.py  # Test upload PDF, chặn file giả/rỗng/trùng, bóc tách & lập chỉ mục
    ├── test_rag_pipeline.py     # Test lõi RAG (Extractor, Chunker, Retriever, chống ảo giác, cách ly môn học)
    ├── test_sprint5_chat_rag.py # Test Chat RAG, SSE Streaming, chọn nguồn NotebookLM
    ├── test_sprint6_quiz.py     # Test sinh đề Quiz, nộp bài, chấm điểm, lịch sử làm bài
    ├── test_benchmark_evaluation.py # Test API đánh giá Benchmark
    └── test_audit_upload_and_quiz_20_30.py # Test kiểm toán bảo mật upload & sinh đề quy mô lớn 20-30 câu
```

---

## 3. Kiến Trúc Phân Lớp & Luồng Xử Lý Request (Dành Cho Người Mới)

Backend được tổ chức theo **Kiến trúc Phân lớp (Layered Architecture)** rất rõ ràng. Mỗi thư mục chỉ đảm nhận **đúng 1 trách nhiệm duy nhất**:

```mermaid
flowchart TD
    Client["Frontend (React / Swagger UI)"] -->|HTTP Request + JWT Bearer Token| Main["app/main.py (FastAPI + CORS)"]
    Main --> Router["app/api/v1/api.py (Router Tổng)"]
    Router --> Endpoint["app/api/v1/endpoints/*.py (Nhận Request & Validate Schema)"]
    Endpoint --> RBAC["app/core/rbac.py (Xác thực JWT & Kiểm tra Role)"]
    RBAC --> Service["app/services/*.py (Xử lý Nghiệp vụ & Phân quyền Tài nguyên)"]
    Service --> Models["app/models/*.py (SQLAlchemy ORM)"]
    Service --> RAG["app/rag/*.py (Lõi RAG Pipeline & AI)"]
    Models --> SQLDB[("SQLite / PostgreSQL")]
    RAG --> VectorDB[("ChromaDB Vector Store")]
    RAG --> LLM["LLM Provider (Mock / OpenAI / Gemini)"]
```

### Quy tắc vàng giúp người mới phân biệt các thư mục
1. **Muốn biết có những API nào, URL là gì?** -> Xem `app/api/v1/endpoints/`.
2. **Muốn biết dữ liệu gửi lên (Request Body) và trả về (Response JSON) có những trường nào?** -> Xem `app/schemas/`.
3. **Muốn biết luật nghiệp vụ (VD: ai được xóa tài liệu, check MSSV thế nào, chấm điểm ra sao)?** -> Xem `app/services/`.
4. **Muốn biết Database có bảng nào, cột nào, khóa ngoại nối đi đâu?** -> Xem `app/models/`.
5. **Muốn biết AI đọc PDF, cắt đoạn, tìm kiếm vector, chống bịa đặt và sinh Quiz như thế nào?** -> Xem `app/rag/`.
6. **Muốn biết mật khẩu mã hóa thế nào, JWT hoạt động ra sao?** -> Xem `app/core/`.

---

## 4. Thiết Kế Cơ Sở Dữ Liệu Quan Hệ (ERD)

Hệ thống gồm **11 bảng chính** được định nghĩa bằng SQLAlchemy 2.0 trong `app/models/`:

```mermaid
erDiagram
    ROLES ||--o{ USERS : "gán vai trò"
    USERS ||--o{ COURSES : "tạo môn (creator_id)"
    USERS ||--o{ COURSE_ENROLLMENTS : "ghi danh"
    COURSES ||--o{ COURSE_ENROLLMENTS : "có sinh viên"
    COURSES ||--o{ DOCUMENTS : "chứa giáo trình"
    USERS ||--o{ DOCUMENTS : "tải lên (uploader_id)"
    DOCUMENTS ||--o{ DOCUMENT_CHUNKS : "cắt thành đoạn"
    COURSES ||--o{ CHAT_SESSIONS : "có phiên chat"
    USERS ||--o{ CHAT_SESSIONS : "sở hữu phiên"
    CHAT_SESSIONS ||--o{ CHAT_MESSAGES : "chứa tin nhắn"
    COURSES ||--o{ QUIZZES : "có bộ đề"
    QUIZZES ||--o{ QUIZ_QUESTIONS : "gồm câu hỏi"
    QUIZZES ||--o{ QUIZ_ATTEMPTS : "có lượt làm bài"
    USERS ||--o{ QUIZ_ATTEMPTS : "thực hiện"
```

| Tên Bảng | Model (`app/models/`) | Mô tả ngắn gọn |
| :--- | :--- | :--- |
| `roles` | `Role` (`role.py`) | 3 vai trò cố định: `ADMIN`, `LECTURER`, `STUDENT`. |
| `users` | `User` (`user.py`) | Tài khoản người dùng (khóa chính UUID, mật khẩu băm Bcrypt, trạng thái `is_active`). |
| `courses` | `Course` (`course.py`) | Lớp học phần (`course_code`, mã tham gia 6 ký tự `enrollment_code`, `creator_id`). |
| `course_enrollments` | `CourseEnrollment` (`course.py`) | Bảng trung gian ghi nhận sinh viên đã tham gia môn học nào (ràng buộc duy nhất `(course_id, user_id)`). |
| `documents` | `Document` (`document.py`) | Siêu dữ liệu file PDF (`file_path`, `file_hash` SHA-256, `total_pages`, `total_chunks`, `status`). |
| `document_chunks` | `DocumentChunk` (`document.py`) | Từng đoạn văn bản ~600 ký tự đã cắt từ PDF, lưu kèm `page_number` và `vector_id` nối với ChromaDB. |
| `chat_sessions` | `ChatSession` (`chat.py`) | Phiên hỏi đáp RAG cô lập theo `course_id` và `user_id`. |
| `chat_messages` | `ChatMessage` (`chat.py`) | Từng tin nhắn `user`/`assistant`, kèm mảng JSON `citations` và cờ `has_insufficient_info`. |
| `quizzes` | `Quiz` (`quiz.py`) | Bộ đề trắc nghiệm gắn với một môn học. |
| `quiz_questions` | `QuizQuestion` (`quiz.py`) | Từng câu hỏi 4 phương án JSON, đáp án đúng (0..3), lời giải thích và nguồn `source_document` + `source_page`. |
| `quiz_attempts` | `QuizAttempt` (`quiz.py`) | Lịch sử nộp bài làm trắc nghiệm (điểm số, thời gian làm bài, mảng đáp án đã chọn). |

---

## 5. Kiến Trúc Lõi RAG Pipeline (Điểm Nhấn Kỹ Thuật)

Hệ thống RAG trong `app/rag/` gồm **2 dây chuyền hoạt động chặt chẽ**:

### Nhánh A: Ingestion Pipeline (Nạp tài liệu PDF -> Vector Store)
Kích hoạt khi gọi `POST /api/v1/courses/{course_id}/documents` (`document_service.py`):

```mermaid
flowchart LR
    PDF["File PDF Upload"] --> Sec["Bảo mật: %PDF-, <=25MB, SHA-256, Sanitize"]
    Sec --> Ext["extractor.py: Bóc tách từng trang (1-indexed) + NFKC + Chặn PDF scan"]
    Ext --> Chk["chunker.py: Cắt đệ quy ~600 ký tự, overlap 100, giữ page_number"]
    Chk --> Emb["embedder.py: Tạo Vector theo batch 32-64 (Local 384d / OpenAI 1536d)"]
    Emb --> Vec[("vector_store.py: Upsert vào ChromaDB kèm course_id & document_id")]
    Chk --> SQL[("Lưu DocumentChunk vào SQL DB -> Status: INDEXED")]
```

### Nhánh B: Retrieval & Generation Pipeline (Hỏi đáp RAG + Chống ảo giác)
Kích hoạt khi gọi `POST /api/v1/chat-sessions/{session_id}/query` hoặc `/query/stream` (`chat_service.py`):

```mermaid
flowchart LR
    Q["Câu hỏi sinh viên"] --> EmbQ["embedder.py: Biến câu hỏi thành Vector"]
    EmbQ --> VSearch["vector_store.py: Tìm Top-K (Lọc cứng course_id + selected_document_ids)"]
    VSearch --> Guard["retriever.py: Sentence Max Cosine + Grounded Similarity >= 0.50"]
    Guard -->|Không đạt ngưỡng| Reject["Trả về INSUFFICIENT_INFO_MESSAGE (0% Ảo giác)"]
    Guard -->|Đạt ngưỡng| Prompt["prompt_builder.py: Ghép System Prompt + [Nguồn 1], [Nguồn 2]..."]
    Prompt --> Gen["generator.py: Gọi LLM (Mock/OpenAI/Gemini) + Ánh xạ CitationItem"]
    Gen --> Out["Trả JSON hoặc SSE Stream (event: start -> token -> done)"]
```

---

## 6. Danh Sách Toàn Bộ API Endpoints (`/api/v1`)

| Nhóm | Method | Đường dẫn (Endpoint) | Quyền truy cập | Chức năng chính |
| :--- | :---: | :--- | :--- | :--- |
| **Health** | `GET` | `/health` | Công khai | Kiểm tra trạng thái sống của server |
| **Auth** | `POST` | `/api/v1/auth/register` | Công khai | Đăng ký tài khoản (STUDENT / LECTURER) |
| **Auth** | `POST` | `/api/v1/auth/register-student` | Công khai | Đăng ký SV ĐH Duy Tân (xác thực MSSV K27–K32) |
| **Auth** | `POST` | `/api/v1/auth/login` | Công khai | Đăng nhập -> nhận `access_token` & `refresh_token` |
| **Auth** | `POST` | `/api/v1/auth/refresh` | Công khai | Dùng `refresh_token` xin cấp lại token mới |
| **Auth** | `GET` | `/api/v1/auth/me` | Đã đăng nhập | Lấy hồ sơ người dùng hiện tại |
| **Admin** | `GET` | `/api/v1/admin/users` | `ADMIN` | Danh sách user (phân trang, lọc role, tìm kiếm) |
| **Admin** | `GET` | `/api/v1/admin/users/{user_id}` | `ADMIN` | Xem chi tiết 1 user |
| **Admin** | `PUT` | `/api/v1/admin/users/{user_id}/role` | `ADMIN` | Đổi vai trò của user |
| **Admin** | `PUT` | `/api/v1/admin/users/{user_id}/status` | `ADMIN` | Khóa / mở khóa tài khoản user |
| **Courses** | `POST` | `/api/v1/courses/` | `ADMIN`, `LECTURER` | Tạo môn học mới (tự sinh mã lớp 6 ký tự) |
| **Courses** | `GET` | `/api/v1/courses/` | Đã đăng nhập | Danh sách môn học theo đúng vai trò |
| **Courses** | `GET` | `/api/v1/courses/{course_id}` | Thành viên môn | Xem chi tiết môn học |
| **Courses** | `POST` | `/api/v1/courses/enroll` | Đã đăng nhập | Ghi danh vào môn bằng mã lớp 6 ký tự |
| **Courses** | `GET` | `/api/v1/courses/{course_id}/students` | Đã đăng nhập | Danh sách sinh viên đã ghi danh |
| **Courses** | `DELETE` | `/api/v1/courses/{course_id}` | `ADMIN`, GV tạo môn | Xóa môn học (SQL + ChromaDB + file vật lý) |
| **Documents** | `POST` | `/api/v1/courses/{course_id}/documents` | Thành viên môn | Upload PDF & chạy trọn gói RAG Ingestion |
| **Documents** | `GET` | `/api/v1/courses/{course_id}/documents` | Thành viên môn | Danh sách tài liệu PDF của môn học |
| **Documents** | `GET` | `/api/v1/documents/{document_id}` | Thành viên môn | Xem metadata & trạng thái xử lý tài liệu |
| **Documents** | `POST` | `/api/v1/documents/{document_id}/reindex` (`/retry`) | Người tải / GV / Admin | Lập chỉ mục vector lại cho tài liệu |
| **Documents** | `GET` | `/api/v1/documents/{document_id}/download` | Thành viên môn | Tải xuống / xem file PDF gốc |
| **Documents** | `DELETE` | `/api/v1/documents/{document_id}` | Người tải / GV / Admin | Xóa tài liệu đồng bộ (ChromaDB + Đĩa + SQL) |
| **RAG Chat** | `POST` | `/api/v1/courses/{course_id}/chat-sessions` | Đã đăng nhập | Tạo phiên hỏi đáp mới trong môn học |
| **RAG Chat** | `GET` | `/api/v1/courses/{course_id}/chat-sessions` | Đã đăng nhập | Liệt kê các phiên hỏi đáp của user trong môn |
| **RAG Chat** | `GET` | `/api/v1/chat-sessions/{session_id}/messages` | Chủ phiên / Admin | Xem toàn bộ lịch sử tin nhắn & trích dẫn |
| **RAG Chat** | `POST` | `/api/v1/chat-sessions/{session_id}/query` | Chủ phiên / Admin | Gửi câu hỏi RAG (trả JSON đồng bộ) |
| **RAG Chat** | `POST` | `/api/v1/chat-sessions/{session_id}/query/stream` | Chủ phiên / Admin | Gửi câu hỏi RAG (SSE Streaming từng token) |
| **RAG Chat** | `PATCH` | `/api/v1/chat-sessions/{session_id}` | Chủ phiên / Admin | Đổi tên phiên trò chuyện |
| **RAG Chat** | `DELETE` | `/api/v1/chat-sessions/{session_id}` | Chủ phiên / Admin | Xóa phiên trò chuyện |
| **Quizzes** | `POST` | `/api/v1/courses/{course_id}/quizzes/generate` | Thành viên môn / GV | Sinh bộ đề trắc nghiệm AI từ giáo trình |
| **Quizzes** | `GET` | `/api/v1/courses/{course_id}/quizzes` | Đã đăng nhập | Danh sách bộ đề Quiz trong môn |
| **Quizzes** | `GET` | `/api/v1/quizzes/{quiz_id}` | Đã đăng nhập | Lấy chi tiết câu hỏi để làm bài |
| **Quizzes** | `POST` | `/api/v1/quizzes/{quiz_id}/submit` | Đã đăng nhập | Nộp bài -> chấm điểm + lời giải + nguồn trang |
| **Quizzes** | `PUT` | `/api/v1/quizzes/{quiz_id}` | `ADMIN`, `LECTURER` | Sửa tiêu đề / mô tả bài Quiz |
| **Quizzes** | `DELETE` | `/api/v1/quizzes/{quiz_id}` | `ADMIN`, `LECTURER` | Xóa bài Quiz |
| **Quizzes** | `GET` | `/api/v1/quizzes/{quiz_id}/attempts` | Đã đăng nhập | Lịch sử làm bài của 1 bộ đề Quiz |
| **Quizzes** | `GET` | `/api/v1/courses/{course_id}/quiz-attempts` | Đã đăng nhập | Lịch sử làm Quiz toàn môn (vẽ biểu đồ tiến độ) |
| **Evaluation** | `POST` | `/api/v1/evaluation/run` | `ADMIN`, `LECTURER` | Chạy đánh giá RAG Benchmark trên tập Ground-Truth |

---

## 7. Lộ Trình Đọc Code Gợi Ý Cho Người Mới (30 Phút Nắm Trọn Backend)

Nếu bạn lần đầu mở mã nguồn Backend (tất cả các file trong `backend/app/` đều đã được chú thích chi tiết bằng tiếng Việt), hãy đọc theo đúng thứ tự 5 chặng sau:

1. **Chặng 1 — Khởi động & Cấu hình (5 phút)**:
   `app/config.py` -> `app/database.py` -> `app/main.py` -> `app/initial_data.py`
2. **Chặng 2 — Bảo mật & Phân quyền (5 phút)**:
   `app/core/security.py` -> `app/core/rbac.py` -> `app/services/auth_service.py`
3. **Chặng 3 — Dữ liệu & Quan hệ bảng (5 phút)**:
   `app/models/user.py` -> `course.py` -> `document.py` -> `chat.py` -> `quiz.py`
4. **Chặng 4 — Luồng Nạp PDF & Hỏi Đáp RAG (10 phút)**:
   `app/services/document_service.py` -> `app/rag/extractor.py` -> `chunker.py` -> `embedder.py` -> `vector_store.py` -> `retriever.py` -> `prompt_builder.py` -> `generator.py` -> `app/services/chat_service.py`
5. **Chặng 5 — Sinh Quiz & Đo lường Benchmark (5 phút)**:
   `app/rag/quiz_generator.py` -> `app/services/quiz_service.py` -> `app/rag/evaluator.py`

---

## 8. Hướng Dẫn Chạy Backend & Kiểm Thử

```bash
# 1. Di chuyển vào thư mục backend và tạo môi trường ảo
cd backend
python -m venv venv
venv\Scripts\activate

# 2. Cài đặt thư viện
pip install -r requirements.txt

# 3. (Tùy chọn) Nạp sẵn giáo trình PDF mẫu + Quiz mẫu
python seed_full_demo.py

# 4. Khởi động Backend Server (cổng 8000)
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# 5. Chạy toàn bộ bộ kiểm thử tự động Pytest
pytest -v
```

- **Swagger UI (Thử nghiệm trực tiếp mọi API)**: http://127.0.0.1:8000/docs
- **Kiểm tra trạng thái Server**: http://127.0.0.1:8000/health
