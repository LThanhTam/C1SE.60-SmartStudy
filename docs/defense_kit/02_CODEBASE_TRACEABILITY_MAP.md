# TÀI LIỆU 2: BẢN ĐỒ MÃ NGUỒN CHI TIẾT TỪNG CHỨC NĂNG (CODEBASE TRACEABILITY MAP)

> **Mục đích tài liệu:** Cẩm nang tra cứu tốc độ cao (5 giây tìm ra file, class, hàm, số dòng) phục vụ **Live Code Explanation** khi Hội đồng Thạc sĩ/Tiến sĩ yêu cầu: *"Em mở mã nguồn phần X lên giải thích trực tiếp cho hội đồng"*.  
> **Quy ước đường dẫn gốc:** Mọi đường dẫn tính từ thư mục `SmartStudy/` (ví dụ: `backend/app/...`, `frontend/src/...`, `deploy/...`, `scripts/...`).

---

## 1. Bảng Tra Cứu Nhanh 5 Giây (Quick Code Lookup Table)

| STT | Chức năng / Câu hỏi của Hội đồng | File Backend (đường dẫn + hàm + dòng) | File Frontend (đường dẫn + component + dòng) | Điểm kỹ thuật cần nhấn mạnh |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **Đăng nhập & Sinh cặp JWT Access/Refresh** | `backend/app/api/v1/endpoints/auth.py` (`login`, L31-36) → `backend/app/services/auth_service.py` (`authenticate_user`, L137-163) → `backend/app/core/security.py` (`create_access_token`, L33-52) | `frontend/src/components/AuthModal.tsx` (`handleSubmit`, L42-77) → `frontend/src/context/AuthContext.tsx` (`login`, L97-109) | Password verify bằng `bcrypt` 12 salt rounds; JWT ký `HS256` kèm `sub`, `role`, `tv` (`token_version`). |
| 2 | **Tự động Refresh Token khi gặp 401** | `backend/app/api/v1/endpoints/auth.py` (`refresh_token`, L39-44) → `backend/app/services/auth_service.py` (`refresh_access_token`, L166-205) | `frontend/src/services/api.ts` (Axios interceptor `refreshPromise`, L32-74) & `frontend/src/components/ChatView.tsx` (SSE fetch 401 retry, L294-328) | Cơ chế single-flight `refreshPromise` tránh gọi nhiều `/refresh` song song; hỗ trợ riêng cho `fetch` SSE streaming. |
| 3 | **Kiểm soát Role RBAC & Chặn leo thang quyền** | `backend/app/core/rbac.py` (`get_current_user` L17-39, `require_roles` L53-65); `auth_service.py` (`register_user`, L32-42) | `frontend/src/components/Sidebar.tsx` (`roleGroups`, L126-255); `frontend/src/components/UnifiedRAGApp.tsx` (`ALLOWED_MODULES_BY_ROLE`, `PATH_TO_ROUTE`, L33-74, L200-234) | Vai trò lấy từ DB qua JWT; endpoint đăng ký công khai chặn cứng `ADMIN`/`LECTURER` (`403`); Sidebar khóa tab bằng `Lock` icon. |
| 4 | **Đăng ký Sinh viên xác thực MSSV ĐH Duy Tân** | `backend/app/api/v1/endpoints/auth.py` (`register_student`, L23-28) → `auth_service.py` (`register_student`, L70-134) | `frontend/src/components/RegisterModal.tsx` (`checkMssvValidity`, L40-55; `handleSubmit`, L69-126) | Kiểm tra MSSV 10–11 chữ số đầu `27`–`32` (K27–K32) ở cả Client & Server; tự động ghi danh nếu có `enrollment_code`. |
| 5 | **Xem & Cập nhật Profile (Chống Mass Assignment)** | `backend/app/api/v1/endpoints/users.py` (`update_current_user_profile`, L21-35) → `user_service.py` (L21-47) → `schemas/user.py` (`UserProfileUpdate`, L47-101) | `frontend/src/components/ProfileModal.tsx` (`handleSaveProfile`, L120-160) | `ConfigDict(extra="ignore")` + whitelist 4 field (`full_name`, `student_code`, `phone`, `department`), bỏ qua `role`/`is_active`/`email`. |
| 6 | **Đổi mật khẩu & Thu hồi toàn bộ JWT cũ** | `backend/app/services/auth_service.py` (`change_password`, L208-248); `core/security.py` (`validate_password_byte_length`, L10-15) | `frontend/src/components/ProfileModal.tsx` (`handleSavePassword`, L162-208) | Kiểm tra giới hạn `bcrypt` 72 UTF-8 bytes; tăng `token_version += 1` vô hiệu hóa tức thì mọi token cũ và cấp token mới. |
| 7 | **Admin tạo tài khoản Giảng viên & Quản lý User** | `backend/app/api/v1/endpoints/admin.py` (L23-120) → `user_service.py` (`create_user` L66-108, `update_user_role` L139-163, `update_user_status` L166-188) | `frontend/src/components/AdminUsersView.tsx` (`handleCreateSubmit` L127-171, debounce search L61-91) | Tự sinh mật khẩu mạnh `Ss@{token_urlsafe}` nếu bỏ trống; chặn Admin tự hạ quyền hoặc tự khóa chính mình. |
| 8 | **Tạo Môn học & Sinh mã ghi danh 6 ký tự** | `backend/app/api/v1/endpoints/courses.py` (`create_course`, L15-25) → `course_service.py` (`generate_enrollment_code` L23-25, `create_course` L30-71) | `frontend/src/components/CreateCourseModal.tsx` (`handleSubmit`, L42-81) | Sinh mã `[A-Z0-9]{6}` duy nhất với retry khi `IntegrityError`; chọn học kỳ chuẩn `Năm + 3 kỳ`. |
| 9 | **Lọc danh sách Môn học theo vai trò** | `backend/app/api/v1/endpoints/courses.py` (`get_courses`, L28-37) → `course_service.py` (`get_user_courses`, L74-121) | `frontend/src/components/UnifiedRAGApp.tsx` (`refreshCourses`, L147-176) | `ADMIN` thấy tất cả; `LECTURER` chỉ thấy môn mình tạo; `STUDENT` join `CourseEnrollment` chỉ thấy môn đã ghi danh. |
| 10 | **Ghi danh bằng Mã 6 ký tự & Phân biệt Mã môn** | `backend/app/api/v1/endpoints/courses.py` (`verify_enrollment_code` L40-48, `enroll_course` L64-73) → `course_service.py` (`_resolve_course_by_enrollment_code`, L147-174) | `frontend/src/components/EnrollModal.tsx` (`handleSubmit`, L37-79) | Phát hiện nếu SV nhập nhầm `course_code` (VD: `CMU-SE 433`) để báo lỗi phân biệt; `UniqueConstraint` chống ghi danh trùng. |
| 11 | **Upload PDF, Kiểm định Magic Bytes & Chống trùng SHA-256** | `backend/app/api/v1/endpoints/documents.py` (`upload_pdf_document`, L16-35) → `document_service.py` (`upload_and_ingest_document`, L213-331) | `frontend/src/components/DocumentsView.tsx` (L129-224) & `frontend/src/components/SourcesPanel.tsx` (L81-94, L287-310) | Kiểm tra đuôi `.pdf`, MIME, size ≤ 25MB, magic bytes `%PDF-`, trùng SHA-256 trong `course_id` và `os.path.commonpath` chống Path Traversal. |
| 12 | **Trích xuất Trang, NFKC Tiếng Việt & Chặn PDF Scan** | `backend/app/rag/extractor.py` (`PageTrackedExtractor.clean_text` L25-44, `extract_pages` L47-85) | `frontend/src/components/DocumentsView.tsx` (hiển thị trạng thái `failed` + nút Re-index, L611-646) | Chuẩn hóa `NFKC`, xóa `\xa0`/`\u200b`/`\xad`; nếu `< 50` ký tự hoặc `< 20` alnum → ném `EmptyTextLayerError` & gắn `FAILED`. |
| 13 | **Chia đoạn Đệ quy Giữ số Trang (`RecursivePageChunker`)** | `backend/app/rag/chunker.py` (`RecursivePageChunker` L34-146, `_split_recursive` L53-112, `chunk_pages` L114-146) | `frontend/src/components/SourcesPanel.tsx` (hiển thị `{doc.pages} trang • {doc.chunks} chunks`, L441-445) | Đọc `chunk_size=600`, `chunk_overlap=100` từ `RAGConfig`; chia độc lập từng trang để không lẫn metadata trang. |
| 14 | **Embedding Song ngữ Tiếng Việt & Lưu ChromaDB** | `backend/app/rag/embedder.py` (`strip_vietnamese_accents` L12-22, `LocalDeterministicEmbeddingService` L51-102) & `vector_store.py` (`add_chunks`, L32-67) | `frontend/src/components/NotebookWorkspace.tsx` (`handleUploadPdfs`, L159-227) | Local 384d (unigram + 3-gram + `vi:` NFKD folded) hoặc OpenAI 1536d; upsert batch vào collection `smartstudy_course_chunks` (`hnsw:space=cosine`). |
| 15 | **Xóa Tài liệu / Môn học Đồng bộ 3 Nơi** | `backend/app/services/document_service.py` (`delete_document`, L504-529); `course_service.py` (`delete_course`, L215-241) | `frontend/src/components/DocumentsView.tsx` (`handleDelete`, L279-294); `StudentsView.tsx` (`onDeleteCourse`, L247-261) | Xóa theo thứ tự an toàn: Commit Relational DB trước → Xóa vector ChromaDB (`delete_by_document`/`delete_by_course`) → Xóa file đĩa. |
| 16 | **Lọc Nguồn Kiểu NotebookLM & Cô lập `course_id`** | `backend/app/services/chat_service.py` (`_resolve_valid_doc_ids`, L29-59); `vector_store.py` (`query`, L69-129) | `frontend/src/components/SourcesPanel.tsx` (`selectedDocIds`, L240-284) & `ChatView.tsx` (`isZeroSources`, L131-132, L676-709) | Khóa chat ở UI khi chọn 0 nguồn; Backend lọc kép `Document.course_id` + `INDEXED` + Chroma `where={"$and": [...]}`. |
| 17 | **Hybrid Cosine Reranker & Chống Ảo Giác Guardrail** | `backend/app/rag/retriever.py` (`compute_grounded_similarity` L43-91, `CourseScopedRetriever` L94-181); `prompt_builder.py` (L4-45) | `frontend/src/components/ChatView.tsx` (Banner vàng Guardrail khi `msg.isOutOfScope`, L901-911) | `sim = 1 - distance` + sentence dot-product + lọc `GENERIC_FRAMING_BIGRAMS`; chuẩn `[0.55, 0.97]` vs ngưỡng `0.50`; dừng trước LLM nếu rỗng. |
| 18 | **SSE Streaming & Giải phóng DB Connection Pool** | `backend/app/api/v1/endpoints/rag_chat.py` (`ask_question_rag_stream`, L117-142) → `chat_service.py` (`stream_query_rag`, L240-359) → `generator.py` (`stream_generate`, L430-461) | `frontend/src/components/ChatView.tsx` (`handleSendMessage`, `processSseFrame`, L226-503) | `db.close()` trước stream để không giữ connection pool; `X-Accel-Buffering: no`; React tách frame `\r?\n\r?\n` an toàn TCP split. |
| 19 | **Ánh xạ Trích dẫn `[1]` & Highlight Trang Gốc** | `backend/app/rag/generator.py` (`_finalize_answer`, L364-403); `documents.py` (`get_document_page_content`, L108-123) | `frontend/src/components/ChatView.tsx` (`renderGroundedContent`, L519-616); `ContextualInspector.tsx` (L29-334); `highlightText.tsx` (L3-64) | Chuẩn hóa `[Nguồn 1]` → `[1]`, map 1-indexed từ chunk thật; highlight `<mark>` trên toàn văn trang lấy từ `extract_single_page`. |
| 20 | **Trình xem Trọn trang PDF Gốc (Range + PNG Fallback)** | `backend/app/api/v1/endpoints/documents.py` (`download_document` L126-151, `view_document_file_inline` L154-177, `render_document_page_image` L180-207) | `frontend/src/components/CitationDrawer.tsx` (`CitationDrawerInner`, L42-720) | Hỗ trợ 2 chế độ trong Drawer: `iframe` PDF (`Accept-Ranges: bytes`, `#page=N`) và `Ảnh trang (PyMuPDF)` 150 DPI + zoom 75–200%. |
| 21 | **Sinh Đề Trắc nghiệm 20–30 Câu theo Batch & Bloom** | `backend/app/api/v1/endpoints/quizzes.py` (`generate_practice_quiz_20_to_30`, L22-36) → `quiz_service.py` (L164-220) → `quiz_generator.py` (`stratified_sample_chunks` L64-113, `generate_questions_from_chunks` L504-640) | `frontend/src/components/QuizView.tsx` (`handleGeneratePracticeQuiz`, L183-237) & `quiz/QuizSetupView.tsx` (L245-426) | Lấy mẫu phân tầng theo `(doc_id, page)`, chia lô `BATCH_SIZE = 10`, validate `GeneratedQuestionSchema` (4 đáp án khác nhau) + fallback. |
| 22 | **Chấm điểm Backend, Bảo mật Đáp án & Study Advisor** | `backend/app/services/quiz_service.py` (`get_quiz_by_id` L346-363, `submit_attempt` L366-514) → `study_advisor_service.py` (`generate_study_advice`, L74-266) | `frontend/src/components/quiz/QuizTakingView.tsx` (L39-467) & `quiz/QuizResultView.tsx` (L40-446) | `QuizQuestionResponse` ẩn đáp án đúng khi thi; Server chấm thang 10 + 4 mức xếp loại + gom lỗi sai theo Topic, File, Trang + nút hỏi Chat AI. |
| 23 | **Thống kê Tiến độ & Lỗ hổng Lớp học (Analytics)** | `backend/app/api/v1/endpoints/courses.py` (`get_course_analytics`, L131-140) → `analytics_service.py` (`get_course_analytics`, L17-208) | `frontend/src/components/AnalyticsView.tsx` (`AnalyticsView`, L80-492) | Tự tách `scope: "class"` (Lecturer/Admin, chỉ tính đề do GV/Admin giao) và `scope: "personal"` (Student). |
| 24 | **Cấu hình Siêu tham số RAG (`rag_configs` Singleton)** | `backend/app/api/v1/endpoints/admin.py` (L123-143) → `rag_config_service.py` (L8-50) → `models/rag_config.py` (L10-18) | `frontend/src/components/BenchmarkView.tsx` (`handleSaveTuning`, L177-199; `configCard`, L242-327) | Single Source of Truth lưu DB (`id=1`) + đồng bộ nóng `settings` cho Chat, Ingestion và Benchmark. |
| 25 | **Đánh giá Định lượng RAG Benchmark & Tách lớp Metrics** | `backend/app/api/v1/endpoints/evaluation.py` (`run_benchmark_evaluation`, L63-245) → `rag/evaluator.py` (`BenchmarkEvaluator.run_benchmark`, L121-379) | `frontend/src/components/BenchmarkView.tsx` (`handleRunEvaluation` L156-175, Guardrail Scale Bar L697-783, Log Table L816-965) | Tách độc lập `Recall@K` với inline `Citation Accuracy`; đo OOD vs `near_domain`, `False Refusal`, `Guardrail F1`, `Cosine Safety Margin`. |
| 26 | **Healthcheck 4 Thành phần & Kiểm định Nhất quán 3 Lớp** | `backend/app/main.py` (`detailed_health_check`, L94-153); `backend/scripts/check_data_consistency.py` (`audit_and_repair`, L50-234) | Không có UI riêng (Docker `HEALTHCHECK` & pre-flight CLI gọi trực tiếp `/api/v1/health`) | Kiểm tra sống `SELECT 1`, ChromaDB vector count, quyền ghi `uploads/` và `RAGConfig`; tool audit sửa mồ côi `--fix --strict`. |
| 27 | **Hạ tầng Docker Production & Nginx SSE/Upload Proxy** | `docker-compose.prod.yml` (L1-131); `backend/Dockerfile` (L1-38); `backend/docker-entrypoint.sh` (L1-33) | `frontend/Dockerfile` (L1-27); `deploy/nginx/default.conf` (L1-66); `deploy/nginx/https.conf` (L1-84) | 4 container tách biệt; `client_max_body_size 30M`; `proxy_buffering off` + `proxy_read_timeout 300s` cho SSE & Quiz 30 câu. |

---

## 2. Bản đồ Truy vết Chi tiết theo Từng Module (Frontend → API → Backend → Database/VectorDB)

### Module 1 — Auth, JWT, RBAC & Profile

#### 1.1. Sơ đồ truy vết chi tiết
- **Frontend UI & State:**
  - `frontend/src/context/AuthContext.tsx`: Quản lý `user`, `token`, `isLoading`, tự kiểm chứng phiên qua `authApi.getMe()` khi mount (L56-73), lắng nghe sự kiện `auth-logout` và `auth-updated` (L75-95), cung cấp `login()` (L97-109), `logout()` (L34-40), `updateUser()` (L122-126).
  - `frontend/src/services/api.ts`: Khởi tạo `apiClient` (L13-18), gắn `Bearer` token trong request interceptor (L21-30), xử lý `401` bằng biến đơn luồng `refreshPromise` gọi `POST /auth/refresh` (L32-74); định nghĩa `authApi` (L76-101), `userApi` (L103-112), `adminApi` (L126-166).
  - `frontend/src/components/AuthModal.tsx`: Form email/password thuần (không có widget chọn role tự do), tự động enroll nếu có `enrollCode` và role là `STUDENT` (L42-66).
  - `frontend/src/components/RegisterModal.tsx`: Regex MSSV ĐH Duy Tân 10–11 số đầu `27`–`32` (`checkMssvValidity`, L40-55), tự động điền email `@duytan.edu.vn` (`handleMssvChange`, L59-67), gọi `authApi.registerStudent` rồi tự động `authApi.login` (L89-103).
  - `frontend/src/components/ProfileModal.tsx`: 2 tab (`Thông tin cá nhân` L290-468, `Đổi mật khẩu` L470-558), email ở trạng thái `readOnly disabled` (L403-410), đổi mật khẩu xong cập nhật ngay token mới trả về từ Backend (L187-191).
  - `frontend/src/components/AdminUsersView.tsx`: Bảng quản trị user toàn hệ thống, lọc server-side debounce 250ms (L61-91), modal `+ Tạo tài khoản Giảng viên` (`handleCreateSubmit`, L127-171), modal `Đặt lại MK` (`handleResetSubmit`, L173-194), tự khóa nút sửa role/status đối với chính `currentUserEmail` (`isSelf`, L380-466).
  - `frontend/src/components/Sidebar.tsx` & `frontend/src/components/UnifiedRAGApp.tsx`: `Sidebar` (L126-268) khóa 2 tab vai trò còn lại bằng thuộc tính `data-locked="true"` + icon `Lock`; `UnifiedRAGApp` chặn URL trực tiếp bằng `PATH_TO_ROUTE` và `ALLOWED_MODULES_BY_ROLE` (L33-74, L200-234).
- **API Endpoints (`backend/app/api/v1/endpoints/`):**
  - `auth.py`: `POST /api/v1/auth/register` (L15), `POST /api/v1/auth/register-student` (L23), `POST /api/v1/auth/login` (L31), `POST /api/v1/auth/refresh` (L39), `GET /api/v1/auth/me` (L47), `PATCH /api/v1/auth/me` (L55), `POST /api/v1/auth/change-password` (L71).
  - `users.py`: `GET /api/v1/users/me` (L13), `PATCH /api/v1/users/me` (L21).
  - `admin.py`: `POST /api/v1/admin/users` (L23), `GET /api/v1/admin/users` (L35), `GET /api/v1/admin/users/{user_id}` (L50), `PUT /api/v1/admin/users/{user_id}/role` (L62), `PUT /api/v1/admin/users/{user_id}/status` (L80), `PUT /api/v1/admin/users/{user_id}/reset-password` (L98), `DELETE /api/v1/admin/users/{user_id}` (L111) — tất cả đều gắn `Depends(require_role("admin"))`.
- **Backend Core, Schemas & Services:**
  - `core/security.py`: `MAX_BCRYPT_PASSWORD_BYTES = 72`, `validate_password_byte_length()`, `get_password_hash()` (rounds=12), `create_access_token()`, `create_refresh_token()`, `decode_token()`.
  - `core/rbac.py`: `get_current_user()` kiểm tra `token_type == "access"` và `int(token_version) == int(user.token_version or 0)`; `get_current_active_user()` chặn `not current_user.is_active`; `require_roles()` so sánh vai trò viết hoa từ DB.
  - `schemas/user.py`: `UserProfileUpdate` dùng `model_config = ConfigDict(extra="ignore")` và chỉ khai báo 4 field whitelist (L47-101) chống Mass Assignment.
  - `services/auth_service.py`: `register_user()` chặn role `ADMIN`/`LECTURER` (`HTTP 403`), `register_student()` kiểm tra MSSV K27–K32 và tự tạo `CourseEnrollment`, `change_password()` kiểm tra mật khẩu cũ + tăng `token_version += 1`.
  - `services/user_service.py`: `update_current_user_profile()` chỉ gán theo `profile_in.model_fields_set`; `create_user()` sinh `Ss@{secrets.token_urlsafe(7)}` nếu Admin không nhập password; `update_user_role()` / `update_user_status()` / `delete_user()` chặn Admin tự hạ quyền/tự khóa/tự xóa chính mình và chặn xóa user đang sở hữu Course/Document/Quiz (`HTTP 409`).
- **Database Tables (`backend/app/models/`):**
  - `roles` (`role.py:13-20`), `users` (`user.py:12-30` gồm `hashed_password`, `student_code`, `phone`, `department`, `role_id`, `is_active`, `token_version`).

> **Cách trình bày nhanh trong 2–3 câu (Module 1):**  
> *"Em phân quyền RBAC trên cả 2 tầng: ở Backend (`rbac.py`), `get_current_user` giải mã JWT `HS256` và đối chiếu `token_version` với cột `users.token_version` trong PostgreSQL để thu hồi ngay mọi token cũ khi đổi mật khẩu, rồi `require_roles` kiểm tra vai trò thực tế từ DB. Ở API Profile (`UserProfileUpdate`), tụi em cấu hình `ConfigDict(extra='ignore')` và chỉ cập nhật 4 trường whitelist nên dù client gửi kèm `role_id` hay `is_active` cũng bị loại bỏ hoàn toàn, không thể leo thang quyền hay Mass Assignment."*

---

### Module 2 — Môn học & Ghi danh

#### 2.1. Sơ đồ truy vết chi tiết
- **Frontend UI & API Client:**
  - `frontend/src/services/api.ts`: `courseApi` (L168-213) gồm `getCourses`, `createCourse`, `updateCourse`, `regenerateCode`, `enroll`, `verifyEnrollCode`, `getStudents`, `removeStudent`, `getAnalytics`, `deleteCourse`.
  - `frontend/src/components/CreateCourseModal.tsx`: Nhập `course_code`, `title`, dropdown năm học + 3 học kỳ chuẩn (`semester.ts`), gọi `courseApi.createCourse` (L51-56).
  - `frontend/src/components/EnrollModal.tsx`: Nếu chưa đăng nhập (`!hasAuth`), gọi `courseApi.verifyEnrollCode` (`POST /courses/verify-code`) để xác minh trước rồi chuyển qua `AuthModal` (L45-56); nếu đã đăng nhập, gọi `courseApi.enroll` (`POST /courses/enroll`, L58-61). Giao diện ghi rõ phân biệt Mã ghi danh 6 ký tự (VD: `SS450A`) với Mã môn học (`CMU-SE 450`, L121).
  - `frontend/src/components/StudentsView.tsx`: Hiển thị danh sách môn học kèm thẻ mã ghi danh 6 ký tự (`courses.map`, L384-457), nút `Sao chép mã`, nút `Đổi mã` (`handleRegen`), form sửa môn học (`handleSaveCourse`), xóa môn học (`onDeleteCourse`), bảng sinh viên và nút `Xóa sinh viên khỏi lớp` (`onRemoveStudent`, L531-544).
  - `frontend/src/components/Sidebar.tsx`: Dropdown `Chọn môn học` (L311-327) và nút `+ Ghi danh` (Student) / `+ Thêm môn` (Lecturer/Admin).
- **API Endpoints (`backend/app/api/v1/endpoints/courses.py`):**
  - `POST /api/v1/courses/` (L15-25, `ADMIN`/`LECTURER`), `GET /api/v1/courses/` (L28-37), `POST /api/v1/courses/verify-code` (L40-48, public trước khi login), `GET /api/v1/courses/{course_id}` (L51-61), `POST /api/v1/courses/enroll` (L64-73, chỉ `STUDENT`), `PUT /api/v1/courses/{course_id}` (L76-86), `POST /api/v1/courses/{course_id}/regenerate-code` (L89-98), `DELETE /api/v1/courses/{course_id}/students/{student_id}` (L101-116), `GET /api/v1/courses/{course_id}/students` (L119-128), `DELETE /api/v1/courses/{course_id}` (L143-153).
- **Backend Services (`backend/app/services/course_service.py` & `initial_data.py`):**
  - `generate_enrollment_code()` (L23-25): Tạo ngẫu nhiên 6 ký tự `A-Z0-9`.
  - `CourseService.create_course()` (L30-71): Kiểm tra trùng `course_code`, vòng lặp 5 lần sinh `enrollment_code` duy nhất bắt `IntegrityError`.
  - `CourseService.get_user_courses()` (L74-121): Phân nhánh rõ 3 vai trò — `ADMIN` (tất cả môn), `LECTURER` (`Course.creator_id == user.id`), `STUDENT` (`join(CourseEnrollment)` lọc `user_id == user.id`), đồng thời đếm `total_students` và `total_documents` bằng 2 câu query `GROUP BY` tránh N+1 query.
  - `CourseService._resolve_course_by_enrollment_code()` (L147-174): Chuẩn hóa chữ hoa, tìm theo `Course.enrollment_code`; nếu không khớp, kiểm tra tiếp xem chuỗi nhập vào có khớp `Course.course_code` (bỏ khoảng trắng/gạch nối) không để trả thông báo hướng dẫn cụ thể: *"Bạn đang nhập Mã môn học. Vui lòng nhập Mã ghi danh 6 ký tự..."*.
  - `CourseService.enroll_student()` (L188-212): Chèn `CourseEnrollment` và bắt `IntegrityError` (`HTTP 409`).
  - `initial_data._ensure_course_enrollment_codes()` (`initial_data.py:202-231`): Tự động vá nếu có môn học cũ thiếu mã 6 ký tự chuẩn `[A-Z0-9]{6}`.
- **Database Tables (`backend/app/models/course.py`):**
  - `courses` (`course_code` unique, `enrollment_code` unique, `creator_id`) và `course_enrollments` (`UniqueConstraint("course_id", "user_id", name="uq_course_user_enrollment")`).

> **Cách trình bày nhanh trong 2–3 câu (Module 2):**  
> *"Mỗi môn học khi tạo trong `CourseService.create_course` được cấp tự động một `enrollment_code` 6 ký tự duy nhất tách biệt với `course_code`. Khi sinh viên vào `GET /courses/`, hàm `get_user_courses` bắt buộc `JOIN` qua bảng `course_enrollments` có `UniqueConstraint(course_id, user_id)` nên sinh viên tuyệt đối không thấy hay truy cập được môn chưa ghi danh; nếu nhập nhầm mã môn học lúc ghi danh, `_resolve_course_by_enrollment_code` sẽ phát hiện và nhắc đúng mã 6 ký tự."*

---

### Module 3 — Upload & Xử lý Tài liệu PDF

#### 3.1. Sơ đồ truy vết chi tiết
- **Frontend UI & API Client:**
  - `frontend/src/services/api.ts`: `documentApi` (L235-306) gửi `FormData` kèm `onUploadProgress` tới `/courses/{courseId}/documents`, gọi `/documents/{id}/reindex`, `/documents/{id}` (`DELETE`).
  - `frontend/src/components/DocumentsView.tsx`: Drag & drop đa file cho `Lecturer`/`Admin` (L399-438), validate client-side `.pdf`, MIME, khác `0` byte, `<= 25MB` (`validateFileClientSide`, L129-146), danh sách tiến trình upload/lỗi có nút `Thử lại` (L441-527), conditional polling mỗi 2s khi có file đang `uploading`/`processing` (L119-127), nút `Thử lại` re-index khi `status === 'failed'` (L634-646).
  - `frontend/src/components/SourcesPanel.tsx` & `NotebookWorkspace.tsx`: Cho phép Lecturer/Admin kéo thả upload trực tiếp ngay trong không gian chat NotebookLM (`handleUploadPdfs`, `NotebookWorkspace.tsx:159-227`) và tự động tick chọn file mới khi `status === 'indexed'`.
  - `frontend/src/utils/documentStatus.ts`: `normalizeDocStatus()` (L3-14) quy nhất trạng thái từ backend (`uploading`, `processing`, `indexed`, `failed`).
- **API Endpoints (`backend/app/api/v1/endpoints/documents.py`):**
  - `POST /api/v1/courses/{course_id}/documents` (L16-35) & alias `POST /api/v1/documents/upload` (L38-55) — khóa `require_roles(["ADMIN", "LECTURER"])`.
  - `GET /api/v1/courses/{course_id}/documents` (L58-67) & `GET /api/v1/documents` (L70-79).
  - `GET /api/v1/documents/{document_id}` (L82-92).
  - `POST /api/v1/documents/{document_id}/reindex` & `/retry` (L95-105).
  - `DELETE /api/v1/documents/{document_id}` (L210-221).
- **Backend Services & RAG Ingestion Pipeline:**
  - `services/document_service.py`:
    - `sanitize_filename()` (L41-59): Làm sạch tên file chống Path Traversal, giữ Unicode `NFKC`.
    - `upload_and_ingest_document()` (L213-331): Check RBAC (`_verify_document_manage_permission`) → Check extension `.pdf`, `ALLOWED_PDF_MIMES`, size `<= 25MB`, binary signature `b"%PDF-" in content[:16]` → Check trùng SHA-256 (`file_hash`) trong `course_id` → Guard `os.path.commonpath` lưu `uploads/course_{course_id}/{uuid12}_{clean_name}` → Tạo record `status = DocumentStatus.UPLOADING` → Gọi `_run_ingestion_pipeline()`.
    - `_run_ingestion_pipeline()` (L102-210): Chuyển `status = PROCESSING` → Extract (`PageTrackedExtractor.extract_pages`) → Lấy `RAGConfig` từ DB → Chunking (`RecursivePageChunker`) → Embed theo batch (`EMBEDDING_BATCH_SIZE = 32`) → Xóa vector cũ & upsert batch lên ChromaDB → Savepoint `with db.begin_nested():` lưu bảng `document_chunks` → Cập nhật `INDEXED`, `total_pages`, `total_chunks`. Nếu lỗi, rollback vector ChromaDB và gọi `_mark_document_failed()` (L80-99).
    - `delete_document()` (L504-529): Xóa `DocumentChunk` + `Document` trong DB (`commit()`) → `get_vector_store().delete_by_document(document_id)` → `os.remove(file_path)`.
  - `rag/extractor.py`: `PageTrackedExtractor.clean_text()` (L25-44, Unicode `NFKC`, xóa `\x00`, `\xa0`, `\u200b`, `\ufeff`, thay `\xad` → `-`) và `extract_pages()` (L47-85, chặn file encrypted và PDF scan `< 50` ký tự hoặc `< 20` alnum qua `EmptyTextLayerError`).
  - `rag/chunker.py`: `RecursivePageChunker` (L34-146, tách đệ quy độc lập từng trang, mặc định `chunk_size=600`, `chunk_overlap=100` khi nhận từ `RAGConfig`).
  - `rag/embedder.py`: `strip_vietnamese_accents()` (L12-22), `LocalDeterministicEmbeddingService` (L51-102, 384 chiều, unigram + char 3-gram + `vi:` accent-folded) hoặc `OpenAIEmbeddingService` (L105-136, 1536 chiều).
  - `rag/vector_store.py`: `ChromaVectorStore.add_chunks()` (L32-67) tạo ID `c{course_id}_d{doc_id}_p{page}_i{chunk_idx}` và metadata `{course_id, document_id, doc_name, page_number, chunk_index, token_count}`.
- **Database & Storage:**
  - Bảng `documents` & `document_chunks` (`models/document.py`), Collection ChromaDB `smartstudy_course_chunks`, thư mục `uploads/course_{course_id}/`.

> **Cách trình bày nhanh trong 2–3 câu (Module 3):**  
> *"Khi giảng viên upload PDF, `DocumentService.upload_and_ingest_document` kiểm tra chữ ký nhị phân `%PDF-`, trùng lặp `SHA-256` và chặn Path Traversal trước khi lưu đĩa ở trạng thái `UPLOADING`. Sau đó `_run_ingestion_pipeline` chuyển sang `PROCESSING`, dùng `PageTrackedExtractor` chuẩn hóa `NFKC` từng trang (từ chối ngay PDF scan `< 50` ký tự), cắt đoạn `RecursivePageChunker` 600 ký tự không gộp chéo trang, rồi upsert ChromaDB kèm `db.begin_nested()` lưu DB trước khi đánh dấu `INDEXED`. Khi xóa tài liệu, hệ thống xóa tuần tự DB → ChromaDB → file vật lý để đảm bảo không bao giờ phát sinh dữ liệu mồ côi."*

---

### Module 4 — RAG Chat, Citation & Full PDF Viewer

#### 4.1. Sơ đồ truy vết chi tiết
- **Frontend UI & Helpers:**
  - `frontend/src/components/NotebookWorkspace.tsx`: Bố cục 3 cột kiểu NotebookLM (`SourcesPanel` trái + `ChatView` giữa + `ContextualInspector` phải), quản lý `selectedDocIds` (L47, L129-144) và `activeCitation` (L52, L153-157).
  - `frontend/src/components/SourcesPanel.tsx`: Tick chọn từng file PDF `indexed`, nút `Chọn tất cả nguồn` / `Bỏ chọn tất cả`, badge đếm `{selectedDocIds.size}/{indexedDocs.length} đang chọn` (L247-284).
  - `frontend/src/components/ChatView.tsx`: Khóa input nếu `isZeroSources` (L676-709, L993-1006); gọi `fetch` SSE tới `/chat-sessions/{id}/query/stream` gửi `{ query, selected_document_ids }` (L277-289); parser `processSseFrame` xử lý 3 loại event `token` / `done` / `error` (L370-451); `renderGroundedContent` biến `[1]`, `[Nguồn 1]`, `[Doc - Trang X]` thành nút bấm badge trích dẫn (L519-616); tách biệt `msg.isError` (lỗi HTTP/API màu đỏ có nút thử lại) với `msg.isOutOfScope` (Guardrail vàng chống ảo giác, L837-911).
  - `frontend/src/components/ContextualInspector.tsx`: Component `CitationPageInspector` (L29-334) gọi `documentApi.getDocumentPageContent(docId, viewingPage)` lấy toàn bộ text của trang đang xem, highlight đoạn snippet bằng `renderHighlightedPageText`, hỗ trợ nút `Trang trước` / `Trang sau` / `Về trang {initialPage}` và nút `Mở trình xem trang PDF gốc`.
  - `frontend/src/components/CitationDrawer.tsx`: Ngăn kéo chi tiết với 3 tab (`Tất cả`, `Trích đoạn`, `Xem trọn trang PDF`, L379-406), chế độ `PDF gốc (Inline)` dùng `<iframe>` từ Blob URL `/documents/{id}/download?inline=true#page={viewingPage}` (L86-109, L586-597) và chế độ `Ảnh trang (PyMuPDF)` gọi `/documents/{id}/pages/{page}/render?dpi=150` kèm zoom 75%–200% và nút Toàn màn hình (L135-169, L535-630).
  - `frontend/src/utils/highlightText.tsx`: `renderHighlightedPageText()` (L3-64) khớp chuỗi nguyên văn hoặc fallback khớp theo regex tiền tố 120 ký tự đầu bỏ qua sai khác khoảng trắng để bọc thẻ `<mark>`.
- **API Endpoints:**
  - `backend/app/api/v1/endpoints/rag_chat.py`: `POST /courses/{course_id}/chat-sessions` (L21), `GET /courses/{course_id}/chat-sessions` (L39), `GET /chat-sessions/{session_id}/messages` (L51), `POST /chat-sessions/{session_id}/query` (L63), `POST /chat-sessions/{session_id}/query/stream` (L117, trả `StreamingResponse` với `media_type="text/event-stream"` và header `X-Accel-Buffering: no`, `Cache-Control: no-cache`).
  - `backend/app/api/v1/endpoints/documents.py`: `GET /documents/{document_id}/pages/{page_number}` (L108), `GET /documents/{document_id}/download?inline=true` (L126) & `GET /documents/{document_id}/file` (L154, trả `FileResponse` với `Accept-Ranges: bytes`, `inline`), `GET /documents/{document_id}/pages/{page_number}/render` (L180, trả `image/png` + header `X-Total-Pages`).
- **Backend Services & RAG Core:**
  - `services/chat_service.py`: `_resolve_valid_doc_ids()` (L29-59); `query_rag()` (L133-201); `stream_query_rag()` (L240-359) kiểm tra quyền sở hữu session + môn học, đọc `RAGConfigService.get_config(db)`, gọi `db.close()` giải phóng pool trước khi stream, rồi mở `write_db` ghi cặp `ChatMessage` khi nhận `done`.
  - `rag/vector_store.py`: `query()` (L69-129) xây bộ lọc ChromaDB `$and: [{"course_id": ...}, {"document_id": {"$in": ...}}]` và tính `similarity_score = max(0.0, min(1.0, 1.0 - dist))`.
  - `rag/retriever.py`: `GENERIC_FRAMING_BIGRAMS` (L28-40), `compute_grounded_similarity()` (L43-91), `CourseScopedRetriever.retrieve_diagnostics()` (L103-164) over-fetch `candidate_k = min(40, max(k*6, 24))`, chấm câu cục bộ cho local embedder, lọc `score >= th` và trả Top-K giảm dần.
  - `rag/prompt_builder.py`: `INSUFFICIENT_INFO_MESSAGE` (L4), `GroundedPromptBuilder.SYSTEM_INSTRUCTION` (L8-17), `build_user_prompt()` (L35-45).
  - `rag/generator.py`: `GroundedAnswerGenerator` (L332-461) dừng ngay nếu `not chunks`, stream qua `GeminiLLMService` / `OpenAILLMService` / `GroundedMockLLMService`, hậu xử lý regex & gắn 1-indexed `CitationItem` trong `_finalize_answer()` (L364-403).
  - `services/document_service.py`: `get_document_page_content()` (L414-472, ưu tiên đọc trực tiếp từ file PDF via `PageTrackedExtractor.extract_single_page`, fallback ghép các chunk trên trang bằng `_merge_page_chunks` khử overlap), `render_document_page_png()` (L475-501).
- **Database & VectorDB:**
  - `chat_sessions`, `chat_messages` (`models/chat.py`), ChromaDB `smartstudy_course_chunks`.

> **Cách trình bày nhanh trong 2–3 câu (Module 4):**  
> *"Khi sinh viên đặt câu hỏi, `ChatService.stream_query_rag` kiểm tra `selected_document_ids` thuộc đúng môn học và đã `INDEXED`, đóng sớm DB session để không giữ connection pool, rồi giao cho `CourseScopedRetriever` truy vấn ChromaDB với bộ lọc `course_id` + `document_id`. Hàm `compute_grounded_similarity` kết hợp cosine vector với độ phủ từ khóa và bigram chuyên ngành (loại trừ `GENERIC_FRAMING_BIGRAMS`) để cắt lọc dưới ngưỡng `0.50` — nếu rỗng sẽ chặn ngay trước khi gọi LLM. Khi trả lời xong, `_finalize_answer` gắn badge `[1]` ánh xạ tới metadata trang thật, cho phép sinh viên bấm mở nguyên văn trang PDF hoặc ảnh PNG 150 DPI trong `CitationDrawer`."*

---

### Module 5 — Practice Quiz (20–30 câu) & Lời khuyên Ôn tập

#### 5.1. Sơ đồ truy vết chi tiết
- **Frontend UI & API Client:**
  - `frontend/src/services/api.ts`: `quizApi` (L331-377) gồm `getQuizzes`, `generatePracticeQuiz`, `getQuiz`, `submitQuiz`, `getCourseAttempts`, `getAttemptDetail`, `updateQuiz`, `deleteQuiz`; `courseApi.getAnalytics` (L206-209).
  - `frontend/src/components/QuizView.tsx`: Điều phối 4 phase `'setup' | 'history' | 'taking' | 'result'` (L38), timer đếm giây khi thi (L129-135), ngăn double-submit qua `isSubmitting` (L313-335), truyền prompt chủ đề yếu sang Chat qua `onAskAssistant` (L479).
  - `frontend/src/components/quiz/QuizSetupView.tsx`: Nút chọn nhanh `20 / 25 / 30 câu` + slider `20..30` (L249-280), 4 mức độ khó `mixed / easy / medium / hard` (L288-311), checklist tài liệu `INDEXED` (L344-381), thanh tiến trình tạo theo đợt (L386-406), quản lý bài kiểm tra của Giảng viên (Sửa inline, Xem bài làm, Làm thử, Xóa, L430-696).
  - `frontend/src/components/quiz/QuizTakingView.tsx`: Chế độ từng câu hoặc toàn bộ câu, gắn cờ `Xem lại sau` (`flaggedIds`), bảng điều hướng số thứ tự 1–30 (L315-423), modal xác nhận nếu còn câu bỏ trống (L428-464).
  - `frontend/src/components/quiz/QuizResultView.tsx`: 3 khu vực — Tổng quan điểm thang 10 & xếp loại (L64-160), Cố vấn Học tập `weak_topics` gắn badge tên file + trang & nút `Hỏi trợ lý AI về phần này` (L163-299), Chi tiết từng câu lọc `Tất cả / Câu sai / Câu đúng` kèm nút mở trang bài giảng (L302-442).
  - `frontend/src/components/quiz/QuizHistoryView.tsx` & `frontend/src/components/AnalyticsView.tsx`: Xem lại lượt thi cũ (`GET /quiz-attempts/{id}`), 4 KPI cards, biểu đồ phân bố xếp loại, xu hướng 12 lượt thi, Top chủ đề yếu và bảng theo dõi từng sinh viên.
- **API Endpoints (`backend/app/api/v1/endpoints/quizzes.py` & `courses.py`):**
  - `POST /api/v1/quizzes/generate` (L22-36, ràng buộc chặt 20–30 câu) & `POST /api/v1/courses/{course_id}/quizzes/generate` (L39-54).
  - `GET /api/v1/courses/{course_id}/quizzes` (L57-66), `GET /api/v1/quizzes/{quiz_id}` (L69-78), `POST /api/v1/quizzes/{quiz_id}/submit` (L81-97), `GET /api/v1/quiz-attempts/{attempt_id}` (L100-109), `PUT /api/v1/quizzes/{quiz_id}` (L112-119), `DELETE /api/v1/quizzes/{quiz_id}` (L122-128), `GET /api/v1/quizzes/{quiz_id}/attempts` (L131-137), `GET /api/v1/courses/{course_id}/quiz-attempts` (L140-146), `GET /api/v1/courses/{course_id}/analytics` (`courses.py:131-140`).
- **Backend RAG & Services:**
  - `rag/quiz_generator.py`: `QuizGenerator` với `BATCH_SIZE = 10` (L21), `stratified_sample_chunks()` (L64-113), `build_quiz_prompt()` (L116-180), `parse_llm_quiz_response()` (L212-305), `_extract_knowledge_facts()` (L308-355), `_mutate_false_statement()` (L358-371), `_synthesize_grounded_question()` (L374-501), `generate_questions_from_chunks()` (L504-640).
  - `schemas/quiz.py`: `PracticeQuizGenerateRequest` (`ge=20, le=30`), `GeneratedQuestionSchema` (4 options duy nhất), `QuizQuestionResponse` (ẩn đáp án đúng).
  - `services/quiz_service.py`: `generate_practice_quiz_strict()` (L164-220), `_enforce_quiz_access()` (L325-343 — cô lập đề tự luyện cá nhân giữa các sinh viên), `submit_attempt()` (L366-514).
  - `services/study_advisor_service.py`: `compute_grade_label()` (L18-25), `_try_llm_enrichment()` (L28-71), `generate_study_advice()` (L74-266).
  - `services/analytics_service.py`: `get_course_analytics()` (L17-208).
- **Database Tables (`backend/app/models/quiz.py`):**
  - `quizzes`, `quiz_questions`, `quiz_attempts`, `quiz_attempt_answers`.

> **Cách trình bày nhanh trong 2–3 câu (Module 5):**  
> *"Khi tạo đề 20–30 câu, `QuizGenerator` lấy mẫu phân tầng xoay vòng qua tất cả `(document_id, page_number)` đã chọn và gọi LLM theo từng lô `BATCH_SIZE = 10` câu kèm danh sách câu đã sinh ở batch trước để vừa tránh cắt cụt JSON vừa không trùng ý, mọi câu đều qua validator Pydantic `GeneratedQuestionSchema` (và có deterministic fallback nếu chạy offline). Trong lúc thi, `QuizQuestionResponse` giấu hoàn toàn đáp án đúng; khi nộp bài, `QuizService.submit_attempt` chấm điểm ở server và gọi `StudyAdvisorService` gom các câu sai theo chủ đề, tên tài liệu và số trang cụ thể để sinh lộ trình ôn tập gắn nút hỏi thẳng Trợ lý RAG."*

---

### Module 6 — RAG Benchmark & Siêu tham số Admin

#### 6.1. Sơ đồ truy vết chi tiết
- **Frontend UI & API Client:**
  - `frontend/src/services/api.ts`: `adminApi.getRagConfig` / `updateRagConfig` (L158-165), `evaluationApi.runBenchmark` (L215-223).
  - `frontend/src/components/BenchmarkView.tsx`: Hỗ trợ 2 `viewMode` (`'config'` và `'benchmark'`), tải `RAGConfig` từ DB khi mount (L130-148), thanh trượt tinh chỉnh `cosine_threshold` (`0.30..0.85`), `top_k` (`1..10`), `chunk_size` (`300..1000`) và lưu qua `handleSaveTuning` (L177-199), nút `Run Live Review` (`handleRunEvaluation`, L156-175), panel **Anti-Hallucination Guardrail** gồm thanh phân tách Cosine Scale Bar `0.00 -> 1.00` và `Cosine Safety Margin` (L579-809), cùng bảng log từng câu có 4 bộ lọc (`Tất cả`, `Câu kiến thức`, `Câu bẫy`, `Cần lưu ý`, L816-965).
- **API Endpoints:**
  - `backend/app/api/v1/endpoints/admin.py`: `GET /api/v1/admin/rag-config` (L123-131), `PUT /api/v1/admin/rag-config` (L134-143) — yêu cầu `ADMIN`.
  - `backend/app/api/v1/endpoints/evaluation.py`: `POST /api/v1/evaluation/run` (L63-245) — yêu cầu `require_role("admin")`, `_resolve_dataset_path()` (L31-60) chống Path Traversal ngoài thư mục `data/`, tự chọn dataset theo `course_code`, đối chiếu tương thích tài liệu `INDEXED` (gồm khớp SHA-256 khi file bị đổi tên, L137-162).
- **Backend Core, Datasets & Services:**
  - `services/rag_config_service.py`: `RAGConfigService.get_config()` / `update_config()` / `_sync_settings()` (L8-50) đồng bộ cấu hình từ bảng `rag_configs` (`id=1`) vào `settings` runtime.
  - `rag/evaluator.py`: `normalize_doc_name()` (L13-24), `docs_match()` (L34-52), `BenchmarkEvaluator.run_benchmark()` (L121-379) tính toán độc lập `Recall@K`, `Citation Accuracy` (parse `[n]` inline), `Hallucination Rate`, `Unanswerable Detection Rate` (tách `out_of_domain` vs `near_domain`), `False Refusal Rate`, `Guardrail Precision/F1`, `Cosine Safety Margin`, và `mean / median / p95` Latency.
  - `schemas/evaluation.py`: `RAGConfigResponse`, `RAGConfigUpdate`, `BenchmarkMetricItem`, `EvaluationSummaryReport`.
  - Datasets: `backend/data/ground_truth_eval.json` (58 câu cho `CMU-SE 450`), `backend/data/ground_truth_eval_se403.json` (18 câu cho `CMU-SE 403`), `backend/data/ground_truth_eval_se433.json` (18 câu cho `CMU-SE 433`).
- **Database Table:**
  - `rag_configs` (`models/rag_config.py:10-18`).

> **Cách trình bày nhanh trong 2–3 câu (Module 6):**  
> *"Cấu hình siêu tham số RAG (`cosine_threshold`, `top_k`, `chunk_size`, `chunk_overlap`) được lưu làm Single Source of Truth trong bảng `rag_configs` qua `RAGConfigService`, áp dụng đồng nhất cho cả Ingestion, Chat và Benchmark. Khi Admin bấm chạy `POST /api/v1/evaluation/run`, `BenchmarkEvaluator` đánh giá độc lập tầng truy xuất (`Recall@4`) với tầng trích dẫn inline (`Citation Accuracy`), phân tích cả câu bẫy ngoài miền lẫn cận miền và đo trực tiếp `Cosine Safety Margin` giữa điểm câu hợp lệ thấp nhất với câu bẫy cao nhất."*

---

### Module 7 — Hạ tầng Deploy Production

#### 7.1. Sơ đồ truy vết chi tiết
- **Docker Orchestration & Containers:**
  - `docker-compose.yml` (L1-54): Bản 2 container chạy nhanh local (`backend` dùng SQLite + embedded ChromaDB + `frontend` Nginx).
  - `docker-compose.prod.yml` (L1-131): Bản Production 4 container kết nối qua bridge network `smartstudy_net`:
    1. `postgres` (`postgres:16-alpine`, healthcheck `pg_isready`, volume `pg_data`, `mem_limit: 512m`).
    2. `chromadb` (`chromadb/chroma:1.5.9`, `IS_PERSISTENT=TRUE`, healthcheck HTTP `/api/v2/heartbeat`, volume `chroma_data`, `mem_limit: 896m`).
    3. `backend` (build `backend/Dockerfile`, `CHROMA_HOST=chromadb`, `DATABASE_URL=postgresql+psycopg2://...`, healthcheck `curl -f http://localhost:8000/api/v1/health`, volume `uploads_data`, `mem_limit: 1280m`).
    4. `frontend` (build `frontend/Dockerfile`, mount `./deploy/nginx/${NGINX_CONF:-default.conf}`, `./deploy/certbot/www`, `/etc/letsencrypt`, ports `80` & `443`, `mem_limit: 192m`).
  - `backend/Dockerfile` (L1-38): Base `python:3.12-slim`, cài `curl` và `libpq5`, tạo user non-root `appuser` (L18, L31), copy code + `data/sample_pdfs` + `data/ground_truth_eval*.json` + `docker-entrypoint.sh`.
  - `backend/docker-entrypoint.sh` (L1-33): Chạy `settings.validate_runtime_security()` (L5 — chặn khởi động production nếu `SECRET_KEY` mặc định hoặc `< 32` ký tự), `python -m app.initial_data` (L6), tùy chọn auto-seed nếu `AUTO_SEED_ON_EMPTY=true` (L9-15), tự ép `WORKERS=1` nếu dùng SQLite hoặc ChromaDB embedded để tránh xung đột file-lock (L18-24), rồi khởi chạy `gunicorn app.main:app -k uvicorn.workers.UvicornWorker --timeout 300 --keep-alive 75` (L27-33).
  - `frontend/Dockerfile` (L1-27): Multi-stage build — Stage 1 `node:22-alpine` chạy `npm ci` + `npm run build` với `VITE_API_URL=/api/v1`; Stage 2 `nginx:1.27-alpine` copy `dist/` + healthcheck `http://127.0.0.1/health`.
- **Cấu hình Nginx Reverse Proxy:**
  - `deploy/nginx/default.conf` (L1-66) & `deploy/nginx/https.conf` (L1-84) & `frontend/nginx.conf` (L1-49):
    - Upload lớn: `client_max_body_size 30M;` (khớp giới hạn backend 25MB + overhead multipart).
    - SSE Streaming & Quiz timeout: `proxy_http_version 1.1;`, `proxy_set_header Connection "";`, `proxy_buffering off;`, `proxy_cache off;`, `proxy_request_buffering off;`, `proxy_read_timeout 300s;`, `proxy_send_timeout 300s;`, `chunked_transfer_encoding on;`.
    - Bảo mật & PDF iframe: `X-Content-Type-Options "nosniff"`, `X-Frame-Options "SAMEORIGIN"` (cho phép `<iframe>` PDF cùng domain), `Strict-Transport-Security` (trong `https.conf`).
    - SPA & SSL: `try_files $uri $uri/ /index.html;` (chống 404 khi F5), `/.well-known/acme-challenge/` cho Certbot renew SSL không downtime, giữ `location = /health` HTTP để Docker container healthcheck luôn pass.
- **Healthcheck, Seed, Consistency, Pre-flight, Backup & CI:**
  - `backend/app/main.py` (`detailed_health_check`, L94-153): Kiểm tra sống đồng thời Database (`SELECT 1`), ChromaDB (`health_check()`), quyền ghi `UPLOAD_DIR` (`NamedTemporaryFile`), và `RAGConfig`; trả `200` (`healthy`) hoặc `503` (`degraded`).
  - `backend/scripts/seed_defense_data.py` (L1-931): Script seed idempotent (hỗ trợ `--reset`) nạp 15 users, 3 môn học, 8 PDF thật qua `DocumentService._run_ingestion_pipeline`, 14 chat sessions, 7 quizzes (20–25 câu), 37 attempts.
  - `backend/scripts/check_data_consistency.py` (L1-270) & wrapper `scripts/check_data_consistency.py`: Kiểm tra & tự sửa (`--fix --strict`) lệch dữ liệu giữa Relational DB ↔ ChromaDB ↔ `uploads/`.
  - `scripts/preflight_check.py` (L1-435): Chạy 8 bài kiểm tra HTTP End-to-End trực tiếp trên server thật trước giờ bảo vệ.
  - `scripts/backup.sh` (L1-82): `pg_dump` (hoặc copy `smartstudy.db`) + nén `uploads_data` & `chroma_data` thành `backups/smartstudy_backup_YYYYMMDD_HHMMSS.tar.gz`, kiểm tra integrity (`tar -tzf`) và xóa bản cũ quá 7 ngày.
  - `.github/workflows/ci.yml` (L1-64): Tự động chạy `pytest tests/ -v` trên Python 3.12 và `npm run lint`, `npm test`, `npm run build` trên Node.js 24 mỗi khi push/PR vào `main`/`develop`.

> **Cách trình bày nhanh trong 2–3 câu (Module 7):**  
> *"Ở Production (`docker-compose.prod.yml`), hệ thống tách làm 4 container độc lập: PostgreSQL 16, ChromaDB HTTP Server (tránh khóa file SQLite/Chroma khi chạy nhiều worker), Backend FastAPI chạy bằng Gunicorn dưới quyền non-root `appuser`, và Nginx 1.27 làm Reverse Proxy. Trong cấu hình Nginx (`deploy/nginx/default.conf` và `https.conf`), tụi em đặt `client_max_body_size 30M` cho upload giáo trình lớn và tắt hoàn toàn buffering (`proxy_buffering off`, `proxy_read_timeout 300s`) để luồng SSE trả từng token theo thời gian thực không bị kẹt ở proxy."*
