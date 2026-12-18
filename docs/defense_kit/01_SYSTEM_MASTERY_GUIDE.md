# TÀI LIỆU 1: HƯỚNG DẪN LÀM CHỦ TOÀN DIỆN HỆ THỐNG SMARTSTUDY AI (SYSTEM MASTERY GUIDE)

> **Dự án:** SmartStudy AI (`SS-APLA` — *AI-Powered Learning Assistant Based on Course Materials*)  
> **Học phần:** Capstone Project 1 (`CMU-SE 450`) — Nhóm `C1SE.60` — Viện Đào tạo Quốc tế, Đại học Duy Tân (DTU)  
> **Giảng viên hướng dẫn:** TS. Hong Soon Goo  
> **Mục đích tài liệu:** Giúp thành viên bảo vệ nắm trọn vẹn kiến trúc tổng thể, ranh giới tự chủ kỹ thuật và 5 luồng dữ liệu End-to-End dựa trên **100% mã nguồn thực tế** của repository hiện tại.

---

## 1. Bối cảnh & Tính phức tạp kỹ thuật (Complex Engineering Problem)

### 1.1. Bài toán thực tế trong đào tạo đại học
Trong môi trường học tập đại học (đặc biệt các học phần chuyên ngành CMU-SE có slide/giáo trình song ngữ Anh–Việt hàng trăm trang), sinh viên thường sử dụng trực tiếp các chatbot AI đại trà (như ChatGPT, Gemini Web) để hỏi bài và ôn thi. Cách tiếp cận này gây ra **4 vấn đề nghiêm trọng về mặt Kỹ thuật Phần mềm và Quản lý Đào tạo (MIS)**:

1. **Rủi ro Ảo giác & Lệch đề cương (Hallucination & Curriculum Drift):** LLM phổ thông trả lời từ tri thức mở trên Internet thay vì bám sát định nghĩa, quy ước, ngưỡng thiết kế hoặc giáo trình chính thức của giảng viên tại Đại học Duy Tân.
2. **Thiếu khả năng Kiểm chứng Nguồn gốc (Lack of Verifiable Provenance):** Câu trả lời không dẫn chiếu được tên file PDF, số trang gốc (`page_number`) hay đoạn trích nguyên văn (`snippet`) để sinh viên kiểm chứng tức thì.
3. **Không có Cô lập Môn học & Phân quyền Học thuật (No Course Isolation & RBAC):** Công cụ cá nhân không hỗ trợ mô hình lớp học (Giảng viên quản trị nguồn tri thức chung cho lớp, Sinh viên ghi danh bằng mã lớp 6 ký tự, Admin quản trị toàn hệ thống và siêu tham số RAG).
4. **Đứt gãy vòng khép kín Ôn tập & Chẩn đoán Lỗ hổng (Disconnected Assessment Loop):** Chatbot đại trà không thể sinh đề kiểm tra 20–30 câu theo độ khó Bloom bám sát từng trang PDF, chấm điểm lưu lịch sử phía server, phân tích chủ đề hay sai và nối ngược lại phần chat để ôn tập đúng trang giáo trình bị hổng.

### 1.2. Bảng So sánh Khác biệt Cốt lõi của SmartStudy AI

| Tiêu chí Kỹ thuật & Nghiệp vụ | ChatGPT / Gemini Web | Google NotebookLM | LMS truyền thống (Moodle / Canvas) | **SmartStudy AI (Nhóm C1SE.60)** |
| :--- | :--- | :--- | :--- | :--- |
| **Phạm vi tri thức (Knowledge Scope)** | Tri thức mở Internet; dễ suy diễn ngoài giáo trình | Notebook cá nhân tự tải, không có khái niệm môn học/lớp học | Lưu file PDF tĩnh, không có truy vấn ngữ nghĩa RAG | **Cô lập đa tầng** theo `course_id` (PostgreSQL + ChromaDB `where` filter) và `selected_document_ids` |
| **Truy vết trích dẫn (Citation Traceability)** | Không gắn số trang slide giảng viên | Có trích dẫn đoạn text, không tích hợp quy trình lớp học | Không có | **Trích dẫn cấp trang PDF** (`[1]`, `[2]`), highlight `<mark>`, mở **trọn trang PDF gốc** (Inline Range + PyMuPDF PNG 150 DPI) |
| **Chốt chặn Chống ảo giác (Anti-Hallucination)** | Dễ trả lời bịa đặt khi không biết | Tốt nhưng là hộp đen, không chỉnh được ngưỡng | Không áp dụng | **Guardrail 2 tầng**: Hybrid Reranker + `GENERIC_FRAMING_BIGRAMS` + cắt ngưỡng `cosine_threshold = 0.50` (`rag_configs`), chặn 100% câu hỏi bẫy |
| **Vòng khép kín Quiz & Study Advisor** | Sinh câu hỏi tự do, không lưu tiến độ lớp | Không có chấm điểm & thống kê lớp học | Quiz phải soạn tay thủ công | **Stratified Multi-Batch Quiz (20–30 câu)** + chấm điểm Backend + **StudyAdvisorService** chỉ rõ *Chủ đề yếu + Tên file + Số trang* + nút hỏi tiếp RAG Chat |
| **Phân quyền & Đo lường (RBAC & Benchmark)** | Không có phân quyền đào tạo | Không phân quyền `Student / Lecturer / Admin` | Có RBAC nhưng không có Benchmark AI | **RBAC 3 vai trò** (`JWT HS256` + `token_version`) + **Admin Benchmark Runner** đo `Recall@K`, `Citation Accuracy`, `Hallucination Rate`, `Cosine Safety Margin` |

### 1.3. 4 Yếu tố khẳng định Tính phức tạp Kỹ thuật (Complex Engineering Problem)
1. **Đa thành phần đồng bộ 3 lớp lưu trữ (3-Layer State Synchronization):** Đồng bộ hóa giao dịch ACID trên **PostgreSQL/SQLite** (`documents`, `document_chunks`), vector HNSW trên **ChromaDB** (`smartstudy_course_chunks`) và file nhị phân vật lý trên đĩa (`uploads/course_{id}/`), có cơ chế savepoint rollback và công cụ kiểm định/tự sửa lỗi mồ côi (`backend/scripts/check_data_consistency.py`).
2. **Xử lý ngôn ngữ Tiếng Việt có dấu & không dấu ngoại tuyến (Bilingual Vietnamese Hybrid RAG):** Kết hợp trích xuất chuẩn hóa Unicode `NFKC` (`PageTrackedExtractor.clean_text`), gập dấu `NFKD` + xử lý `đ/Đ -> d` (`strip_vietnamese_accents`), vector hóa lai 384 chiều (token gốc + character 3-gram + `vi:` folded bridge) và chấm điểm lai ngữ nghĩa + từ khóa chuyên ngành (`compute_grounded_similarity`).
3. **Truyền phát thời gian thực không nghẽn kết nối (Non-blocking SSE Streaming):** Giải phóng SQLAlchemy DB connection **trước khi** mở vòng lặp stream LLM (`ChatService.stream_query_rag`) và tắt buffer ở tầng Nginx (`proxy_buffering off`), tránh cạn kiệt connection pool khi nhiều sinh viên hỏi cùng lúc.
4. **Độ tin cậy cao & Kiểm định định lượng tách lớp (Decoupled RAG Evaluation):** Đánh giá độc lập tầng truy xuất (`Recall@4`) với tầng sinh trích dẫn (`Citation Accuracy`), phân biệt câu bẫy ngoài miền (`out_of_domain`) và cận miền/chéo môn (`near_domain`), đồng thời giữ được chế độ fallback 100% offline (`GroundedMockLLMService`) không phụ thuộc mạng ngoài.

---

## 2. Kiến trúc Tổng thể & Tech Stack Thực tế

### 2.1. Tech Stack kiểm chứng trực tiếp từ cấu hình dự án

#### Backend (`SmartStudy/backend/requirements.txt` & `SmartStudy/backend/Dockerfile`)
- **Runtime:** Python `3.12` (`python:3.12-slim`)
- **Web Framework & ASGI Server:** `fastapi>=0.115.0`, `uvicorn[standard]>=0.30.0`, `gunicorn>=22.0.0` (chạy `uvicorn.workers.UvicornWorker` trong `backend/docker-entrypoint.sh`)
- **ORM & Database Drivers:** `sqlalchemy>=2.0.0`, `psycopg2-binary>=2.9.9` (PostgreSQL 16 Alpine trong Docker Prod; SQLite WAL trong Dev/Test)
- **Validation & Settings:** `pydantic>=2.8.0`, `pydantic-settings>=2.4.0`, `email-validator>=2.2.0`
- **Security & Upload:** `pyjwt>=2.9.0`, `bcrypt>=4.2.0`, `python-multipart>=0.0.9`
- **RAG, PDF & Vector Engine:** `pymupdf>=1.24.0` (`import pymupdf`), `numpy>=1.26.0`, `chromadb>=1.0.0,<2.0.0` (Docker Prod dùng image `chromadb/chroma:1.5.9`), `httpx>=0.27.0`
- **Testing:** `pytest>=8.3.0`

#### Frontend (`SmartStudy/frontend/package.json` & `SmartStudy/frontend/Dockerfile`)
- **Core UI:** `react ^19.2.8`, `react-dom ^19.2.8`, `typescript ~6.0.2`, `vite ^8.3.0`, `@vitejs/plugin-react ^6.1.1`
- **HTTP & Icons:** `axios ^1.20.0`, `lucide-react ^1.52.0`
- **Styling & State Management:** Pure Custom CSS Design System (`frontend/src/index.css`, `frontend/src/styles/landing.css`) với CSS Variables hỗ trợ Light/Dark mode (`ThemeContext.tsx`), và React Context (`AuthContext.tsx`). *(Lưu ý kỹ thuật: Mã nguồn hiện tại **không** dùng Tailwind CSS, **không** dùng Zustand/Redux, **không** dùng thư viện parser Markdown/KaTeX ngoài mà tự cài đặt parser trích dẫn `renderGroundedContent` trong `ChatView.tsx`).*
- **Lint & Test:** `oxlint ^1.81.0`, `vitest ^4.1.12`, `jsdom ^31.0.1`, `@testing-library/react ^16.3.3`, `@testing-library/jest-dom ^7.0.1`, `@testing-library/user-event ^14.6.14`

#### Infrastructure & Orchestration (`docker-compose.prod.yml`, `deploy/nginx/*.conf`)
- **Reverse Proxy & Static Serving:** `nginx:1.27-alpine` (`deploy/nginx/default.conf`, `deploy/nginx/https.conf`, `frontend/nginx.conf`), domain `smartstudydtu.online`
- **Relational Database:** `postgres:16-alpine` (13 bảng chuẩn hóa, volume `pg_data`, mem_limit `512m`)
- **Vector Store Service:** `chromadb/chroma:1.5.9` (HTTP Server `:8000`, volume `chroma_data`, mem_limit `896m`)
- **Backend Container:** non-root `appuser`, volume `uploads_data`, mem_limit `1280m`
- **Frontend Container:** Nginx, ports `80` & `443`, mem_limit `192m`, mount `/etc/letsencrypt` & `./deploy/certbot/www`

### 2.2. Lược đồ Cơ sở Dữ liệu Quan hệ (13 Bảng Chuẩn hóa trong `backend/app/models/`)
1. `roles` (`role.py`): 3 vai trò cố định `ADMIN`, `LECTURER`, `STUDENT`.
2. `users` (`user.py`): UUID `id`, `email` (unique index), `full_name`, `hashed_password`, `student_code`, `phone`, `department`, `role_id`, `is_active`, `token_version`.
3. `courses` (`course.py`): `id`, `course_code` (unique), `title`, `description`, `semester`, `enrollment_code` (6 ký tự unique), `creator_id`.
4. `course_enrollments` (`course.py`): `course_id`, `user_id`, `enrolled_at` + `UniqueConstraint("course_id", "user_id")`.
5. `documents` (`document.py`): `id`, `course_id`, `uploader_id`, `title`, `file_name`, `file_path`, `file_size`, `file_hash` (SHA-256 index), `mime_type`, `total_pages`, `total_chunks`, `status` (`Enum(DocumentStatus)`), `error_message`.
6. `document_chunks` (`document.py`): `id`, `document_id`, `course_id`, `chunk_index`, `page_number`, `content`, `token_count`, `vector_id`.
7. `chat_sessions` (`chat.py`): UUID `id`, `course_id`, `user_id`, `title`.
8. `chat_messages` (`chat.py`): UUID `id`, `session_id`, `role`, `content`, `citations` (JSON), `has_insufficient_info`.
9. `quizzes` (`quiz.py`): `id`, `course_id`, `creator_id`, `title`, `description`, `difficulty`, `selected_document_ids` (JSON), `total_questions`.
10. `quiz_questions` (`quiz.py`): `id`, `quiz_id`, `question_index`, `question_text`, `options` (JSON 4 phần tử), `correct_option_index`, `correct_option`, `explanation`, `topic`, `source_document`, `source_document_id`, `source_page`, `source_snippet`.
11. `quiz_attempts` (`quiz.py`): UUID `id`, `quiz_id`, `user_id`, `score`, `total_questions`, `score_scale_10`, `grade_label`, `duration_seconds`, `user_answers` (JSON), `study_advice` (JSON).
12. `quiz_attempt_answers` (`quiz.py`): `id`, `attempt_id`, `question_id`, `selected_option`, `selected_option_index`, `correct_option`, `is_correct`.
13. `rag_configs` (`rag_config.py`): Singleton `id=1` lưu `cosine_threshold`, `top_k`, `chunk_size`, `chunk_overlap`.

### 2.3. Sơ đồ Kiến trúc Hệ thống Production (Mermaid)

```mermaid
flowchart LR
    User["Trình duyệt người dùng<br/>(React 19 SPA + Fetch SSE)"] -->|"HTTP :80 / HTTPS :443<br/>(Domain: smartstudydtu.online)"| Nginx["Nginx 1.27 Reverse Proxy<br/>(client_max_body_size 30M<br/>proxy_buffering off • Range PDF)"]

    Nginx -->|"Static Assets /assets/* & /*"| Static["React Dist Bundle<br/>(/usr/share/nginx/html)"]
    Nginx -->|"/api/v1/* (REST, SSE, PDF)"| Backend["FastAPI + Gunicorn<br/>(UvicornWorker • appuser non-root)"]

    Backend -->|"SQLAlchemy 2.0 ORM<br/>(pool_pre_ping=True, 13 bảng)"| Postgres[("PostgreSQL 16 Alpine<br/>Volume: pg_data")]
    Backend -->|"Chroma HttpClient :8000<br/>(hnsw:space=cosine • where course_id)"| Chroma[("ChromaDB 1.5.9 Server<br/>Volume: chroma_data")]
    Backend -->|"Đọc/Ghi PDF & Render PNG 150 DPI<br/>(PyMuPDF + Path Traversal Guard)"| Disk[("Uploads Storage<br/>/app/uploads • Volume: uploads_data")]
    Backend -->|"HTTPS API (httpx)<br/>(Gemini 3.5 Flash Lite / GPT-4o-mini<br/>hoặc OpenAI Embeddings)"| ExtAI["External Foundation AI APIs<br/>(Có GroundedMockLLMService Offline)"]
```

---

## 3. Bảng Ranh giới Tự chủ Kỹ thuật (Technical Ownership Matrix)

Bảng này giúp trả lời dứt khoát câu hỏi của Hội đồng: *"Nhóm tự thiết kế và lập trình những gì, hay chỉ là API wrapper?"*.

| Nhóm Thành phần | Tên Module / Thành phần | Đường dẫn & Ký hiệu trong Repo | Mục đích & Đóng góp kỹ thuật |
| :--- | :--- | :--- | :--- |
| **(1) TỰ THIẾT KẾ & LẬP TRÌNH 100% (In-house Engineering)** | **Page-Tracked PDF Extractor & NFKC Cleaner** | `backend/app/rag/extractor.py` (`PageTrackedExtractor`) | Đọc PDF giữ nguyên `page_number` 1-indexed, chuẩn hóa Unicode `NFKC` cho tiếng Việt, xóa `\xa0`/`\u200b`/`\xad`, chặn PDF scan/rỗng (`< 50` ký tự hoặc `< 20` ký tự chữ-số), trích text từng trang và render PNG 150 DPI. |
| **(1) TỰ THIẾT KẾ & LẬP TRÌNH 100%** | **Recursive Page-Aware Chunker** | `backend/app/rag/chunker.py` (`RecursivePageChunker`, `PageAwareChunk`) | Chia đoạn đệ quy theo ranh giới ngữ nghĩa (`\n\n`, `\n`, `. `, `? `, `! `, `; `, `, `, ` `) với `chunk_size=600`, `overlap=100`, **không cắt chéo qua ranh giới trang**, kế thừa trọn vẹn `course_id`, `document_id`, `doc_name`, `page_number`, `chunk_index`. |
| **(1) TỰ THIẾT KẾ & LẬP TRÌNH 100%** | **Vietnamese Accent-Folded Local Embedder** | `backend/app/rag/embedder.py` (`strip_vietnamese_accents`, `LocalDeterministicEmbeddingService`) | Chuẩn hóa `đ/Đ -> d` + `NFKD` bỏ dấu kết hợp vector 384 chiều chuẩn hóa L2 (MD5 unigram + SHA-256 char 3-gram trọng số `0.30` + token bỏ dấu tiền tố `vi:` trọng số `0.65`), hỗ trợ truy vấn tiếng Việt có dấu & không dấu. |
| **(1) TỰ THIẾT KẾ & LẬP TRÌNH 100%** | **Course & Document Scoped Retriever + Hybrid Reranker** | `backend/app/rag/retriever.py` (`CourseScopedRetriever`, `compute_grounded_similarity`, `GENERIC_FRAMING_BIGRAMS`) | Cô lập vector theo `course_id` + `selected_document_ids`; over-fetch `min(40, max(k*6, 24))` ứng viên; chấm điểm câu (sentence-level dot product) + kiểm tra độ phủ từ khóa & bigram chuyên ngành, loại bỏ các bigram khung chung như `"định nghĩa"`, `"công thức"`. |
| **(1) TỰ THIẾT KẾ & LẬP TRÌNH 100%** | **Anti-Hallucination Guardrail & Grounded Prompt Builder** | `backend/app/rag/prompt_builder.py` (`GroundedPromptBuilder`), `backend/app/rag/generator.py` (`GroundedAnswerGenerator`) | Chặn 2 tầng: (1) Nếu không có chunk đạt `cosine_threshold` thì dừng trước khi gọi LLM, trả ngay `INSUFFICIENT_INFO_MESSAGE` + `citations=[]`; (2) Ép System Prompt chỉ dùng ngữ cảnh được cấp và gắn `[1]`, `[2]`. |
| **(1) TỰ THIẾT KẾ & LẬP TRÌNH 100%** | **Citation Mapping Engine & Full PDF Page Viewer** | `generator.py` (`_finalize_answer`), `documents.py` (`/pages/{p}`, `/file`, `/render`), `CitationDrawer.tsx`, `highlightText.tsx` | Chuẩn hóa mọi biến thể badge `[Nguồn 1]`, `[1][1]` thành `[1]`, ánh xạ `1-indexed` trực tiếp vào metadata của chunk đã retrieve (chống bịa số trang), highlight `<mark>` trên toàn văn trang gốc và mở trình xem PDF Range + ảnh PNG. |
| **(1) TỰ THIẾT KẾ & LẬP TRÌNH 100%** | **SSE Streaming Orchestrator & Native Fetch Parser** | `chat_service.py` (`stream_query_rag`), `rag_chat.py` (`ask_question_rag_stream`), `ChatView.tsx` (`processSseFrame`) | Giải phóng DB connection pool trước khi stream, phát sự kiện `start`/`token`/`done`/`error`, tự động refresh JWT khi fetch SSE gặp `401` mà không mất khung dữ liệu bị cắt giữa chừng. |
| **(1) TỰ THIẾT KẾ & LẬP TRÌNH 100%** | **Stratified Multi-Batch Quiz Generator & Study Advisor** | `quiz_generator.py` (`QuizGenerator`), `quiz_service.py`, `study_advisor_service.py` (`StudyAdvisorService`) | Lấy mẫu phân tầng xoay vòng `(document_id, page_number)`, chia batch 10 câu (`BATCH_SIZE=10`), kiểm định Pydantic `GeneratedQuestionSchema` + fallback tất định; chấm điểm server-side và gom lỗi sai theo chủ đề + tài liệu + trang để tư vấn ôn tập. |
| **(1) TỰ THIẾT KẾ & LẬP TRÌNH 100%** | **Decoupled Benchmark Suite & 3-Layer Consistency Auditor** | `evaluator.py` (`BenchmarkEvaluator`), `evaluation.py`, `check_data_consistency.py` | Tách độc lập `Recall@K` với `Citation Accuracy`, đo `OOD` vs `near_domain`, `False Refusal Rate`, `Guardrail F1`, `Cosine Safety Margin` và tự kiểm tra/sửa lệch giữa SQL DB ↔ ChromaDB ↔ `uploads/`. |
| **(2) Thư viện Mã nguồn mở & Hạ tầng bổ trợ** | FastAPI, SQLAlchemy, PyMuPDF (`fitz`), ChromaDB, PyJWT, bcrypt, React 19, Axios, Vite, PostgreSQL 16, Nginx 1.27, Docker | `backend/requirements.txt`, `frontend/package.json`, `docker-compose.prod.yml` | Cung cấp HTTP routing, ORM giao dịch ACID, parser PDF nhị phân cấp thấp, chỉ mục vector HNSW, mã hóa mật khẩu, giao diện SPA và reverse proxy. |
| **(3) Foundation AI API Bên ngoài** | Google Gemini API (`gemini-3.5-flash-lite`) / OpenAI API (`gpt-4o-mini`, `text-embedding-3-small`) | `backend/app/rag/generator.py` (`GeminiLLMService`, `OpenAILLMService`), `embedder.py` (`OpenAIEmbeddingService`) | Chỉ đóng vai trò bộ tổng hợp ngôn ngữ tự nhiên từ các đoạn trích đã được kiểm soát chặt và (tùy chọn) tạo dense embedding 1536 chiều khi bật `EMBEDDING_PROVIDER=openai`. |

---

## 4. Giải thích Sâu 5 Luồng Nghiệp vụ Cốt lõi (End-to-End Data Flow)

### Luồng 1: Xác thực JWT, Phân quyền 3 Vai trò (`Student`, `Lecturer`, `Admin`), Profile, Đổi mật khẩu & Ghi danh 6 Ký tự

```mermaid
sequenceDiagram
    actor U as "Người dùng (Browser)"
    participant FE as "React AuthContext / api.ts"
    participant API as "FastAPI Auth/Course Router"
    participant RBAC as "rbac.py (get_current_active_user)"
    participant DB as "PostgreSQL (users, courses)"

    U->>FE: "Nhập email + password (AuthModal)"
    FE->>API: "POST /api/v1/auth/login"
    API->>DB: "Verify bcrypt (12 rounds), check is_active"
    DB-->>API: "User + role + token_version (tv)"
    API-->>FE: "Access Token (60m) + Refresh Token (7d) chứa sub, role, tv"
    FE->>FE: "Lưu localStorage & dispatch 'auth-updated'"

    U->>FE: "Truy cập endpoint được bảo vệ"
    FE->>API: "Header Authorization: Bearer <access_token>"
    API->>RBAC: "decode_token + kiểm tra token_version == user.token_version"
    alt "Token hết hạn (401)"
        FE->>API: "POST /api/v1/auth/refresh (single-flight refreshPromise)"
        API-->>FE: "Cấp cặp token mới"
    else "Sai Role (403)"
        RBAC-->>FE: "HTTP 403 Forbidden"
    end
```

- **Xác thực & Chống bẻ khóa mật khẩu (`backend/app/core/security.py`, `auth_service.py`):**
  - Mật khẩu đầu vào bị kiểm tra độ dài byte UTF-8 tối đa **72 bytes** (`MAX_BCRYPT_PASSWORD_BYTES = 72`, tránh lỗi cắt ngầm của `bcrypt`), sau đó băm bằng `bcrypt.gensalt(rounds=12)`.
  - Access Token hết hạn sau **60 phút** (`ACCESS_TOKEN_EXPIRE_MINUTES = 60`), Refresh Token sau **7 ngày** (`REFRESH_TOKEN_EXPIRE_DAYS = 7`), ký thuật toán `HS256` với payload `{"sub", "role", "exp", "type", "tv"}`.
  - Khi đổi mật khẩu (`AuthService.change_password`, `auth_service.py:208-248`) hoặc Admin reset mật khẩu (`UserService.reset_user_password`, `user_service.py:191-209`), trường `user.token_version` tăng lên `+1`. Mọi JWT cũ có `tv` cũ lập tức mất hiệu lực ở `rbac.py:37` (`int(token_version) != int(user.token_version or 0)`).
- **Phân quyền RBAC 3 vai trò (`Student`, `Lecturer`, `Admin`):**
  - **Backend (`backend/app/core/rbac.py`):** `get_current_user` → `get_current_active_user` (chặn tài khoản bị khóa với HTTP `403`) → `require_roles([...])` đối chiếu vai trò thực từ DB (`current_user.role.name`).
  - **Chống leo thang quyền khi đăng ký (`auth_service.py:32-42`):** Endpoint công khai `POST /api/v1/auth/register` chặn cứng nếu truyền `role_name` là `ADMIN` hoặc `LECTURER` (`HTTP 403`). Sinh viên tự đăng ký qua `POST /api/v1/auth/register-student` (`auth_service.py:70-134`) phải có MSSV Đại học Duy Tân hợp lệ **10–11 chữ số** bắt đầu bằng `27`–`32` (khóa K27–K32). Chỉ `ADMIN` mới tạo được tài khoản Giảng viên qua `POST /api/v1/admin/users`.
  - **Frontend (`Sidebar.tsx`, `UnifiedRAGApp.tsx`):** `Sidebar` hiển thị 3 tab vai trò nhưng khóa cứng (`Lock` icon, `aria-disabled`) các vai trò khác vai trò trong JWT; `UnifiedRAGApp.tsx:33-74` khóa điều hướng qua `ALLOWED_MODULES_BY_ROLE` và `PATH_TO_ROUTE`.
- **Quản lý Profile (Chống Mass Assignment) & Ghi danh 6 ký tự:**
  - Cập nhật hồ sơ (`PATCH /api/v1/users/me` hoặc `/auth/me`) dùng Pydantic schema `UserProfileUpdate` (`schemas/user.py:47-101`) cấu hình `ConfigDict(extra="ignore")` và chỉ cho phép sửa whitelist 4 trường: `full_name`, `student_code`, `phone`, `department` (`user_service.py:21-47`). Email, `role_id`, `is_active` không bao giờ bị ghi đè.
  - Tạo môn học (`CourseService.create_course`, `course_service.py:30-71`) tự sinh mã ghi danh 6 ký tự in hoa (`[A-Z0-9]{6}`, ví dụ `SS450A`). Khi sinh viên ghi danh (`POST /api/v1/courses/enroll`), hàm `_resolve_course_by_enrollment_code` (`course_service.py:147-174`) kiểm tra nếu sinh viên **nhập nhầm Mã môn học** (như `CMU-SE 433` hoặc `CMUSE450`) sẽ trả thông báo HTTP 400 hướng dẫn phân biệt với Mã ghi danh 6 ký tự; đồng thời bảng `course_enrollments` có `UniqueConstraint("course_id", "user_id")` chống ghi danh trùng lặp khi race condition.

---

### Luồng 2: Upload PDF → Validate → Extract theo Trang → NFKC → Chunking → Embedding → Lưu đồng bộ & Cascading Delete

```mermaid
flowchart TD
    A["POST /courses/{course_id}/documents<br/>(Chỉ LECTURER chủ môn hoặc ADMIN)"] --> B["Validate 4 lớp:<br/>1. Đuôi .pdf & MIME ALLOWED_PDF_MIMES<br/>2. Size 1B..25MB & chữ ký nhị phân %PDF-<br/>3. Chống trùng SHA-256 trong course_id<br/>4. sanitize_filename & Path Traversal Guard"]
    B --> C["Lưu đĩa uploads/course_{id}/{uuid12}_{name}<br/>& tạo row DB status=UPLOADING"]
    C --> D["Đặt status=PROCESSING<br/>PageTrackedExtractor.extract_pages()"]
    D --> E{"Có >= 50 ký tự<br/>& >= 20 alnum?"}
    E -- "Không (PDF scan/rỗng)" --> ERR["Đặt status=FAILED + error_message<br/>Trả HTTP 400"]
    E -- "Có" --> F["clean_text(): Unicode NFKC,<br/>xóa \\x00, \\xa0, \\u200b, \\ufeff, \\xad"]
    F --> G["RecursivePageChunker.chunk_pages()<br/>(chunk_size=600, overlap=100 từ RAGConfig)<br/>Giữ nguyên ranh giới từng trang"]
    G --> H["Embedder.embed_documents()<br/>Theo batch (EMBEDDING_BATCH_SIZE=32)"]
    H --> I["ChromaVectorStore.add_chunks()<br/>Upsert batch kèm metadata course_id & page_number"]
    I --> J["DB Nested Savepoint (db.begin_nested()):<br/>Xóa chunk cũ & chèn DocumentChunk mới<br/>Đặt status=INDEXED, total_pages, total_chunks"]
```

- **Kiểm định file đầu vào (`DocumentService.upload_and_ingest_document`, `document_service.py:213-331`):**
  1. Kiểm tra quyền sở hữu môn học (`_verify_document_manage_permission`: `ADMIN` hoặc `LECTURER` tạo khóa học).
  2. Kiểm tra phần mở rộng `.pdf`, MIME trong `ALLOWED_PDF_MIMES`, dung lượng đọc từng khối 64KB tối đa `MAX_UPLOAD_SIZE_MB = 25` MB, khác 0 byte, và **chữ ký nhị phân (magic bytes)** `b"%PDF-" in content[:16]` (chặn file đổi đuôi giả `.pdf`).
  3. Tính **SHA-256** (`file_hash`), chặn upload trùng lặp trong cùng `course_id` (HTTP `409`); nếu bản ghi cũ trước đó bị `FAILED`, hệ thống tự dọn sạch bản ghi lỗi cũ rồi cho nạp lại.
  4. Làm sạch tên file (`sanitize_filename`) và xác minh `os.path.commonpath` chống **Path Traversal**.
- **Trích xuất theo trang & Làm sạch NFKC (`PageTrackedExtractor`, `extractor.py:21-85`):**
  - Mở PDF bằng `pymupdf.open()`, từ chối file mã hóa mật khẩu, duyệt từng trang `page_idx` (gán `page_number = page_idx + 1`).
  - `clean_text()` áp dụng `unicodedata.normalize("NFKC", raw_text)` để quy nhất ký tự tổ hợp/dấu tiếng Việt, thay non-breaking space `\xa0` thành dấu cách chuẩn, xóa ký tự ẩn (`\x00`, `\u200b`, `\ufeff`), chuẩn hóa soft hyphen (`\xad` → `-`) và gom khoảng trắng/dòng trống thừa.
  - Nếu tổng ký tự `< 50` hoặc ký tự chữ-số `< 20`, ném `EmptyTextLayerError` và cập nhật trạng thái DB thành `FAILED` (`_mark_document_failed`) để không bao giờ bị kẹt ở `PROCESSING`.
- **Phân mảnh theo trang (`RecursivePageChunker`, `chunker.py:34-146`):**
  - Đọc `chunk_size` (mặc định `600`) và `chunk_overlap` (mặc định `100`) từ `RAGConfigService.get_config(db)`.
  - Chia đệ quy **độc lập cho từng trang** qua danh sách phân tách `["\n\n", "\n", ". ", "? ", "! ", "; ", ", ", " "]`, giữ overlap từ phần tử cuối của đoạn trước, bảo đảm mỗi `PageAwareChunk` có chính xác `(course_id, document_id, doc_name, page_number, chunk_index)`.
- **Vector hóa & Giao dịch an toàn (`document_service.py:134-210`):**
  - Nhúng vector theo batch (`EMBEDDING_BATCH_SIZE = 32`, kẹp `[16, 64]`).
  - **Chỉ sau khi** tính xong toàn bộ embedding mới xóa vector cũ (khi re-index) và upsert lên ChromaDB; tiếp theo mở `with db.begin_nested():` chèn bảng `document_chunks` và cập nhật `status = INDEXED`. Nếu lỗi xảy ra sau khi đã upsert ChromaDB (`vectors_upserted = True`), khối `except` chủ động rollback vector trên ChromaDB và gắn `FAILED`.
- **Xóa đồng bộ 3 nơi (Cascading Delete — `document_service.py:504-529`):**
  - Thực hiện theo thứ tự chống dữ liệu mồ côi: (1) Xóa `DocumentChunk` và `Document` trong Relational DB + `db.commit()` trước → (2) Gọi `get_vector_store().delete_by_document(document_id)` trên ChromaDB → (3) Gọi `os.remove(file_path)` xóa file PDF vật lý trên ổ đĩa. (Tương tự với xóa môn học tại `CourseService.delete_course`).

---

### Luồng 3: Hỏi đáp RAG Kiểu NotebookLM, Ngưỡng Chống Ảo Giác, SSE Streaming & Xem Trọn Trang PDF Gốc

```mermaid
flowchart LR
    Q["Câu hỏi Sinh viên +<br/>selected_document_ids"] --> V["ChatService._resolve_valid_doc_ids()<br/>(Lọc thuộc course_id & status=INDEXED)"]
    V --> E["Embedder.embed_query()<br/>(Vector 384d hoặc 1536d)"]
    E --> CS["ChromaVectorStore.query()<br/>(where course_id & document_id in docs<br/>Over-fetch candidate_k = min(40, max(k*6, 24)))"]
    CS --> SIM["similarity_score = 1 - distance<br/>+ Sentence-level dot product (Local)<br/>+ compute_grounded_similarity()"]
    SIM --> TH{"Score >= cosine_threshold?<br/>(Mặc định 0.50; Scale chuẩn [0.55..0.97])"}
    TH -- "Rỗng (0 chunks đạt ngưỡng)" --> GR["Anti-Hallucination Guardrail<br/>Không gọi LLM -> Trả thông điệp từ chối<br/>has_insufficient_info=True, citations=[]"]
    TH -- "Top-K = 4 chunks" --> PB["GroundedPromptBuilder<br/>Ép ngữ cảnh [Nguồn i: file - Trang p]<br/>+ Lệnh chỉ dùng tài liệu & gắn [1], [2]"]
    PB --> SSE["SSE Streaming (db.close() trước stream)<br/>event: start -> token* -> done"]
    SSE --> CIT["Citation Mapping Engine (_finalize_answer)<br/>& CitationDrawer (PDF Range + PNG 150 DPI)"]
```

- **Bước 1 — Lọc phạm vi kiểu NotebookLM (`ChatService._resolve_valid_doc_ids`, `chat_service.py:29-59`):**
  - Nếu người dùng bỏ chọn hết nguồn (`selected_document_ids == []`), trả HTTP `400` với mã `NO_SOURCES_SELECTED` (và giao diện `ChatView.tsx` tự động khóa ô nhập liệu).
  - Truy vấn DB lấy đúng các `Document.id` vừa thuộc `course_id`, vừa nằm trong `selected_document_ids`, vừa có `status == INDEXED`.
- **Bước 2 — Truy xuất ChromaDB & Công thức Cosine (`vector_store.py:105-128`, `retriever.py:43-164`):**
  - Collection cấu hình `hnsw:space: cosine`. ChromaDB trả khoảng cách cosine `distance`, nên:
    $$\text{similarity\_score} = \max\bigl(0.0,\; \min(1.0,\; 1.0 - \text{distance})\bigr)$$
  - Hệ thống over-fetch `candidate_k = min(40, max(top_k * 6, 24))` ứng viên (mặc định `24` ứng viên cho `top_k = 4`). Với bộ nhúng cục bộ `LocalDeterministicEmbeddingService`, hệ thống còn tính thêm dot-product trên từng câu dài $> 20$ ký tự trong chunk (`raw_score = max(raw_score, max(s_scores))`) để tránh bị loãng điểm khi chunk có nhiều câu.
  - Hàm `compute_grounded_similarity(query, chunk_text, vector_score)` kiểm tra tính bám rễ từ vựng:
    - Tách token có dấu và bỏ dấu (`strip_vietnamese_accents`), loại bỏ `STOPWORDS` (`embedder.py:40-48`).
    - Kiểm tra cụm 2 từ liên tiếp không nằm trong `GENERIC_FRAMING_BIGRAMS` (như `"công thức"`, `"định nghĩa"`, `"khái niệm"`, `"vai trò"`, `"tiêu chuẩn"`... ở `retriever.py:28-40`).
    - Điều kiện `is_grounded`: (`domain_bg_matches >= 1` và `active_cov >= 0.35`, nếu câu không dấu cần thêm `vector_score >= 0.22`) **HOẶC** (`active_cov >= 0.50`).
    - Nếu **KHÔNG** `is_grounded` (câu hỏi bẫy/ngoài miền): điểm bị ép tụt xuống `vector_score * active_cov * 0.5` (thường `< 0.06`).
    - Nếu `is_grounded`: hiệu chuẩn vào thang tin cậy học thuật `[0.55, 0.97]` theo công thức:
      $$\text{cal} = \min\Bigl(0.97,\; 0.55 + \max(0, \text{vector\_score} - 0.18)\times\frac{0.38}{0.50} + \min(0.08,\; 0.04 \cdot \text{bg\_matches} + 0.04 \cdot \text{active\_cov})\Bigr)$$
  - Chỉ các chunk có `score >= rag_cfg.cosine_threshold` (mặc định `0.50`) mới được giữ lại và lấy `Top-K = 4`.
- **Bước 3 — Chốt chặn chống ảo giác & Xây dựng Prompt (`prompt_builder.py`, `generator.py:405-461`):**
  - **Tầng 1 (Code-level):** Nếu `chunks` rỗng, `GroundedAnswerGenerator` **không gọi LLM**, trả ngay `INSUFFICIENT_INFO_MESSAGE` (*"Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này."*) kèm `citations = []`, `has_insufficient_info = True`.
  - **Tầng 2 (Prompt-level):** `GroundedPromptBuilder.SYSTEM_INSTRUCTION` đặt `temperature = 0.1`, ép LLM chỉ sử dụng nội dung các khối `--- [Nguồn i: doc_name - Trang page_number] ---` và phải trả về đúng `INSUFFICIENT_INFO_MESSAGE` nếu thiếu dữ kiện.
- **Bước 4 — SSE Streaming & Giải phóng Connection Pool (`chat_service.py:240-359`, `ChatView.tsx:277-477`):**
  - Trước khi sinh luồng SSE, nếu không chạy trong `Connection` test fixture, backend gọi `db.close()` để trả connection về pool, rồi mới tạo generator phát lần lượt `event: start`, các `event: token`, cuối cùng mở một `Session` ngắn để lưu atomically cặp `ChatMessage` (`user` + `assistant`) vào DB và phát `event: done` chứa `citations`.
  - Frontend `ChatView.tsx` dùng `fetch()` + `ReadableStream` (`getReader()` + `TextDecoder`), chia frame theo `\r?\n\r?\n` để ghép `event:` và `data:` ngay cả khi gói TCP bị cắt đôi. Nếu gặp `401`, tự động gọi `/auth/refresh` và retry stream.
- **Bước 5 — Citation Mapping & Mở xem trọn trang PDF gốc (`generator.py:364-403`, `CitationDrawer.tsx`):**
  - `_finalize_answer` chuẩn hóa regex `[Nguồn 1]` → `[1]`, `[1][1]` → `[1]` và tạo mảng `CitationItem` 1-indexed lấy trực tiếp `document_id`, `document_name`, `page_number`, `snippet`, `similarity_score` từ `chunks` thực (không cho LLM tự bịa số trang).
  - Khi bấm `[1]` trên câu trả lời: mở `ContextualInspector` → gọi `GET /api/v1/documents/{id}/pages/{page}` lấy toàn văn trang không cắt xén và highlight `<mark>` bằng `renderHighlightedPageText()`. Bấm **"Xem trình xem trang PDF gốc"** mở `CitationDrawer` tải file gốc qua `GET /api/v1/documents/{id}/download?inline=true` (hoặc `/file` hỗ trợ HTTP Range `206`), có nút chuyển sang chế độ **Ảnh trang (PyMuPDF)** gọi `GET /api/v1/documents/{id}/pages/{page}/render?dpi=150` kèm zoom 75%–200% và nút chuyển trang trước/sau.

---

### Luồng 4: Sinh Đề Trắc Nghiệm Practice Quiz 20–30 Câu → Chấm Điểm Backend → Study Advisor Gắn Số Trang

1. **Khởi tạo & Lấy mẫu phân tầng (`QuizService.generate_practice_quiz_strict`, `quiz_service.py:164-220` + `QuizGenerator`, `quiz_generator.py:14-640`):**
   - Schema `PracticeQuizGenerateRequest` (`schemas/quiz.py:10-20`) khóa chặt `20 <= num_questions <= 30`, `selected_document_ids` tối thiểu 1 tài liệu `INDEXED`, `difficulty` thuộc `["easy", "medium", "hard", "mixed"]`.
   - `QuizGenerator.stratified_sample_chunks()` gom chunk theo `(document_id, page_number)` rồi lấy mẫu xoay vòng (round-robin) giữa các tài liệu và các trang để câu hỏi phủ đều giáo trình.
2. **Sinh theo lô 10 câu chống vỡ JSON (`QuizGenerator.generate_questions_from_chunks`, `quiz_generator.py:504-640`):**
   - Chia `num_questions` thành các đợt `BATCH_SIZE = 10` (20 câu → 2 đợt; 25 hoặc 30 câu → 3 đợt).
   - `build_quiz_prompt()` áp dụng hướng dẫn theo thang Bloom (`easy`: Nhận biết; `medium`: Thông hiểu; `hard`: Vận dụng/Phân tích kể cả câu phủ định; `mixed`: 30% Dễ – 40% Trung bình – 30% Khó), truyền `previous_questions[-20:]` để LLM không sinh trùng ý, gọi `call_configured_llm(max_tokens=4096, timeout=60.0)`.
   - `parse_llm_quiz_response()` bóc khung ```` ```json ````, sửa dấu phẩy thừa cuối mảng JSON, loại bỏ tiền tố `"A. "` bị lẫn trong đáp án, kiểm định qua Pydantic `GeneratedQuestionSchema` (bắt buộc đúng 4 phương án khác nhau, không rỗng) và đối chiếu lại chunk thật trong batch để gán đúng `source_document_id`, `source_doc_name`, `source_page_number`. Nếu LLM trả thiếu hoặc đang chạy offline (`mock`/`TESTING=1`), vòng lặp `_synthesize_grounded_question()` tự động bù đủ số lượng câu hỏi trích xuất từ `_extract_knowledge_facts()` không lặp lại.
3. **Bảo mật đề thi & Chấm điểm Backend (`QuizService.get_quiz_by_id` & `submit_attempt`, `quiz_service.py:346-515`):**
   - Khi sinh viên tải đề làm bài (`GET /api/v1/quizzes/{id}`), schema `QuizQuestionResponse` **ẩn hoàn toàn** `correct_option`, `correct_option_index` và `explanation` để chống soi Network/F12.
   - Khi nộp bài (`POST /api/v1/quizzes/{id}/submit`), Backend chấm điểm hoàn toàn phía server, quy đổi thang 10 (`score_scale_10 = round((score / total_q) * 10, 2)`), xếp loại 4 mức (`StudyAdvisorService.compute_grade_label`: `Xuất sắc` ≥ 8.5, `Khá` ≥ 7.0, `Trung bình` ≥ 5.0, `Cần ôn tập kỹ` < 5.0), và lưu vào 2 bảng `quiz_attempts` + `quiz_attempt_answers`.
4. **Cố vấn Học tập Cá nhân hóa (`StudyAdvisorService.generate_study_advice`, `study_advisor_service.py:74-266`):**
   - Phân tách `mastered_topics` (tất cả câu thuộc topic đều đúng) và `topic_missed` (có câu sai/bỏ trống).
   - Xếp hạng chủ đề yếu theo `(số câu sai, tỷ lệ sai)`, gán nhãn ưu tiên `"Cao"` nếu `wrong_cnt >= 2` hoặc `err_rate >= 0.6`, ngược lại `"Trung bình"`.
   - Gom chính xác từng tài liệu và danh sách số trang (`documents_and_pages` dạng `"Ten_file.pdf — Trang 1, Trang 4"` và `pages_detail` chứa `document_id`, `pages`), tạo `action_tip` (có làm giàu bằng LLM nếu bật provider thật, fallback deterministic nếu offline) và `suggested_prompt` để sinh viên bấm nút **"Hỏi trợ lý AI về phần này"** nhảy thẳng sang `ChatView` hỏi đúng trang bị hổng.

---

### Luồng 5: Đánh giá Định lượng RAG Benchmark (`evaluator.py` & `evaluation.py`)

Endpoint `POST /api/v1/evaluation/run` (chỉ `ADMIN`, `evaluation.py:63-245`) nạp bộ dữ liệu Ground-Truth trong `backend/data/ground_truth_eval*.json` (tự nhận diện theo `course_code`: `CMU-SE 403` → `ground_truth_eval_se403.json`, `CMU-SE 433` → `ground_truth_eval_se433.json`, mặc định `ground_truth_eval.json` cho `CMU-SE 450`), tự động đối chiếu SHA-256 nếu file PDF trong khóa học bị đổi tên, sau đó chạy `BenchmarkEvaluator.run_benchmark()` (`evaluator.py:121-379`):

#### Các công thức định lượng chính xác trong `backend/app/rag/evaluator.py`
Đặt $N$ là tổng số câu hỏi (`total_questions`), $N_{\text{ans}}$ là số câu kiến thức (`answerable_questions`), $N_{\text{trap}}$ là số câu bẫy không thể trả lời (`unanswerable_questions`, gồm `out_of_domain` và `near_domain`):

1. **Độ bao phủ truy xuất (`Recall@K`, mặc định $K = 4$ — `evaluator.py:213-229, 319`):**
   $$\text{Recall@K} = \frac{\text{số câu } \in N_{\text{ans}} \text{ có ít nhất 1 chunk trong Top-K khớp đúng } (\text{tên file}, \text{số trang kỳ vọng})}{N_{\text{ans}}} \times 100\%$$
2. **Độ chính xác trích dẫn tách lớp (`Citation Accuracy` — `evaluator.py:231-281, 320`):**
   - Parse toàn bộ thẻ inline `[1]`, `[2]` (hoặc `[Doc - Trang X]`) xuất hiện trong văn bản trả lời `answer_dict["text"]`.
   - Kiểm tra **mọi chỉ số inline đều hợp lệ** (không bịa chỉ số ngoài phạm vi Top-K) **VÀ** tập thẻ inline đó phải chứa đúng `(expected_doc, expected_page_number)` (khi không kích hoạt guardrail).
   $$\text{Citation Accuracy} = \frac{\text{số câu } \in N_{\text{ans}} \text{ có inline citation hợp lệ khớp đúng trang nguồn}}{N_{\text{ans}}} \times 100\%$$
   *(Điểm kỹ thuật quan trọng: `Recall@4` và `Citation Accuracy` đã được **tách độc lập** từ commit `3fcdd18`! Ví dụ thực nghiệm trên `CMU-SE 450`: `Recall@4 = 100.0%` nhưng `Citation Accuracy = 93.02%` vì 3 câu `Q04`, `Q14`, `Q15` lấy đúng tài liệu kỳ vọng ở vị trí #2/#3 nhưng generator trích dẫn `[1]` trỏ sang tài liệu bổ trợ cùng môn học có nội dung tương tự ở vị trí #1).*
3. **Tỷ lệ Ảo giác (`Hallucination Rate` — `evaluator.py:207-209, 321`):**
   $$\text{Hallucination Rate} = \frac{\text{số câu bẫy } \in N_{\text{trap}} \text{ bị lọt Guardrail (không trả thông điệp từ chối)}}{N} \times 100\%$$
4. **Tỷ lệ Chặn câu bẫy & Độ chính xác Guardrail (`Unanswerable Detection`, `False Refusal`, `Precision`, `F1` — `evaluator.py:322-337`):**
   - $\text{Unanswerable Detection Rate (Guardrail Recall)} = \frac{TP}{N_{\text{trap}}} \times 100\%$ (với $TP = \text{guardrail\_true\_rejects}$, tách chi tiết `out_of_domain` và `near_domain`).
   - $\text{False Refusal Rate} = \frac{FP}{N_{\text{ans}}} \times 100\%$ (với $FP = \text{guardrail\_false\_refusals}$, số câu hợp lệ bị từ chối oan).
   - $\text{Guardrail Precision} = \frac{TP}{TP + FP} \times 100\%$, $\quad \text{Guardrail F1} = \frac{2 \cdot P \cdot R}{P + R}$.
5. **Biên an toàn Cosine (`Cosine Safety Margin` — `evaluator.py:169-175, 339-344`):**
   Đo trực tiếp trên `raw_top_similarity_score` **trước** khi qua ngưỡng cắt `threshold`:
   $$\text{Cosine Safety Margin} = \min_{q \in N_{\text{ans}}} (\text{raw\_top\_sim}(q)) - \max_{t \in N_{\text{trap}}} (\text{raw\_top\_sim}(t))$$
   Trên `CMU-SE 450`: $\min(\text{in-scope}) = 0.7040$, $\max(\text{trap}) = 0.0570 \Rightarrow \text{Margin} = +0.6470$.
6. **Phân biệt Độ trễ (`Latency` — `evaluator.py:168-178, 346-348`):**
   Đo bằng `time.perf_counter()` tính bằng `ms` (`mean`, `median`, `p95`). Khi chạy Benchmark với `LLM_PROVIDER=mock` (`LocalDeterministicEmbeddingService` + `GroundedMockLLMService`), độ trễ đo được (**~20–59 ms**) phản ánh **năng lực xử lý cục bộ của tầng Embedding + ChromaDB Retrieval + Reranking + Extractive Synthesis**. Khi bật `LLM_PROVIDER=gemini` hoặc `openai`, End-to-End Latency bao gồm thêm thời gian gọi mạng tới API ngoài (**~0.8–3.5 giây**, vẫn nằm dưới ngưỡng mục tiêu `<= 4000 ms` — và ở giao diện Chat thật người dùng nhận token đầu tiên nhanh hơn nhờ **SSE Streaming**).

---

### Bảng Tổng hợp Số liệu Thực nghiệm Verified (Chạy trực tiếp trên Repo hiện tại)

| Bộ dữ liệu / Kiểm thử | Quy mô | Kết quả đo thực tế | Ngưỡng mục tiêu |
| :--- | :--- | :--- | :--- |
| **Backend Pytest Suite** (`backend/tests/`, 17 files) | 81 test cases | **81/81 PASSED (100%)** (`LLM_PROVIDER=mock`, SQLite in-memory cô lập) | 100% Pass |
| **Frontend Vitest Suite** (`frontend/src/`, 13 files) | 77 test cases | **77/77 PASSED (100%)** (`vitest run`) | 100% Pass |
| **3-Layer Data Consistency** (`check_data_consistency.py`) | 3 môn, 8 PDF, 247 chunks | **CONSISTENT (0 issues)** (`247 DB Chunks == 247 ChromaDB Vectors`) | 0 lỗi đồng bộ |
| **RAG Benchmark — `CMU-SE 450`** (`ground_truth_eval.json`) | 58 câu (43 KT + 12 OOD + 3 Near) | `Recall@4=100.0%`, `Citation=93.02%`, `Hallucination=0.0%`, `TrapDet=100.0%`, `Margin=+0.6470`, `MeanLat=29.8–58.9 ms` | Recall ≥ 85%, Cit ≥ 90%, Halluc ≤ 5%, Lat ≤ 4000 ms |
| **RAG Benchmark — `CMU-SE 403`** (`ground_truth_eval_se403.json`) | 18 câu (12 KT + 3 OOD + 3 Near) | `Recall@4=100.0%`, `Citation=100.0%`, `Hallucination=0.0%`, `TrapDet=100.0%`, `Margin=+0.8233`, `MeanLat=21.30 ms` | Nt |
| **RAG Benchmark — `CMU-SE 433`** (`ground_truth_eval_se433.json`) | 18 câu (12 KT + 3 OOD + 3 Near) | `Recall@4=100.0%`, `Citation=100.0%`, `Hallucination=0.0%`, `TrapDet=100.0%`, `Margin=+0.8381`, `MeanLat=20.21 ms` | Nt |
