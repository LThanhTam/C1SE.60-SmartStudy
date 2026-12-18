# SỔ TAY TỔNG HỢP SMARTSTUDY AI — ALL-IN-ONE HANDBOOK (C1SE.60)

> **Dự án:** SmartStudy AI (`SS-APLA` — *AI-Powered Learning Assistant Based on Course Materials*)  
> **Học phần:** Capstone Project 1 (`CMU-SE 450`) — Nhóm **C1SE.60** — Viện Đào tạo Quốc tế, Đại học Duy Tân (DTU)  
> **Giảng viên hướng dẫn:** TS. Hong Soon Goo  
> **Mục đích sổ tay:** Viết theo kiểu "đàn anh ngồi chỉ trực tiếp cho anh em trong nhóm", giải thích bản chất vấn đề bằng ngôn ngữ đời thường, **100% đối chiếu trực tiếp từ mã nguồn thực tế trong repo** (không bịa, không giấu điểm vênh với tài liệu Proposal/Báo cáo) để cả 5 thành viên đọc một lần là thông suốt từ nghiệp vụ, code đến trả lời phản biện Hội đồng.

---

## MỤC LỤC NHANH
- [PHẦN 1: BỨC TRANH TOÀN CẢNH & TOÀN BỘ NGHIỆP VỤ CỦA DỰ ÁN](#phần-1-bức-tranh-toàn-cảnh--toàn-bộ-nghiệp-vụ-của-dự-án)
- [PHẦN 2: GIẢI THÍCH CHI TIẾT TỪNG CHỨC NĂNG HOẠT ĐỘNG NHƯ THẾ NÀO](#phần-2-giải-thích-chi-tiết-từng-chức-năng-hoạt-động-như-thế-nào)
- [PHẦN 3: CÁCH KÉO API & PHẦN MOCK / FALLBACK CỦA DỰ ÁN (BÓC TÁCH MINH BẠCH)](#phần-3-cách-kéo-api--phần-mock--fallback-của-dự-án-bóc-tách-minh-bạch)
- [PHẦN 4: PHÂN CÔNG & PHẦN PHỤ TRÁCH CỦA TỪNG THÀNH VIÊN TRONG TÀI LIỆU](#phần-4-phân-công--phần-phụ-trách-của-từng-thành-viên-trong-tài-liệu)
- [PHẦN 5: NGÂN HÀNG CÂU HỎI PHẢN BIỆN "SOI SÂU" CỦA HỘI ĐỒNG (18 CÂU) & CÂU TRẢ LỜI CHI TIẾT](#phần-5-ngân-hàng-câu-hỏi-phản-biện-soi-sâu-của-hội-đồng-18-câu--câu-trả-lời-chi-tiết)

---

# PHẦN 1: BỨC TRANH TOÀN CẢNH & TOÀN BỘ NGHIỆP VỤ CỦA DỰ ÁN

## 1.1. Dự án giải quyết bài toán gì? Vì sao sinh viên không copy giáo trình dán thẳng vào ChatGPT?

Anh em cứ hình dung cảnh sinh viên ôn thi cuối kỳ môn chuyên ngành CMU-SE (như `CMU-SE 450`, `CMU-SE 403`, `CMU-SE 433`): mỗi môn có cả chục file slide PDF song ngữ Anh–Việt, dài hàng trăm trang. Đa số các bạn hay copy từng đoạn hoặc thả file lên ChatGPT / Gemini Web hỏi cho nhanh. Nghe thì tiện, nhưng ngoài đời thực học thuật lại dính **5 cái bẫy rất nặng**:

1. **ChatGPT hay "chém gió" lệch giáo trình (Hallucination & Curriculum Drift):** ChatGPT trả lời bằng kiến thức rộng ngoài Internet. Nhiều khái niệm trong đề cương của thầy ở Đại học Duy Tân định nghĩa rất cụ thể (ví dụ ngưỡng hiệu năng, quy trình Scrum hay chuẩn CMMI/ISO 9000 trong slide), ChatGPT lại trả lời theo sách khác → sinh viên chép vào bài thi bị mất điểm oan.
2. **Không cách ly được theo lớp học & môn học:** ChatGPT là công cụ cá nhân, không có khái niệm "lớp `CMU-SE 450` của thầy Hong Soon Goo". Mỗi sinh viên phải tự đi kiếm slide, tự upload lại, dễ học nhầm bản slide cũ hoặc lẫn kiến thức môn A sang môn B.
3. **Không kiểm chứng được tới từng trang PDF gốc:** Khi AI trả lời một câu nghe rất xuôi tai, sinh viên không biết thông tin đó nằm ở file nào, trang số mấy để mở ra đối chiếu xem AI có đang bịa không.
4. **Không biết từ chối khi tài liệu không có thông tin:** Nếu bạn hỏi một câu ngoài lề (ví dụ *"Giá vàng hôm nay bao nhiêu?"* hay *"Kubernetes hoạt động sao?"* trong môn chỉ học Scrum), ChatGPT vẫn nhiệt tình trả lời thay vì cảnh báo *"Slide môn này không có dạy phần này!"*.
5. **Đứt gãy vòng khép kín ôn tập:** Hỏi xong là thôi. Chatbot phổ thông không thể tự bốc đều kiến thức khắp các trang slide để tạo đề trắc nghiệm 20–30 câu theo độ khó Bloom, chấm điểm lưu lịch sử tiến bộ, rồi chỉ tận mặt *"Bạn đang yếu phần NFR — mở ngay trang 1 file X đọc lại đi!"*.

**SmartStudy AI giải quyết trọn vẹn 5 bài toán trên bằng 5 điểm ăn tiền:**
- **Cô lập cứng theo từng môn học (`course_id`)**: Dữ liệu của môn nào chỉ nằm trong không gian của môn đó, từ SQL (`PostgreSQL`/`SQLite`) cho tới kho vector (`ChromaDB`).
- **Chọn từng file nguồn kiểu NotebookLM (`selected_document_ids`)**: Trong một môn có 3–5 file PDF, sinh viên muốn ôn chương nào thì tick đúng file đó ở cột trái — AI chỉ được phép đọc đúng các file đang tick.
- **Trích dẫn đến từng trang PDF gốc + Mở xem trọn trang**: Mọi câu trả lời đều gắn thẻ `[1]`, `[2]` bấm vào là trượt ngay thanh **Citation Drawer** xem nguyên văn trang PDF (cả văn bản được tô sáng `<mark>` lẫn trình xem PDF gốc hoặc ảnh trang render 150 DPI).
- **Chốt chặn chống ảo giác (Anti-Hallucination Guardrail)**: Nếu câu hỏi lạc đề (không đạt ngưỡng tương đồng Cosine), hệ thống **cắt ngang trước khi gọi LLM** và trả lời thẳng: *"Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này."*
- **Vòng khép kín Luyện đề Quiz 20–30 câu + Cố vấn ôn tập (`StudyAdvisorService`)**: Làm bài xong biết ngay điểm hệ 10, xếp loại, chủ đề nào sai nhiều nhất kèm tên file + số trang cần đọc lại, và có luôn nút **"Hỏi trợ lý AI về phần này"** đẩy thẳng sang khung Chat.

---

## 1.2. Toàn bộ nghiệp vụ theo từng vai trò (Student – Lecturer – Admin)

Hệ thống được thiết kế theo mô hình **RBAC (Role-Based Access Control — phân quyền dựa trên vai trò)** với 3 vai trò tách bạch hoàn toàn cả ở giao diện lẫn API Backend:

### A. Vai trò Sinh viên (`STUDENT`)
1. **Đăng ký / Đăng nhập:** Tự đăng ký tài khoản sinh viên (kiểm tra MSSV Đại học Duy Tân 10–11 chữ số đầu `27`–`32` tương ứng khóa K27–K32) hoặc đăng nhập bằng email + mật khẩu.
2. **Quản lý tài khoản cá nhân:** Mở hộp thoại Hồ sơ để cập nhật họ tên, MSSV, số điện thoại, khoa/lớp (email chỉ đọc, không thể tự đổi quyền) và đổi mật khẩu (đổi xong tự cấp token mới, đá văng các phiên cũ).
3. **Ghi danh vào môn học bằng mã 6 ký tự:** Bấm **"+ Ghi danh"** (ví dụ nhập `SS450A` hoặc `SS433C` do giảng viên phát trên lớp). Chỉ những môn đã ghi danh mới hiện trong danh sách môn học của sinh viên.
4. **Chọn tài liệu nguồn kiểu NotebookLM & Hỏi đáp RAG:** Vào tab **Trợ lý AI (RAG Chat)** → tick chọn các file PDF đã ở trạng thái `INDEXED` ở cột trái → đặt câu hỏi (hoặc bấm câu hỏi gợi ý theo môn) → nhận câu trả lời chạy từng chữ (**SSE Streaming**) kèm thẻ trích dẫn `[1]`, `[2]` → bấm vào thẻ để mở **Citation Drawer** xem trọn trang PDF gốc. Nếu hỏi lạc đề → hiện khung cảnh báo Guardrail không bịa đáp án.
5. **Tạo & làm bài Quiz 20–30 câu + Xem lời khuyên ôn tập:** Vào tab **Ôn tập Trắc nghiệm** → chọn tài liệu nguồn, số lượng 20–30 câu, độ khó (`Dễ`, `Trung bình`, `Khó`, `Hỗn hợp`) → làm bài (có đồng hồ bấm giờ, gắn cờ câu phân vân) → nộp bài → Backend chấm điểm thang 10, xếp loại và hiển thị lộ trình ôn tập từ `StudyAdvisorService` (chỉ rõ chủ đề yếu + file + trang). Xem lại toàn bộ các lần thi cũ ở tab **Lịch sử làm bài** và tải giáo trình ở tab **Giáo trình môn học**.

### B. Vai trò Giảng viên (`LECTURER`)
1. **Đăng nhập:** Dùng tài khoản do Admin cấp (hệ thống chặn không cho tự đăng ký làm Giảng viên ở trang công khai).
2. **Quản lý Môn học & Mã ghi danh 6 ký tự:** Tạo môn học mới (hệ thống tự sinh mã ghi danh 6 ký tự in hoa như `SS450A`), chỉnh sửa thông tin môn, tạo lại mã ghi danh mới nếu bị lộ (`regenerate-code`), xem danh sách sinh viên đã ghi danh và xóa sinh viên ra khỏi lớp nếu cần.
3. **Upload giáo trình PDF & Quản lý trạng thái lập chỉ mục:** Vào tab **Giáo trình & Upload PDF** → kéo thả file PDF (tối đa 25MB) → theo dõi vòng đời xử lý `UPLOADING → PROCESSING → INDEXED` (hoặc `FAILED` kèm lý do nếu là PDF scan ảnh không có text) → có nút **Lập chỉ mục lại (Re-index)** nếu cần và nút **Xóa** (xóa đồng bộ cả DB, ChromaDB và file trên đĩa).
4. **Kiểm thử RAG Chat trên chính slide của mình:** Giảng viên có quyền dùng **Trợ lý AI (RAG Chat)** trên môn mình dạy để kiểm tra xem AI trả lời và trích dẫn slide của mình đã chuẩn chưa.
5. **Quản lý Bài kiểm tra & Xem Báo cáo môn học:** Tạo đề Quiz 20–30 câu giao cho cả lớp, sửa tiêu đề/mô tả hoặc xóa đề, xem bảng kết quả làm bài của sinh viên. Vào tab **Báo cáo môn học** (`AnalyticsView`) để xem phổ điểm lớp (Xuất sắc / Khá / Trung bình / Cần ôn tập), top các chủ đề sinh viên hay sai nhất trong lớp và tiến độ từng bạn.

### C. Vai trò Quản trị viên (`ADMIN`)
1. **Quản lý người dùng & Tạo tài khoản Giảng viên:** Vào tab **Quản lý Người dùng & Tạo tài khoản GV** (`AdminUsersView`) → tìm kiếm/lọc theo vai trò → tạo tài khoản mới cho Giảng viên (có thể để trống mật khẩu để hệ thống tự sinh mật khẩu mạnh `Ss@...`), đổi vai trò, bật/tắt khóa tài khoản (`is_active`), đặt lại mật khẩu (tự tăng `token_version` thu hồi phiên cũ), xóa tài khoản test (chặn xóa người đang sở hữu môn/tài liệu để bảo toàn dữ liệu, và chặn Admin tự khóa/tự hạ quyền chính mình).
2. **Giám sát toàn bộ môn học:** Xem và quản lý mọi môn học trên toàn hệ thống ở tab **Quản lý Môn học & Mã ghi danh**.
3. **Cấu hình siêu tham số RAG Engine:** Vào tab **Cấu hình RAG Engine** (`BenchmarkView` chế độ `config`) → tinh chỉnh `Cosine Threshold` (mặc định `0.50`), `Top-K` (mặc định `4`), `Chunk Size` (mặc định `600`), lưu thẳng vào bảng `rag_configs` (áp dụng ngay lập tức cho toàn hệ thống mà không cần khởi động lại server).
4. **Chạy đánh giá RAG Benchmark:** Vào tab **Đo lường RAG Benchmark** → chọn môn học (`CMU-SE 450`, `CMU-SE 403`, `CMU-SE 433`) → bấm chạy đánh giá tự động trên tập Ground-Truth (58 / 18 / 18 câu) → xem trực quan `Recall@K`, `Citation Accuracy`, `Hallucination Rate`, `Trap Detection (OOD & Near-domain)`, `Cosine Safety Margin` và `P95 Latency`.

---

# PHẦN 2: GIẢI THÍCH CHI TIẾT TỪNG CHỨC NĂNG HOẠT ĐỘNG NHƯ THẾ NÀO

*(Thuật ngữ giải thích nhanh: **JWT** là "thẻ ra vào điện tử" có chữ ký mã hóa mà server cấp cho bạn sau khi đăng nhập; **SSE (Server-Sent Events)** là đường ống một chiều để server đẩy từng chữ AI viết về trình duyệt theo thời gian thực; **RAG (Retrieval-Augmented Generation)** là kỹ thuật "tìm đúng đoạn giáo trình trước rồi mới cho AI đọc để trả lời"; **Cosine Similarity** là thước đo xem hai đoạn văn có gần nghĩa nhau không, thang từ `0` đến `1`.)*

---

## 2.1. Xác thực, Phân quyền RBAC, Profile & Thanh Sidebar 3 vai trò

1. **Người dùng bấm gì trên màn hình?**
   - Nhấn **Đăng nhập** trên `LandingView` → nhập email/mật khẩu trong `AuthModal.tsx` (hoặc đăng ký sinh viên trong `RegisterModal.tsx`).
   - Sau khi vào app, ở chân thanh Sidebar có thẻ tài khoản cá nhân để bấm mở `ProfileModal.tsx` (2 tab: *Hồ sơ cá nhân* và *Đổi mật khẩu*).
   - Ở đầu Sidebar có hàng 3 nút vai trò: **Sinh viên | Giảng viên | Admin** — chỉ vai trò của bạn sáng lên và mở menu con, 2 vai trò còn lại hiện biểu tượng ổ khóa (`Lock`).
2. **Dữ liệu đi qua những file / hàm nào?**
   - **Frontend:** `AuthModal.tsx` → `AuthContext.tsx` (`login()`) → `frontend/src/services/api.ts` (`authApi.login`, `userApi.updateMe`, `authApi.changePassword`). Phân quyền giao diện được khóa 2 lớp tại `Sidebar.tsx` (dòng `230-255`: kiểm tra `user.role === group.key`) và `UnifiedRAGApp.tsx` (`ALLOWED_MODULES_BY_ROLE`, `PATH_TO_ROUTE`, dòng `33-74` và `200-234`: chặn luôn cả trường hợp gõ trực tiếp URL như `/admin/users` lên thanh địa chỉ).
   - **Backend:** `endpoints/auth.py` (`/auth/login`, `/auth/refresh`, `/auth/register-student`, `/auth/change-password`), `endpoints/users.py` (`PATCH /users/me`), đi qua `AuthService` (`services/auth_service.py`), `UserService` (`services/user_service.py`), `core/security.py` và `core/rbac.py`.
3. **DB / Bảo mật xử lý gì bên dưới?**
   - **Mật khẩu:** `validate_password_byte_length()` (`core/security.py:10-15`) chặn mật khẩu vượt quá 72 byte UTF-8 (tránh lỗi cắt ngầm của `bcrypt`), sau đó băm bằng `bcrypt.gensalt(rounds=12)`.
   - **JWT & Thu hồi token tức thì (`token_version`):** Khi đăng nhập thành công, server ký 2 token bằng thuật toán `HS256`: **Access Token** sống **60 phút** và **Refresh Token** sống **7 ngày**, payload gồm `sub` (user ID), `role`, `exp`, `type` (`access`/`refresh`), và **`tv` (`token_version`)**. Mọi request gửi lên đều qua `get_current_user()` (`core/rbac.py:17-39`): giải mã JWT rồi kiểm tra `int(token_version) != int(user.token_version or 0)`. Khi bạn đổi mật khẩu (`auth_service.py:238`) hoặc bị Admin reset mật khẩu (`user_service.py:204`), `token_version` tăng thêm `+1` → mọi token cũ trên thiết bị khác lập tức bị đá ra (`401`). Tiếp đó `get_current_active_user()` kiểm tra `is_active` (khóa tài khoản → `403`), và `require_roles([...])` kiểm tra vai trò thật từ bảng `roles`.
   - **Chống Mass Assignment ở Profile:** Schema `UserProfileUpdate` (`schemas/user.py:47-55`) đặt `model_config = ConfigDict(extra="ignore")` và chỉ khai báo đúng 4 trường `full_name`, `student_code`, `phone`, `department`. Dù kẻ xấu dùng Postman gửi thêm `"role": "ADMIN"` hay `"is_active": true`, Pydantic tự động vứt bỏ và `UserService.update_current_user_profile()` (`user_service.py:21-47`) chỉ gán đúng 4 trường whitelist này.
4. **Kết quả trả về hiển thị ra sao?**
   - Đăng nhập thành công: lưu `smartstudy_access_token`, `smartstudy_refresh_token`, `smartstudy_user` vào `localStorage`, mở ngay không gian làm việc đúng vai trò.
   - Nếu sinh viên cố bấm vào tab **Giảng viên** hoặc **Admin** bị khóa trên Sidebar → hiện Toast cảnh báo: *"Tài khoản của bạn thuộc vai trò Sinh viên, không có quyền mở chức năng này."*
   - Đổi mật khẩu thành công: Backend trả về cặp `access_token` và `refresh_token` mới (ứng với `token_version` mới) để người dùng hiện tại không bị văng ra ngoài.

---

## 2.2. Quản lý Môn học & Mã ghi danh 6 ký tự

1. **Người dùng bấm gì trên màn hình?**
   - **Giảng viên / Admin:** Bấm **"+ Thêm môn"** trên Sidebar → điền Mã môn học (`CMU-SE 450`), Tên môn, Học kỳ, Mô tả trong `CreateCourseModal.tsx`. Hoặc vào tab **Quản lý Môn học & Sinh viên** (`StudentsView.tsx`) để xem mã ghi danh 6 ký tự, bấm đổi mã mới, hoặc xóa sinh viên khỏi lớp.
   - **Sinh viên:** Bấm **"+ Ghi danh"** trên Sidebar (hoặc **Ghi danh môn học** trên Landing Page) → nhập mã 6 ký tự vào `EnrollModal.tsx`.
2. **Dữ liệu đi qua những file / hàm nào?**
   - **Frontend:** `CreateCourseModal.tsx` / `EnrollModal.tsx` / `StudentsView.tsx` → `api.ts` (`courseApi.getCourses`, `createCourse`, `enroll`, `verifyEnrollCode`, `regenerateCode`, `getStudents`, `removeStudent`).
   - **Backend:** `endpoints/courses.py` → `CourseService` (`services/course_service.py`).
3. **DB xử lý gì bên dưới?**
   - **Sinh mã ghi danh 6 ký tự (`course_service.py:23-25`, `39-70`):** Hàm `generate_enrollment_code()` chọn ngẫu nhiên 6 ký tự từ `A-Z` và `0-9`, kiểm tra trùng trong bảng `courses` và có vòng lặp retry 5 lần bắt `IntegrityError` để chống va chạm đồng thời.
   - **Lọc môn học tuyệt đối theo vai trò (`CourseService.get_user_courses`, `course_service.py:74-121`):**
     - `ADMIN`: thấy toàn bộ môn học.
     - `LECTURER`: chỉ thấy môn có `Course.creator_id == user.id`.
     - `STUDENT`: `JOIN` cứng với bảng `course_enrollments` theo `user_id` — **tuyệt đối không trả về môn chưa tham gia**.
   - **Phân biệt lỗi nhập nhầm Mã môn học với Mã ghi danh (`_resolve_course_by_enrollment_code`, `course_service.py:147-174`):** Nếu tra theo `enrollment_code` không ra, Backend tự bỏ khoảng trắng/dấu gạch ngang rồi so với cột `course_code` trong DB. Nếu khớp (ví dụ sinh viên gõ `CMU-SE 450` hoặc `CMUSE450`), trả HTTP `400` kèm câu nhắc rõ ràng: *"Bạn đang nhập Mã môn học. Vui lòng nhập Mã ghi danh 6 ký tự do Giảng viên cung cấp (Ví dụ: SS450A)."* Nếu sai hẳn mới trả `404`.
   - **Chống ghi danh trùng:** Bảng `course_enrollments` có `UniqueConstraint("course_id", "user_id")` (`models/course.py:44`); nếu đã tham gia trả HTTP `409 Conflict`.
4. **Kết quả trả về hiển thị ra sao?**
   - Sinh viên ghi danh xong → môn học lập tức xuất hiện trong dropdown **Chọn môn học** ở Sidebar và tự động chuyển sang môn đó để xem tài liệu / hỏi đáp ngay.

---

## 2.3. Upload, Bóc tách PDF & Đồng bộ Xóa tài liệu

1. **Người dùng bấm gì trên màn hình?**
   - Giảng viên vào tab **Giáo trình & Upload PDF** (`DocumentsView.tsx`) → kéo thả hoặc chọn file `.pdf` → thấy thanh tiến trình upload + trạng thái xử lý → sau vài giây file chuyển sang nhãn xanh **Đã lập chỉ mục (`INDEXED`)** kèm số trang và số chunks. Khi cần xóa, bấm icon thùng rác trên dòng tài liệu.
2. **Dữ liệu đi qua những file / hàm nào?**
   - **Frontend:** `DocumentsView.tsx` → `api.ts` (`documentApi.uploadDocument` dùng `multipart/form-data` có `onUploadProgress`, `reindexDocument`, `deleteDocument`) + `utils/documentStatus.ts` chuẩn hóa nhãn trạng thái.
   - **Backend:** `endpoints/documents.py` (`POST /courses/{course_id}/documents`, `POST /documents/{id}/reindex`, `DELETE /documents/{id}`) → `DocumentService` (`services/document_service.py`) → `PageTrackedExtractor` (`rag/extractor.py`) → `RecursivePageChunker` (`rag/chunker.py`) → `get_embedding_service()` (`rag/embedder.py`) → `ChromaVectorStore` (`rag/vector_store.py`).
3. **DB / ChromaDB / Ổ đĩa xử lý gì bên dưới?**
   - **Kiểm định an toàn 5 lớp (`document_service.py:220-308`):**
     1. RBAC: chỉ `ADMIN` hoặc `LECTURER` chủ môn (`_verify_document_manage_permission`).
     2. Kiểm tra đuôi `.pdf` và MIME trong `ALLOWED_PDF_MIMES`.
     3. Đọc từng khối 64KB, chặn file rỗng (`0 byte`) và file `> 25MB` (`MAX_UPLOAD_SIZE_MB = 25`), kiểm tra **chữ ký nhị phân (magic bytes)** `b"%PDF-"` trong 16 byte đầu (chặn file `.exe`/`.docx` đổi tên thành `.pdf`).
     4. Tính mã băm **SHA-256** (`file_hash`): nếu trùng file đã `INDEXED` trong cùng `course_id` → báo lỗi `409 Conflict`; nếu bản cũ trước đó bị `FAILED` thì tự xóa bản lỗi cũ rồi cho nạp lại.
     5. `sanitize_filename()` + kiểm tra `os.path.commonpath()` chống tấn công **Path Traversal (`../`)**, lưu vào `uploads/course_{course_id}/{uuid12}_{clean_name}`.
   - **Vòng đời trạng thái & Pipeline trích xuất (`_run_ingestion_pipeline`, `document_service.py:102-210`):**
     - Lưu dòng DB ban đầu với `status = UPLOADING`, sau đó chuyển `status = PROCESSING`.
     - **Bóc tách theo trang (`PageTrackedExtractor.extract_pages`, `extractor.py:47-85`):** Mở bằng `pymupdf.open()`, chặn file đặt mật khẩu, duyệt từng trang giữ số trang `1-indexed`. Hàm `clean_text()` chạy chuẩn hóa Unicode **`NFKC`** (gom dấu tiếng Việt tổ hợp về chuẩn thống nhất), đổi non-breaking space `\xa0` thành khoảng trắng thường, xóa ký tự ẩn (`\x00`, `\u200b`, `\ufeff`), đổi soft hyphen `\xad` thành `-`. Nếu tổng ký tự `< 50` hoặc chữ-số `< 20` (PDF ảnh scan) → ném `EmptyTextLayerError` và gọi `_mark_document_failed()` gắn `FAILED` (tuyệt đối không để kẹt ở `PROCESSING`).
     - **Chia đoạn theo trang (`RecursivePageChunker.chunk_pages`, `chunker.py:114-146`):** Lấy `chunk_size` (`600`) và `chunk_overlap` (`100`) từ bảng `rag_configs`. Chia đệ quy theo thứ tự dấu ngắt tự nhiên `["\n\n", "\n", ". ", "? ", "! ", "; ", ", ", " "]` **tách riêng từng trang** (không cắt xuyên qua 2 trang để số trang trích dẫn luôn chính xác tuyệt đối).
     - **Vector hóa & Giao dịch bù trừ (Compensating Transaction):** Tính toàn bộ embedding theo batch (`EMBEDDING_BATCH_SIZE = 32`) trước. Tính xong hết mới xóa vector cũ (nếu re-index) và upsert lên ChromaDB (`smartstudy_course_chunks`) với ID dạng `c{course_id}_d{doc_id}_p{page}_i{idx}` và metadata đầy đủ. Tiếp theo mở savepoint `with db.begin_nested():` để ghi bảng `document_chunks` và cập nhật `status = INDEXED`. Nếu lỗi SQL xảy ra sau khi đã đẩy ChromaDB → khối `except` tự động gọi `vector_store.delete_by_document(doc_id)` để rollback vector và gắn `FAILED`.
   - **Xóa đồng bộ 3 nơi (`DocumentService.delete_document`, `document_service.py:504-529`):** (1) Xóa `DocumentChunk` + `Document` trong SQL và `commit()` trước → (2) Xóa toàn bộ vector trong ChromaDB theo `where={"document_id": document_id}` → (3) Xóa file vật lý bằng `os.remove(file_path)`.
4. **Kết quả trả về hiển thị ra sao?**
   - Bảng tài liệu cập nhật ngay trạng thái `Đã lập chỉ mục`, hiển thị số trang (vd: `5 trang`) và số phân đoạn (vd: `18 chunks`), đồng thời file mới tự động xuất hiện bên Cột Trái (Sources Panel) của màn hình RAG Chat để sinh viên tick chọn.

---

## 2.4. Hỏi đáp RAG, SSE Streaming, Chặn ảo giác & Xem trọn trang PDF

1. **Người dùng bấm gì trên màn hình?**
   - Trong `NotebookWorkspace.tsx`, sinh viên tick chọn các tài liệu ở cột trái (`SourcesPanel.tsx`), nhập câu hỏi vào khung chat (`ChatView.tsx`) rồi nhấn **Gửi** (có nút **Dừng** để ngắt stream giữa chừng). Khi câu trả lời hiện ra kèm thẻ `[1]`, `[2]`, bấm vào thẻ để mở `CitationDrawer.tsx` xem trọn trang PDF gốc.
2. **Dữ liệu đi qua những file / hàm nào?**
   - **Frontend:** `ChatView.tsx` (`handleSendMessage`, `processSseFrame`, `renderGroundedContent`, `handleStopGenerating`) dùng **Native `fetch` + `ReadableStream` + `AbortController`** gọi `POST /api/v1/chat-sessions/{session_id}/query/stream`. Bấm trích dẫn → `CitationDrawer.tsx` gọi song song `GET /documents/{id}/pages/{page}` (lấy toàn văn trang), `GET /documents/{id}/download?inline=true` (tải PDF blob nhúng iframe `#page=X`) và tùy chọn `GET /documents/{id}/pages/{page}/render?dpi=150` (ảnh PNG PyMuPDF).
   - **Backend:** `endpoints/rag_chat.py` → `ChatService.stream_query_rag()` (`services/chat_service.py:240-359`) → `CourseScopedRetriever.retrieve()` (`rag/retriever.py`) → `ChromaVectorStore.query()` (`rag/vector_store.py`) → `GroundedPromptBuilder` (`rag/prompt_builder.py`) → `GroundedAnswerGenerator.stream_generate()` & `_finalize_answer()` (`rag/generator.py`).
3. **DB / ChromaDB / AI xử lý gì bên dưới?**
   - **Bước 1 — Lọc cứng phạm vi (`_resolve_valid_doc_ids`, `chat_service.py:29-59`):** Nếu sinh viên không tick file nào (`[]`) → báo lỗi `400 NO_SOURCES_SELECTED`. Nếu có tick → Backend lọc giao `selected_document_ids` với các file thực sự thuộc `course_id` và đang `INDEXED` (chặn tấn công gửi ID file của môn khác).
   - **Bước 2 — Giải phóng kết nối DB trước khi Stream (`chat_service.py:270-273`):** Đọc xong cấu hình `RAGConfig` là đóng ngay DB session (`db.close()`) trước khi bước vào vòng lặp gọi LLM, tránh giữ chết connection pool suốt 2–4 giây chờ AI sinh chữ.
   - **Bước 3 — Truy vấn Vector & Chấm điểm lai (`CourseScopedRetriever`, `retriever.py:103-164`):**
     - Nhúng câu hỏi thành vector (`embed_query`), kéo rộng `candidate_k = min(40, max(k*6, 24))` ứng viên từ ChromaDB với điều kiện bắt buộc `where={"$and": [{"course_id": course_id}, {"document_id": {"$in": valid_doc_ids}}]}`.
     - ChromaDB trả về khoảng cách Cosine (`distance`), `vector_store.py:122` đổi thành điểm tương đồng: `similarity_score = max(0.0, min(1.0, 1.0 - float(dist)))`.
     - Nếu đang dùng `LocalDeterministicEmbeddingService`, hệ thống còn tính dot-product ở cấp từng câu (sentence-level) để lấy điểm khớp cao nhất.
     - Sau đó `compute_grounded_similarity()` (`retriever.py:43-91`) chấm điểm lai: đối chiếu độ phủ từ khóa có dấu hoặc không dấu (`strip_vietnamese_accents`), kiểm tra cặp từ chuyên ngành (`domain_bg_matches`, đã loại bỏ các cụm khung câu hỏi vô nghĩa trong `GENERIC_FRAMING_BIGRAMS` như `"định nghĩa"`, `"công thức"`, `"vai trò"`). Chunk nào đạt điều kiện grounding được hiệu chuẩn vào dải `[0.55, 0.97]`, còn câu lạc đề bị nén xuống rất thấp (`< 0.10`).
     - Chỉ giữ các chunk có `score >= cosine_threshold` (mặc định `0.50` từ `rag_configs`), sắp xếp giảm dần lấy `Top-K = 4`.
   - **Bước 4 — Chốt chặn Ảo giác & SSE Streaming:**
     - Nếu `chunks` rỗng (không đoạn nào qua ngưỡng `0.50`) → **dừng ngay trước khi gọi LLM**, trả về `INSUFFICIENT_INFO_MESSAGE` (*"Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này."*) với `has_insufficient_info = True`, `citations = []`.
     - Nếu có chunks → dựng prompt ép buộc chỉ dùng ngữ cảnh (`GroundedPromptBuilder`) → gọi LLM stream từng token qua SSE với 4 loại sự kiện: `event: start`, `event: token`, `event: done`, `event: error`.
   - **Bước 5 — Citation Mapping Engine (`_finalize_answer`, `generator.py:364-403`):**
     - Dùng Regex chuẩn hóa các kiểu LLM hay viết lộn xộn (`[Nguồn 1]` → `[1]`, `[1][1]` → `[1]`, `[1] 1.` → `[1]`).
     - Danh sách `citations` trả về được **ánh xạ cứng `1-indexed` trực tiếp từ metadata của các `RetrievedChunk` đã truy xuất** (`document_id`, `doc_name`, `page_number`, `snippet`, `similarity_score`) — LLM hoàn toàn không được phép tự bịa ra tên file hay số trang.
     - Cuối cùng mở một `write_db` ngắn hạn lưu đồng bộ cặp `user_msg` + `assistant_msg` vào bảng `chat_messages` và đẩy sự kiện `event: done`.
4. **Kết quả trả về hiển thị ra sao?**
   - Chữ chạy mượt từng token trên giao diện; các thẻ `[1]`, `[2]` thành nút bấm màu nổi bật; nếu câu lạc đề thì hiện khung cảnh báo màu vàng (Guardrail) thay vì khung lỗi mạng đỏ (tránh nhầm lẫn giữa lỗi kỹ thuật và từ chối ngoài phạm vi).
   - Bấm vào `[1]` → `CitationDrawer.tsx` mở bên phải với 3 chế độ xem (`Cả hai`, `Toàn văn trang` có tô sáng `<mark>` đoạn trích qua `utils/highlightText.tsx`, `PDF gốc`), cho phép chuyển trang trước/sau, phóng to/thu nhỏ, toàn màn hình, hoặc đổi sang chế độ **Ảnh trang (PyMuPDF 150 DPI)** nếu trình duyệt chặn iframe PDF.

---

## 2.5. Tạo đề Quiz 20–30 câu, Chấm điểm & Lời khuyên ôn tập

1. **Người dùng bấm gì trên màn hình?**
   - Vào tab **Ôn tập Trắc nghiệm** (`QuizView.tsx` → `QuizSetupView.tsx`) → tick chọn tài liệu nguồn đã `INDEXED`, kéo chọn số lượng câu (**20–30 câu**), chọn độ khó (`Dễ`, `Trung bình`, `Khó`, `Hỗn hợp`) → bấm **Tạo đề kiểm tra**.
   - Vào màn hình làm bài (`QuizTakingView.tsx`) chọn đáp án A/B/C/D, bấm **Nộp bài** → xem màn hình kết quả & lộ trình ôn tập (`QuizResultView.tsx`).
2. **Dữ liệu đi qua những file / hàm nào?**
   - **Frontend:** `QuizView.tsx` + 4 view con trong `components/quiz/` (`QuizSetupView`, `QuizTakingView`, `QuizResultView`, `QuizHistoryView`) → `api.ts` (`quizApi.generatePracticeQuiz`, `getQuiz`, `submitQuiz`, `getAttemptDetail`).
   - **Backend:** `endpoints/quizzes.py` (`POST /quizzes/generate`, `GET /quizzes/{id}`, `POST /quizzes/{id}/submit`, `GET /quiz-attempts/{id}`) → `QuizService` (`services/quiz_service.py`) → `QuizGenerator` (`rag/quiz_generator.py`) → `StudyAdvisorService` (`services/study_advisor_service.py`).
3. **DB / AI xử lý gì bên dưới?**
   - **Lấy mẫu phân tầng đều khắp các trang (`stratified_sample_chunks`, `quiz_generator.py:64-113`):** Gom toàn bộ `DocumentChunk` của các file đã chọn theo từng cặp `(document_id, page_number)`, rồi lấy xoay vòng (round-robin) qua từng file và từng trang để đề thi trải đều toàn bộ giáo trình chứ không bị dồn cục ở trang 1–2.
   - **Sinh đề theo lô 10 câu chống vỡ JSON (`generate_questions_from_chunks`, `quiz_generator.py:504-640`):**
     - Chia nhỏ thành các batch tối đa `BATCH_SIZE = 10` câu (ví dụ 25 câu → 3 batch: `10 + 10 + 5`). Mỗi batch gửi kèm danh sách câu hỏi đã sinh của batch trước (`previous_questions`) để chống trùng ý, và chèn hướng dẫn **Thang Bloom** (`easy`: Nhận biết, `medium`: Thông hiểu, `hard`: Vận dụng/Phân tích, `mixed`: 30% Dễ – 40% Trung bình – 30% Khó).
     - Đầu ra LLM đi qua `parse_llm_quiz_response()` (tự bóc markdown ```` ```json ````, sửa dấu phẩy thừa, bỏ tiền tố `A. ` lặp) và kiểm định bằng Pydantic `GeneratedQuestionSchema` (bắt buộc đúng 4 phương án khác nhau, có `topic`, `source_document_id`, `source_page_number`). Nếu LLM trả thiếu câu hoặc đang ở chế độ offline/mock → tự bù bằng `_synthesize_grounded_question()` từ các sự kiện trích xuất thật trong chunk.
   - **Chống lộ đáp án & Chấm điểm Server-Side:** Khi gọi `GET /quizzes/{id}`, schema `QuizQuestionResponse` (`schemas/quiz.py`) **loại bỏ hoàn toàn** `correct_option`, `correct_option_index` và `explanation`. Khi sinh viên nộp bài (`QuizService.submit_attempt`, `quiz_service.py:366-514`), Backend tự đối chiếu đáp án trên DB, tính điểm thang 10 (`score_scale_10`), xếp loại (`>= 8.5`: Xuất sắc, `>= 7.0`: Khá, `>= 5.0`: Trung bình, `< 5.0`: Cần ôn tập kỹ), lưu vào `quiz_attempts` và từng câu vào `quiz_attempt_answers`.
   - **Cố vấn ôn tập (`StudyAdvisorService.generate_study_advice`, `study_advisor_service.py:74-266`):** Gom toàn bộ câu sai/bỏ trống theo `topic`, xếp hạng độ ưu tiên (`Cao` nếu sai `>= 2` câu hoặc tỷ lệ sai `>= 60%`), lấy chính xác tên file và tập số trang thật (`pages_detail`) từ bảng `quiz_questions`, tạo sẵn câu prompt gợi ý (`suggested_prompt`), rồi gọi LLM viết văn phong nhận xét khích lệ (có fallback tất định nếu offline).
4. **Kết quả trả về hiển thị ra sao?**
   - Màn hình kết quả hiển thị điểm số, số câu đúng/sai/bỏ trống, thẻ **Lộ trình ôn tập cá nhân hóa** liệt kê rõ chủ đề yếu + danh sách file & trang cần đọc lại, nút bấm mở thẳng **Citation Drawer** tới đúng trang PDF đó, và nút **"Hỏi trợ lý AI về phần này"** nhảy sang ChatView tự điền/gửi câu hỏi giải thích.

---

## 2.6. RAG Benchmark & Tùy chỉnh siêu tham số

1. **Người dùng bấm gì trên màn hình?**
   - **Admin** vào tab **Cấu hình RAG Engine** chỉnh thanh trượt `Cosine Threshold`, `Top-K`, `Chunk Size` rồi bấm **Lưu cấu hình**.
   - Vào tab **Đo lường RAG Benchmark** (`BenchmarkView.tsx`), chọn môn học ở Sidebar rồi bấm **Chạy Đánh Giá Trực Tiếp**.
2. **Dữ liệu đi qua những file / hàm nào?**
   - **Frontend:** `BenchmarkView.tsx` → `api.ts` (`adminApi.getRagConfig`, `adminApi.updateRagConfig`, `evaluationApi.runBenchmark`).
   - **Backend:** `endpoints/admin.py` (`GET/PUT /admin/rag-config`) → `RAGConfigService` (`services/rag_config_service.py`); `endpoints/evaluation.py` (`POST /evaluation/run`, khóa cứng `require_role("admin")`) → `BenchmarkEvaluator` (`rag/evaluator.py`).
3. **DB / Benchmark Engine xử lý gì bên dưới?**
   - **Single Source of Truth:** Cấu hình lưu ở dòng duy nhất `id = 1` trong bảng `rag_configs` (`models/rag_config.py`). Mỗi khi chat, upload hay chạy Benchmark, Backend đều đọc từ `RAGConfigService.get_config(db)`.
   - **Tự động chọn tập Ground-Truth & Chống chấm nhầm môn (`endpoints/evaluation.py:86-219`):**
     - Hệ thống có 3 bộ dữ liệu trong `backend/data/`: `ground_truth_eval.json` (**58 câu** `CMU-SE 450`: 43 câu kiến thức + 15 câu bẫy), `ground_truth_eval_se403.json` (**18 câu** `CMU-SE 403`: 12 + 6 bẫy), `ground_truth_eval_se433.json` (**18 câu** `CMU-SE 433`: 12 + 6 bẫy).
     - Trước khi chạy, hệ thống đối chiếu danh sách `expected_source_doc` với các file `INDEXED` hiện có của môn (hỗ trợ cả khớp mã **SHA-256** nếu giảng viên đổi tên file khi upload, ví dụ đổi thành `SE.pdf`). Nếu môn học không có tài liệu khớp với bộ Ground-Truth → trả ngay `dataset_compatible = False` kèm cảnh báo rõ ràng để tránh ra kết quả sai lệch `Citation = 0%`.
   - **Công thức tính các chỉ số thực tế trong `BenchmarkEvaluator.run_benchmark()` (`evaluator.py:121-379`):**
     - `Recall@K` (`dòng 213-229, 319`): Tỷ lệ % câu hỏi trả lời được mà `(expected_doc, expected_page)` xuất hiện trong `Top-K` chunks truy xuất về.
     - `Citation Accuracy` (`dòng 232-282, 320`): Tách bạch hoàn toàn với Recall! Dùng Regex `(?<!\w)\[([1-9]\d?)\]` bóc các thẻ `[n]` **thực sự xuất hiện trong văn bản câu trả lời**, ánh xạ ngược qua `citation_by_index` để kiểm tra xem câu trả lời có dẫn đúng `(expected_doc, expected_page)` và không bị từ chối oan hay không.
     - `Hallucination Rate` (`dòng 208, 321`): `hallucinations / total_questions * 100` — số câu bẫy không bị chặn (AI trả lời bừa thay vì từ chối) chia cho tổng số câu.
     - `Unanswerable Detection Rate` (`dòng 322`): % câu bẫy bị Guardrail chặn thành công (chia chi tiết thành 2 nhóm: `out_of_domain` ngoài miền và `near_domain` cận miền).
     - `False Refusal Rate` (`dòng 323`): % câu hỏi đúng phạm vi nhưng bị Guardrail từ chối oan.
     - `Guardrail Precision` & `Guardrail F1 Score` (`dòng 325-337`): Tính từ `TP = unanswerable_caught` và `FP = false_refusals`.
     - `Cosine Safety Margin` (`dòng 339-344`): `min_in_scope_similarity - max_trap_similarity` (khoảng cách an toàn giữa câu thật thấp điểm nhất và câu bẫy cao điểm nhất).
     - `Mean / Median / P95 Latency` (`dòng 346-348`): Đo thời gian truy xuất + sinh câu trả lời bằng `time.perf_counter()` trên từng câu, `P95` tính bằng `statistics.quantiles(latencies, n=20)[-1]` khi có `>= 20` câu.
4. **Kết quả trả về hiển thị ra sao?**
   - Dashboard Benchmark hiển thị 4 thẻ KPI chính, thanh phân bố điểm Cosine giữa nhóm câu thật vs câu bẫy, bảng chi tiết từng câu hỏi kèm bộ lọc (`Tất cả`, `Trong phạm vi`, `Câu bẫy`, `Ca lỗi/Lệch`) để Admin soi ngay câu nào bị trượt.

---

# PHẦN 3: CÁCH KÉO API & PHẦN MOCK / FALLBACK CỦA DỰ ÁN (BÓC TÁCH MINH BẠCH)

## 3.1. Cách Frontend kéo API từ Backend

### A. Cấu hình HTTP Client & Môi trường (`frontend/src/services/api.ts`)
- **Biến môi trường `VITE_API_URL`:**
  - Khi chạy **Local Dev** (`frontend/.env.example`): `VITE_API_URL=http://127.0.0.1:8000/api/v1` (trỏ thẳng vào Uvicorn cổng 8000).
  - Khi build chạy **Production qua Docker + Nginx** (`docker-compose.prod.yml:106`): truyền build arg `VITE_API_URL=/api/v1`. Lúc này trình duyệt gọi cùng domain (`https://smartstudydtu.online/api/v1/...`), Nginx nhận nhánh `location /api/` (`deploy/nginx/default.conf:35-51`) và reverse proxy nội bộ sang `http://backend:8000/api/` → không vướng CORS và bảo mật hơn.
- **Tự động gắn JWT Header (`api.ts:21-30`):** `apiClient.interceptors.request` đọc `smartstudy_access_token` từ `localStorage` và gắn `Authorization: Bearer <token>` vào mọi request Axios.
- **Tự động làm mới Token hết hạn — Single-Flight Refresh (`api.ts:32-74`):**
  - Khi bất kỳ API nào trả về `401 Unauthorized` (trừ chính `/auth/login` và `/auth/refresh`), Response Interceptor chặn lại, đánh dấu `originalRequest._retry = true`.
  - Dùng biến chia sẻ **`refreshPromise`** (kỹ thuật *single-flight*): nếu cùng lúc có 5 API gọi song song đều bị `401`, Frontend chỉ gửi **duy nhất 1 request** `POST /auth/refresh`, 4 request kia cùng chờ `refreshPromise` xong rồi gắn token mới và gọi lại. Nếu refresh cũng thất bại → xóa sạch `localStorage` và bắn sự kiện `window.dispatchEvent(new Event('auth-logout'))` để `AuthContext` đưa về màn hình đăng nhập.
- **Cách đọc luồng SSE Streaming + `AbortController` (`frontend/src/components/ChatView.tsx:273-478`):**
  - Frontend **không dùng `EventSource`** vì `EventSource` chỉ hỗ trợ `GET` và không gắn được header `Authorization: Bearer`.
  - Thay vào đó, `ChatView.tsx` dùng **`fetch()`** gửi `POST /chat-sessions/{id}/query/stream` kèm JWT và `signal: abortControllerRef.current.signal` (bấm nút **Dừng** sẽ gọi `abortControllerRef.current.abort()` để hủy kết nối mạng ngay lập tức).
  - Nếu `fetch` SSE gặp `401`, `ChatView.tsx:294-328` tự gọi `POST /auth/refresh` rồi thử lại `doStreamFetch(token)`.
  - Dữ liệu luồng được đọc bằng `response.body.getReader()` + `TextDecoder('utf-8')`, tích lũy vào biến `buffer` và tách khung theo `\r?\n\r?\n` để không bao giờ bị mất chữ khi gói tin TCP bị cắt giữa chừng.

### B. Bảng tóm tắt các nhóm API Endpoint chính (Prefix: `/api/v1`)

| Nhóm | Method | URL | Chức năng chính | Quyền truy cập |
| :--- | :---: | :--- | :--- | :--- |
| **Health** | `GET` | `/health` & `/api/v1/health` | Kiểm tra sống (DB, ChromaDB, Storage, RAGConfig) | Public |
| **Auth** | `POST` | `/auth/login`, `/auth/refresh` | Đăng nhập, làm mới JWT Access/Refresh Token | Public |
| **Auth** | `POST` | `/auth/register`, `/auth/register-student` | Đăng ký sinh viên (chặn role GV/Admin; kiểm MSSV DTU) | Public |
| **Auth** | `GET/PATCH` | `/auth/me`, `/users/me` | Xem & sửa 4 trường Profile whitelist (chống Mass Assignment) | Đã đăng nhập |
| **Auth** | `POST` | `/auth/change-password` | Đổi mật khẩu + tăng `token_version` + cấp token mới | Đã đăng nhập |
| **Courses** | `GET/POST` | `/courses/` | Liệt kê môn theo vai trò / Tạo môn & sinh mã 6 ký tự | GET: All / POST: GV, Admin |
| **Courses** | `POST` | `/courses/verify-code`, `/courses/enroll` | Kiểm tra mã 6 ký tự (Public) / Sinh viên ghi danh | Verify: Public / Enroll: SV |
| **Courses** | `PUT/DELETE` | `/courses/{id}`, `/{id}/regenerate-code` | Sửa môn, xóa đồng bộ môn, tạo lại mã ghi danh | GV chủ môn, Admin |
| **Courses** | `GET/DELETE` | `/courses/{id}/students`, `/{id}/students/{sid}` | Xem danh sách SV ghi danh / Xóa SV khỏi lớp | GV chủ môn, Admin |
| **Analytics** | `GET` | `/courses/{id}/analytics` | Thống kê phổ điểm, chủ đề yếu (lớp cho GV, cá nhân cho SV) | Đã ghi danh / Chủ môn / Admin |
| **Documents** | `POST` | `/courses/{id}/documents` (`/documents/upload`) | Upload PDF, validate 5 lớp, trích xuất & lập chỉ mục | GV chủ môn, Admin |
| **Documents** | `GET` | `/courses/{id}/documents`, `/documents/{id}` | Liệt kê tài liệu môn học & xem trạng thái index | Đã ghi danh / Chủ môn / Admin |
| **Documents** | `GET` | `/documents/{id}/pages/{p}`, `/file`, `/download`, `/pages/{p}/render` | Lấy toàn văn trang, stream PDF inline/tải về, render PNG 150 DPI | Đã ghi danh / Chủ môn / Admin |
| **Documents** | `POST/DELETE` | `/documents/{id}/reindex`, `/documents/{id}` | Lập chỉ mục lại / Xóa đồng bộ 3 nơi (DB + Chroma + Đĩa) | GV chủ môn, Admin |
| **RAG Chat** | `GET/POST/PATCH/DELETE` | `/courses/{id}/chat-sessions`, `/chat-sessions/{sid}` | Quản lý phiên hội thoại theo môn học | Đã ghi danh / Chủ phiên |
| **RAG Chat** | `GET/POST` | `/chat-sessions/{sid}/messages`, `/query`, `/query/stream` | Lịch sử tin nhắn, hỏi đáp RAG thường & **SSE Streaming** | Chủ phiên / Admin |
| **Quiz** | `POST` | `/quizzes/generate`, `/courses/{id}/quizzes/generate` | Sinh đề trắc nghiệm 20–30 câu theo batch + Bloom | Đã ghi danh / GV / Admin |
| **Quiz** | `GET/PUT/DELETE` | `/courses/{id}/quizzes`, `/quizzes/{qid}` | Danh sách đề, lấy đề (ẩn đáp án), sửa/xóa đề | Phân tách đề lớp vs đề tự ôn |
| **Quiz** | `POST/GET` | `/quizzes/{qid}/submit`, `/quiz-attempts/{aid}`, `/courses/{id}/quiz-attempts` | Nộp bài chấm điểm server-side + StudyAdvisor / Xem lại lịch sử | Chủ lượt làm / GV / Admin |
| **Admin** | `GET/POST/PUT/DELETE` | `/admin/users`, `/admin/users/{uid}/role\|status\|reset-password` | Quản lý user, tạo tài khoản GV, đổi role, khóa, reset pass | Chỉ `ADMIN` |
| **Admin/Eval** | `GET/PUT` | `/admin/rag-config` | Đọc & cập nhật siêu tham số RAG (`rag_configs`) | Chỉ `ADMIN` |
| **Admin/Eval** | `POST` | `/evaluation/run` | Chạy RAG Benchmark trên tập Ground-Truth | Chỉ `ADMIN` |

---

## 3.2. Cách Backend kéo API ra bên ngoài (External AI & Services)

Backend dùng thư viện **`httpx`** (`httpx.Client` đồng bộ có `timeout` rõ ràng, không cài SDK nặng của bên thứ ba) để gọi trực tiếp REST API của các nhà cung cấp AI, cấu hình qua `backend/app/config.py` và `backend/.env`:

1. **Tầng Embedding (`backend/app/rag/embedder.py` — `BaseEmbeddingService`):**
   - `EMBEDDING_PROVIDER="local"` (mặc định): Dùng **`LocalDeterministicEmbeddingService`** chạy hoàn toàn nội bộ bằng NumPy (384 chiều, 0 tốn tiền API, 0 độ trễ mạng).
   - `EMBEDDING_PROVIDER="openai"`: Dùng **`OpenAIEmbeddingService`** (`embedder.py:105-136`) gọi `POST https://api.openai.com/v1/embeddings` với model `text-embedding-3-small` (1536 chiều), chia batch `32` đoạn/request, `timeout = 30.0s`, gắn header `Authorization: Bearer <OPENAI_API_KEY>`. Nếu quên điền `OPENAI_API_KEY` thì tự fallback về `LocalDeterministicEmbeddingService`.
2. **Tầng LLM Generation (`backend/app/rag/generator.py` — `BaseLLMService`):**
   - `LLM_PROVIDER="gemini"`: Dùng **`GeminiLLMService`** (`generator.py:197-292`) gọi Google Gemini REST API:
     - Gọi thường: `POST https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent`
     - Gọi Stream SSE: `POST ...:streamGenerateContent?alt=sse`
     - Header `x-goog-api-key: <GEMINI_API_KEY>`, model mặc định trong `config.py:39` là `gemini-3.5-flash-lite` (đổi tự do qua `.env`), `temperature = 0.1` cho RAG Chat (hạn chế sáng tạo bừa), `maxOutputTokens = 1024` (riêng sinh Quiz tăng lên `4096` và `timeout = 60.0s`).
   - `LLM_PROVIDER="openai"`: Dùng **`OpenAILLMService`** (`generator.py:92-194`) gọi `POST https://api.openai.com/v1/chat/completions` (`model = gpt-4o-mini`, `temperature = 0.1`, `stream = True` khi SSE, `timeout = 45.0s`).
   - **Xử lý lỗi mạng / HTTP:** Trong RAG Chat, nếu API ngoài trả status `!= 200` hoặc lỗi mạng (`httpx.RequestError`) → ném `LLMServiceError` (`502`/`503`) và SSE phát `event: error` để Frontend hiện đúng khung lỗi kết nối (có nút **Thử lại**), **tuyệt đối không giả vờ hiện thông báo Guardrail**.
   - **Hàm trợ giúp `call_configured_llm()` (`generator.py:295-329`):** Dùng riêng cho Quiz Generator và StudyAdvisor — nếu đang chạy test (`TESTING=1`), chưa cấu hình key hoặc mạng chập chờn thì trả `None` thay vì làm sập API, để tầng trên tự kích hoạt chế độ dự phòng tất định.

---

## 3.3. Kiểm toán trung thực phần Mock / Fallback / Dữ liệu Seed trong Repo

Phần này giúp anh em **nắm lòng 100% sự thật** để không bao giờ bị bất ngờ khi Hội đồng hỏi *"Chỗ nào chạy thật, chỗ nào mock?"*:

### A. Các chức năng đã 100% chạy API thật (Zero-Mock)
Toàn bộ luồng nghiệp vụ chính từ Frontend → Backend → Database → ChromaDB → Ổ đĩa đều chạy thật 100%, không có bất kỳ dữ liệu giả nào ở Frontend:
- Đăng ký, đăng nhập JWT, Refresh Token, Profile, Đổi mật khẩu, RBAC 3 vai trò (`auth.py`, `users.py`, `admin.py`).
- CRUD Môn học, sinh mã ghi danh 6 ký tự, ghi danh, quản lý sinh viên, thống kê lớp học (`courses.py`, `analytics_service.py`).
- Upload PDF thật, kiểm tra magic bytes `%PDF-`, SHA-256, bóc tách PyMuPDF, chunking, lưu ChromaDB thật, xem trọn trang PDF gốc & render ảnh PNG 150 DPI, xóa đồng bộ 3 nơi (`documents.py`, `document_service.py`).
- Quản lý phiên chat, truy vấn ChromaDB thật, lọc `course_id` + `selected_document_ids`, chấm điểm `compute_grounded_similarity`, SSE Streaming thật, lưu lịch sử DB (`rag_chat.py`, `chat_service.py`).
- Lưu đề Quiz, chấm điểm Server-side, lưu `quiz_attempts` & `quiz_attempt_answers`, chạy Benchmark trên dữ liệu thật (`quizzes.py`, `evaluation.py`).

### B. Các chỗ có Cơ chế Dự phòng (Fallback / Local / Seed / Test Stub) — Nằm chính xác ở đâu?

| Thành phần | Vị trí chính xác trong Repo | Nó làm gì? | Mục đích tồn tại & Cách giải thích với Hội đồng |
| :--- | :--- | :--- | :--- |
| **1. Local Deterministic Embedding** | `backend/app/rag/embedder.py:51-102` (`LocalDeterministicEmbeddingService`) | Biến văn bản thành vector 384 chiều bằng MD5 unigram + SHA-256 char 3-gram + token bỏ dấu tiếng Việt `vi:`. Mặc định `EMBEDDING_PROVIDER="local"` (`config.py:40`). | Giúp truy vấn tiếng Việt có dấu & không dấu chạy cục bộ chỉ mất vài ms, 0 tốn phí API, không lệ thuộc mạng. Khi cần nâng cấp lên dense neural embedding chỉ cần đổi 1 dòng `.env`: `EMBEDDING_PROVIDER=openai` (đã viết sẵn `OpenAIEmbeddingService`). |
| **2. Grounded Mock LLM (Offline Synthesizer)** | `backend/app/rag/generator.py:36-89` (`GroundedMockLLMService`), kích hoạt khi `LLM_PROVIDER="mock"` (`config.py:41`) hoặc `TESTING=1`. | **Không phải hardcode câu trả lời!** Nó nhận các `RetrievedChunk` thật từ ChromaDB, chấm điểm chọn đoạn khớp nhất rồi trích nguyên văn 3 câu đầu kèm `[best_idx]`. | Dùng cho bộ test tự động CI/Pytest và làm chế độ **Offline Demo Fallback** nếu phòng bảo vệ mất mạng hoặc API Key hết quota — chứng minh hệ thống RAG vẫn tìm đúng nguồn và trích dẫn đúng mà không phụ thuộc hộp đen LLM ngoài. |
| **3. Quiz Deterministic Synthesis Fallback** | `backend/app/rag/quiz_generator.py:308-501` (`_extract_knowledge_facts`, `_synthesize_grounded_question`), gọi ở dòng `605-617`. | Khi LLM không gọi được (offline/mock) hoặc LLM trả thiếu vài câu trong batch 10 câu, hệ thống tự trích câu sự kiện từ chunk để tạo câu hỏi 4 đáp án A/B/C/D hợp lệ. | Đảm bảo cam kết "sinh đủ 20–30 câu không bao giờ bị lỗi JSON hay thiếu câu". Khi cấu hình `LLM_PROVIDER=gemini` hoặc `openai`, hệ thống ưu tiên dùng câu hỏi do LLM soạn trước. |
| **4. StudyAdvisor Deterministic Fallback** | `backend/app/services/study_advisor_service.py:181-258` | Các thống kê chủ đề yếu + tên file + số trang luôn tính 100% từ DB; chỉ phần lời khuyên văn phong gọi LLM (`_try_llm_enrichment`), nếu LLM lỗi thì dùng mẫu câu chuẩn sẵn. | Đảm bảo nộp bài Quiz xong sinh viên **luôn nhận được** lộ trình ôn tập chỉ đúng trang PDF ngay cả khi LLM timeout. |
| **5. Dữ liệu Seed Demo / Bảo vệ** | `backend/app/initial_data.py:113-195` (3 tài khoản mẫu + 1 môn khi `SEED_DEMO_USERS=true`), `backend/seed_full_demo.py`, và `backend/scripts/seed_defense_data.py` (15 users, 3 môn, 8 PDF thật nạp qua full pipeline, 14 phiên chat, 7 quiz, 36+ lượt làm bài). | Tạo sẵn môi trường học thuật phong phú (có phổ điểm 4 mức, lịch sử chat, tài liệu đã index) cho buổi demo. Trên Production mặc định `SEED_DEMO_USERS=false` và `AUTO_SEED_ON_EMPTY=false` (`docker-compose.prod.yml:65-66`). | Phục vụ demo trực quan trước Hội đồng mà không phải mất 15 phút ngồi gõ tay tạo 10 sinh viên và làm 36 bài thi. |
| **6. Mock / Stub trong bộ Test tự động** | `backend/tests/conftest.py` (SQLite `:memory:` + thư mục Chroma tạm), `backend/tests/test_benchmark_evaluation.py` (`StubRetriever`, `StubGenerator`), `frontend/src/components/*.test.tsx` (Vitest mock `api.ts`). | Cô lập unit test để không ghi bẩn DB thật và không đốt quota API khi chạy CI. | Thực hành chuẩn mực Kỹ thuật Phần mềm (Deterministic Unit & Integration Testing). |

### C. Bảng đối chiếu trung thực: Những điểm Tài liệu Báo cáo / Proposal ghi KHÁC với Code hiện tại

Anh em **nhất định phải đọc kỹ bảng này** để nếu thầy cô cầm bản Proposal hoặc Project Plan cũ hỏi vặn, mình giải thích mạch lạc ngay (đừng bao giờ cãi cố!):

| Hạng mục | Trong Proposal / Project Plan / Tài liệu cũ | Trong Mã nguồn thực tế hiện tại | Cách giải thích thuyết phục trước Hội đồng |
| :--- | :--- | :--- | :--- |
| **Frontend State & Styling** | Ghi dùng **Zustand**, **Tailwind CSS**, thư viện **Markdown / KaTeX** | `frontend/package.json` chỉ có `react`, `axios`, `lucide-react`. Dùng **React Context** (`AuthContext`, `ThemeContext`) + React hooks, **Custom CSS Design System** (`index.css`), và tự viết parser trích dẫn `renderGroundedContent()` trong `ChatView.tsx`. | Nhóm tối giản dependency để bundle nhẹ, dễ kiểm soát giao diện light/dark và tránh xung đột regex khi render badge trích dẫn `[1]`, `[2]` xen kẽ văn bản; nếu cần render công thức toán LaTeX phức tạp sẽ tích hợp `react-markdown` + `rehype-katex` ở phiên bản sau. |
| **Thư viện đọc PDF** | Project Plan ghi `pypdf` / `pdfplumber` | Dùng **`PyMuPDF` (`pymupdf` / `fitz`)** (`extractor.py`) | Chuyển sang `PyMuPDF` vì tốc độ nhanh hơn, giải mã font tiếng Việt Unicode CMap chuẩn hơn, và hỗ trợ sẵn `get_pixmap(dpi=150)` render ảnh trang PDF cho Citation Drawer. |
| **Giới hạn Upload PDF** | Project Plan ghi tối đa **50MB** | `config.py:47` đặt `MAX_UPLOAD_SIZE_MB = 25` MB (Nginx `client_max_body_size 30M`) | Siết xuống 25MB để bảo vệ RAM VPS (4GB) khi `PyMuPDF` mở file và xử lý đồng bộ, đủ cho hầu hết giáo trình đại học. |
| **Tham số RAG mặc định** | Tài liệu đầu kỳ ghi `chunk_size = 400`, ngưỡng Cosine `0.55` | `config.py:50-54` & `rag_config.py`: `chunk_size = 600`, `chunk_overlap = 100`, `cosine_threshold = 0.50` (còn `compute_grounded_similarity` hiệu chuẩn dải điểm chunk đạt chuẩn về `[0.55, 0.97]`). | Tinh chỉnh dựa trên thực nghiệm Sprint cuối: `600` ký tự giữ trọn vẹn đoạn giải thích học thuật không bị cắt cụt; cutoff `0.50` nằm giữa vùng an toàn (câu thật thấp nhất `0.704` vs câu bẫy cao nhất `0.057`). |
| **Số lượng câu Ground-Truth** | Kế hoạch ghi `25`, `55` hoặc `75` câu | Thực tế trong `backend/data/` có **94 câu** across 3 môn: `CMU-SE 450` (**58 câu**), `CMU-SE 403` (**18 câu**), `CMU-SE 433` (**18 câu**). | Nhóm đã mở rộng vượt mục tiêu ban đầu (từ 25 → 55 → 58 câu cho SE 450 và thêm 2 môn SE 403, SE 433 thành 94 câu) và bổ sung câu bẫy cận miền (`near_domain`). |
| **Xử lý Upload (Sync vs Async)** | Project Plan WBS 3.4 ghi `Celery / BackgroundTasks` | `document_service.py` xử lý **đồng bộ (synchronous)** trong HTTP request (có sẵn cột `status`: `UPLOADING → PROCESSING → INDEXED/FAILED`). | Bỏ qua Redis/Celery ở MVP để giảm phức tạp vận hành trên 1 VPS nhỏ và cho phản hồi tức thì khi demo. Schema DB đã sẵn sàng cột `status`, sau này tách sang Celery worker không cần sửa DB hay UI. |
| **Rate Limiting & Migrations** | Kế hoạch nhắc tới Alembic & chống spam API | Tạo bảng bằng `Base.metadata.create_all` + hàm tự thêm cột `_ensure_sqlite_columns()` (`initial_data.py`); chưa cài `slowapi` + `redis` Rate Limiter. | Thừa nhận thẳng thắn là giới hạn của đồ án 15 tuần; hiện đã chặn bằng JWT bắt buộc + giới hạn input Pydantic + Guardrail cắt trước LLM; sẽ bổ sung Alembic & SlowAPI ở giai đoạn Production mở rộng. |


---

# PHẦN 4: PHÂN CÔNG & PHẦN PHỤ TRÁCH CỦA TỪNG THÀNH VIÊN TRONG TÀI LIỆU

Dựa theo đối chiếu giữa kế hoạch nhóm **C1SE.60** (`Project_Plan_SmartStudy_AI_C1SE.60.md`) và mã nguồn thực tế trong repo, dưới đây là bản đồ trách nhiệm & "phao ôn tủ" riêng cho từng thành viên khi Hội đồng gọi đích danh lên hỏi.

> **Lưu ý chung cho cả 5 bạn:** Khi Hội đồng gọi tên ai, Thầy/Cô không chỉ kiểm tra xem bạn có biết thuyết trình không, mà đang kiểm tra **bạn có thực sự hiểu phần code mình phụ trách hay không**. Vì vậy hãy thuộc chính xác đường dẫn file dưới đây để mở thẳng trên IDE khi cần.

---

## 4.1. Lê Thanh Tâm — Nhóm trưởng / Scrum Master / Backend & AI Engineer
- **Phần phụ trách chính:** Thiết kế kiến trúc tổng thể hệ thống, điều phối Scrum/Backlog và trực tiếp xây dựng **toàn bộ RAG Pipeline cốt lõi**: trích xuất PDF giữ trang, chia chunk, embedding tiếng Việt, lọc Vector theo môn/tài liệu, SSE Streaming, Anti-Hallucination Guardrail, Citation Mapping Engine, Quiz Generator, StudyAdvisor và bộ đo Benchmark.
- **Các file cốt lõi cần nắm lòng:**
  - `backend/app/rag/`: `extractor.py`, `chunker.py`, `embedder.py`, `vector_store.py`, `retriever.py`, `prompt_builder.py`, `generator.py`, `quiz_generator.py`, `evaluator.py`.
  - `backend/app/services/`: `chat_service.py`, `document_service.py`, `study_advisor_service.py`, `rag_config_service.py`.
  - `backend/app/api/v1/endpoints/`: `rag_chat.py`, `evaluation.py`.
- **Nếu Thầy/Cô gọi tên Tâm lên hỏi, sẽ hỏi xoay quanh file nào & ý chính cần trả lời?**
  - **Hỏi về chống ảo giác & lọc Vector (`retriever.py`, `vector_store.py`):** Giải thích cách ép `where={"$and": [{"course_id": ...}, {"document_id": {"$in": ...}}]}` ở ChromaDB, cách `compute_grounded_similarity` lọc bỏ `GENERIC_FRAMING_BIGRAMS` và ngắt ngay tại ngưỡng `cosine_threshold = 0.50` trước khi gọi LLM.
  - **Hỏi về Citation Mapping Engine (`generator.py` — `_finalize_answer`):** Giải thích LLM chỉ sinh thẻ số `[1]`, `[2]`, còn toàn bộ `document_id`, `document_name`, `page_number`, `snippet` đều được Backend ánh xạ cứng 1-indexed từ `RetrievedChunk` → LLM không thể bịa số trang.
  - **Hỏi về SSE Streaming (`chat_service.py` — `stream_query_rag`):** Nhấn mạnh chi tiết kỹ thuật ăn điểm: đóng DB session (`db.close()`) **trước** vòng lặp stream LLM để không giữ chết connection pool, rồi mới mở `write_db` lưu lịch sử ở cuối luồng.
  - **Hỏi về Benchmark (`evaluator.py`):** Giải thích sự tách bạch giữa `Recall@4` (top-K retrieval) và `Citation Accuracy` (inline `[n]` thực tế trong câu trả lời), phân tích 3 ca lệch `Q04`, `Q14`, `Q15` do *Multi-Document Aliasing* trên `CMU-SE 450`.

---

## 4.2. Lê Văn Nghĩa — Backend Developer / Database & DevOps Engineer
- **Phần phụ trách chính:** Thiết kế lược đồ Cơ sở dữ liệu quan hệ 13 bảng (`SQLAlchemy` / `PostgreSQL` / `SQLite`), quản lý phiên hội thoại (`chat_sessions`, `chat_messages`), các REST API CRUD cốt lõi (Auth, Users, Courses, Enrollments, Quizzes, Analytics), bảo mật JWT/RBAC và hạ tầng triển khai Docker Compose + Nginx + Script đồng bộ dữ liệu.
- **Các file cốt lõi cần nắm lòng:**
  - `backend/app/models/`: toàn bộ 7 file định nghĩa 13 bảng (`role.py`, `user.py`, `course.py`, `document.py`, `chat.py`, `quiz.py`, `rag_config.py`).
  - `backend/app/core/`: `security.py`, `rbac.py`; `backend/app/database.py`; `backend/app/initial_data.py`.
  - `backend/app/services/`: `auth_service.py`, `user_service.py`, `course_service.py`, `quiz_service.py`, `analytics_service.py`.
  - `docker-compose.prod.yml`, `backend/Dockerfile`, `backend/docker-entrypoint.sh`, `deploy/nginx/default.conf`, `deploy/nginx/https.conf`, `backend/scripts/check_data_consistency.py`.
- **Nếu Thầy/Cô gọi tên Nghĩa lên hỏi, sẽ hỏi xoay quanh file nào & ý chính cần trả lời?**
  - **Hỏi về Database Schema & Quan hệ khóa ngoại (`models/*.py`):** Nắm chắc 13 bảng, cách dùng `cascade="all, delete-orphan"` từ `Course` → `enrollments`/`documents`/`chat_sessions`/`quizzes`, `UniqueConstraint("course_id", "user_id")` chống ghi danh trùng, và vì sao lưu cả `QuizAttempt.user_answers` (JSON) lẫn bảng chuẩn hóa `quiz_attempt_answers` (để `AnalyticsService` gom thống kê chủ đề yếu nhanh).
  - **Hỏi về Bảo mật JWT & RBAC (`security.py`, `rbac.py`, `user_service.py`):** Giải thích cơ chế `token_version` (`tv`) thu hồi JWT tức thì khi đổi/reset mật khẩu, giới hạn `72 byte` của `bcrypt` (12 rounds), và chống Mass Assignment bằng `UserProfileUpdate` (`extra="ignore"`).
  - **Hỏi về triển khai Production & Concurrency (`docker-compose.prod.yml`, `docker-entrypoint.sh`, `deploy/nginx/*.conf`):** Giải thích 4 container có `mem_limit` tổng ~2.81GB vừa khít VPS 4GB, tách `chromadb` sang HTTP Server riêng để tránh file lock, `WORKERS=1` guard khi dùng SQLite/embedded, và tắt `proxy_buffering off` trên Nginx để SSE không bị gom cục.
  - **Hỏi về đồng bộ 3 lớp lưu trữ (`document_service.py`, `check_data_consistency.py`):** Trình bày thứ tự xóa DB trước → ChromaDB → ổ đĩa, và công cụ `check_data_consistency.py --fix` kiểm toán dọn rác mồ côi.

---

## 4.3. Lê Thị Diễm Trinh — Frontend Developer & UI/UX Designer
- **Phần phụ trách chính:** Thiết kế tổng thể giao diện & Design System (Light/Dark mode, responsive mobile/desktop), xây dựng không gian làm việc kiểu NotebookLM 3 cột (`NotebookWorkspace`), giao diện Chatbot (`ChatView`), thanh điều hướng phân quyền 3 vai trò & lịch sử chat (`Sidebar`), và khung trượt xem căn cứ tài liệu gốc (`CitationDrawer`).
- **Các file cốt lõi cần nắm lòng:**
  - `frontend/src/index.css`, `frontend/src/styles/landing.css`, `frontend/src/context/ThemeContext.tsx`.
  - `frontend/src/components/`: `Sidebar.tsx`, `NotebookWorkspace.tsx`, `SourcesPanel.tsx`, `ChatView.tsx`, `CitationDrawer.tsx`, `LandingView.tsx`, `Header.tsx`, `UnifiedRAGApp.tsx`.
- **Nếu Thầy/Cô gọi tên Trinh lên hỏi, sẽ hỏi xoay quanh file nào & ý chính cần trả lời?**
  - **Hỏi về khóa giao diện 3 vai trò (`Sidebar.tsx`, `UnifiedRAGApp.tsx`):** Giải thích cách `Sidebar` khóa cứng 2 tab vai trò không thuộc `user.role` (icon `Lock` + `aria-disabled` + Toast cảnh báo) và `UnifiedRAGApp.tsx` dùng `ALLOWED_MODULES_BY_ROLE` + `PATH_TO_ROUTE` chặn luôn trường hợp gõ trực tiếp URL trái phép.
  - **Hỏi về Citation Drawer & Xem trọn trang PDF (`CitationDrawer.tsx`):** Giải thích 3 chế độ xem (`Cả hai` / `Toàn văn trang` / `PDF gốc`), cách tải PDF qua Blob URL (`#page=X`) để gắn được JWT header, và chế độ dự phòng **Ảnh trang PyMuPDF (150 DPI)** khi trình duyệt chặn iframe PDF, kèm `URL.revokeObjectURL()` tránh rò rỉ bộ nhớ trình duyệt.
  - **Hỏi về thiết kế UI/UX & Responsive (`index.css`, `Sidebar.tsx`):** Giải thích hệ thống CSS Variables cho Light/Dark mode (tự chủ hoàn toàn bằng Custom CSS không phụ thuộc Tailwind), cách xử lý Mobile Sidebar drawer tự đóng khi chọn tab hoặc resize màn hình `> 960px`, và tách biệt rõ khung màu vàng (Guardrail từ chối ngoài phạm vi) với khung màu đỏ (lỗi mạng/API).

---

## 4.4. Lê Thị Thanh Nguyệt — Frontend Developer & QA Tester
- **Phần phụ trách chính:** Quản lý trạng thái phía Frontend (Auth, Course, Session, Chat), luồng giao tiếp HTTP/Axios & Refresh Token, giải mã luồng **SSE Streaming** phía React, các luồng modal nghiệp vụ (Đăng nhập, Đăng ký, Ghi danh, Hồ sơ, Quiz), và tham gia kiểm thử tự động + hoàn thiện tài liệu.
- **Các file cốt lõi cần nắm lòng:**
  - `frontend/src/services/api.ts`, `frontend/src/context/AuthContext.tsx`.
  - `frontend/src/components/ChatView.tsx` (phần SSE `handleSendMessage`, `processSseFrame`, `AbortController`, `skipNextFetchSessionIdRef`).
  - `frontend/src/components/`: `AuthModal.tsx`, `RegisterModal.tsx`, `EnrollModal.tsx`, `ProfileModal.tsx`, `QuizView.tsx`.
  - `frontend/src/services/api.test.ts`, `frontend/src/components/ChatView.test.tsx`, `AuthModal.test.tsx`.
- **Nếu Thầy/Cô gọi tên Nguyệt lên hỏi, sẽ hỏi xoay quanh file nào & ý chính cần trả lời?**
  - **Hỏi về Quản lý trạng thái (Lưu ý cực kỳ quan trọng để không bị "hớ"!):** Nếu thầy cô đọc báo cáo thấy ghi *"Zustand"* rồi hỏi mở code Zustand đâu, Nguyệt trả lời thẳng thắn và tự tin: *"Ban đầu thiết kế dự kiến dùng Zustand, nhưng khi triển khai thực tế trên React 19, nhóm thấy phạm vi global state chủ yếu chỉ có Auth và Theme, nên dùng thẳng **React Context (`AuthContext.tsx`, `ThemeContext.tsx`)** kết hợp custom DOM events (`auth-updated`, `auth-logout`) và React hooks cục bộ trong `UnifiedRAGApp.tsx`/`ChatView.tsx` để giảm dependency ngoài và tránh re-render thừa."*
  - **Hỏi về giải mã SSE Streaming phía React (`ChatView.tsx:273-478`):** Giải thích vì sao không dùng `EventSource` (không gửi được `POST` body và header `Authorization`), cách dùng `fetch` + `response.body.getReader()` + `TextDecoder('utf-8')` + biến `buffer` tách khung `\r?\n\r?\n` để không vỡ gói tin TCP, cách bấm **Dừng** gọi `AbortController.abort()`, và cách xử lý `401` tự refresh token ngay trong luồng SSE.
  - **Hỏi về Single-Flight Refresh Token (`api.ts:32-74`):** Giải thích biến `refreshPromise` giúp khi nhiều API gọi đồng thời đều gặp `401`, Frontend chỉ gọi `/auth/refresh` đúng 1 lần duy nhất thay vì spam nhiều lần.
  - **Hỏi về lỗi đã từng gặp khi test thật (`ChatView.tsx:129, 141-144`):** Kể lại bug mất câu hỏi đầu tiên khi tạo phiên chat mới và cách đặt cờ `skipNextFetchSessionIdRef` để không ghi đè luồng đang stream.

---

## 4.5. Kiều Minh Thư — Frontend Developer & QA Tester
- **Phần phụ trách chính:** Xử lý hiển thị nội dung câu trả lời có trích dẫn & tô sáng đoạn căn cứ (`renderGroundedContent`, `highlightText`), giao diện quản trị & phân tích (`DocumentsView`, `AdminUsersView`, `AnalyticsView`, `BenchmarkView`), xây dựng bộ kịch bản kiểm thử tự động (Unit/Integration/UI/Edge-case), câu hỏi bẫy (`OOD` & `near_domain`) và kiểm thử QA độ trễ / tải.
- **Các file cốt lõi cần nắm lòng:**
  - `frontend/src/components/ChatView.tsx` (`renderGroundedContent`, dòng `518-620`), `frontend/src/utils/highlightText.tsx`.
  - `frontend/src/components/`: `DocumentsView.tsx`, `BenchmarkView.tsx`, `AnalyticsView.tsx`, `AdminUsersView.tsx`.
  - Bộ test Frontend: 13 file `frontend/src/**/*.test.ts(x)` (**77 test cases pass**), tiêu biểu `AuditFixes.test.tsx`, `BugFixesAndUX.test.tsx`, `MobileResponsive.test.tsx`, `AccountUploadBenchmark.test.tsx`, `highlightText.test.tsx`.
  - Bộ test Backend & Ground-Truth: `backend/data/ground_truth_eval*.json` (94 câu), `backend/tests/test_benchmark_evaluation.py`, `test_audit_upload_and_quiz_20_30.py`, `scripts/preflight_check.py`.
- **Nếu Thầy/Cô gọi tên Thư lên hỏi, sẽ hỏi xoay quanh file nào & ý chính cần trả lời?**
  - **Hỏi về Render câu trả lời, Markdown & Công thức toán (Lưu ý cực kỳ quan trọng!):** Nếu thầy cô hỏi *"KaTeX / react-markdown nằm ở đâu?"*, Thư trả lời trung thực: *"Ở bản hiện tại trong `package.json`, nhóm chưa cài thư viện Markdown/KaTeX bên ngoài vì ưu tiên viết bộ parser trích dẫn tùy biến `renderGroundedContent()` trong `ChatView.tsx` (chuẩn hóa `[Nguồn 1]`, `[1][1]` → nút bấm `[1]`, tách đoạn `pre-wrap`) kết hợp `highlightText.tsx` tô sáng `<mark>` đoạn trích nguyên văn. Nếu mở rộng sang các môn Toán/Vật lý nhiều công thức LaTeX phức tạp, nhóm sẽ tích hợp `react-markdown` + `remark-math` + `rehype-katex` vào đúng hàm `renderGroundedContent()` này."*
  - **Hỏi về thiết kế bộ câu hỏi bẫy & QA (`ground_truth_eval*.json`, `test_benchmark_evaluation.py`):** Giải thích 2 loại câu hỏi bẫy nhóm đã thiết kế: **Out-of-Domain (`OOD`)** (hỏi ngoài ngành như giá vàng, nấu ăn) và **Near-Domain** (hỏi đúng thuật ngữ CNPM nhưng không có trong slide môn học đó), cùng test biên đẩy `cosine_threshold = 0.99` kiểm tra `False Refusal Rate`.
  - **Hỏi về quy trình QA & Số liệu test hiện tại:** Báo cáo chính xác kết quả kiểm thử đã chạy xác thực: **81 Backend Pytest cases** (17 file) + **77 Frontend Vitest cases** (13 file) = **158 test cases pass 100%**, `tsc -b && vite build` 0 lỗi, `oxlint` 0 cảnh báo, cộng thêm script E2E `scripts/preflight_check.py` quét toàn bộ hành trình từ Health → Login 3 roles → Benchmark → Upload → Ask in-scope → Ask trap → Delete.

---

# PHẦN 5: NGÂN HÀNG CÂU HỎI PHẢN BIỆN "SOI SÂU" CỦA HỘI ĐỒNG (18 CÂU) & CÂU TRẢ LỜI CHI TIẾT

Hội đồng Thạc sĩ/Tiến sĩ rất thích đặt câu hỏi kiểu **đối chiếu chéo giữa tài liệu giấy và mã nguồn thực tế**. Dưới đây là **18 câu hỏi sắc bén nhất** chia đúng 4 nhóm, bám 100% vào codebase SmartStudy AI.

---

## NHÓM 1: KIẾN TRÚC, CƠ SỞ DỮ LIỆU & ĐỘ NHẤT QUÁN GIỮA TÀI LIỆU VÀ CODE (5 CÂU)

### Câu 1.1: Trong Project Plan / Backlog nhóm liệt kê dùng Zustand, Tailwind CSS, KaTeX, pypdf/pdfplumber và Celery/Redis, nhưng mở `package.json` và `requirements.txt` ra thì không có. Tại sao tài liệu và code lại vênh nhau?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra xem nhóm có thực sự tự code không, có nắm lịch sử thay đổi kỹ thuật (Architecture Decision Records) và có trung thực trước Hội đồng không.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, cảm ơn Thầy/Cô đã đối chiếu rất kỹ ạ. Những công nghệ đó là bản đề xuất ban đầu ở giai đoạn lập Proposal / Project Plan đầu kỳ. Trong quá trình hiện thực thực tế qua 8 Sprint, nhóm đã có 4 điều chỉnh có chủ đích dựa trên bài toán thực tế:*
   > *Thứ nhất, ở Backend nhóm đổi từ `pypdf/pdfplumber` sang **`PyMuPDF` (`fitz`)** vì giải mã font tiếng Việt nhanh và chuẩn hơn, đồng thời có sẵn hàm render ảnh trang PNG 150 DPI cho Citation Drawer.*
   > *Thứ hai, nhóm giữ ingestion chạy đồng bộ thay vì dựng thêm Redis/Celery để giảm gánh nặng RAM trên 1 VPS 4GB, nhưng vẫn thiết kế sẵn cột trạng thái `UPLOADING → PROCESSING → INDEXED/FAILED` để sau này tách worker không cần sửa DB.*
   > *Thứ ba, ở Frontend nhóm lược bỏ Zustand và Tailwind để giữ `package.json` gọn nhẹ (chỉ dùng React 19 Context + Custom CSS Design System hỗ trợ Light/Dark mode), và tự viết `renderGroundedContent` để kiểm soát chặt nút bấm trích dẫn `[1]`, `[2]`.*
   > *Nhóm xin nhận thiếu sót là chưa cập nhật đồng bộ lại một số dòng trong tài liệu kế hoạch cũ, và xin cam kết mọi thông số kỹ thuật trong bản báo cáo nghiệm thu cuối đều bám đúng mã nguồn đang chạy hôm nay ạ."*
3. **File code mở lên chứng minh:**
   - `frontend/package.json` (dòng `13-18`), `backend/requirements.txt`, `backend/app/rag/extractor.py` (`import pymupdf`).

---

### Câu 1.2: Tại sao hệ thống phải tách dữ liệu làm 3 nơi (PostgreSQL, ChromaDB và ổ đĩa `uploads/`)? Nếu đang upload mà SQL lỗi giữa chừng, hoặc xóa tài liệu mà ChromaDB bị rớt mạng thì xử lý lệch dữ liệu ra sao?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra tư duy kỹ sư phần mềm về **tính nhất quán dữ liệu phân tán** (Distributed Consistency) khi không có giao dịch ACID chung giữa SQL, VectorDB và File System.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, nhóm tách 3 nơi vì mỗi nơi giải quyết một bài toán lưu trữ khác nhau: **PostgreSQL** đảm bảo toàn vẹn khóa ngoại ACID cho người dùng, môn học, ghi danh, quiz và lịch sử chat; **ChromaDB** đánh chỉ mục đồ thị HNSW để tìm kiếm láng giềng gần nhất theo Cosine Similarity trong vài mili-giây; còn ổ đĩa **`uploads/`** giữ file PDF nhị phân gốc để phục vụ xem PDF Range và render ảnh trang 150 DPI.*
   > *Vì không có distributed transaction chung, nhóm xử lý chống lệch dữ liệu bằng 3 cơ chế:*
   > *(1) **Khi Upload (`_run_ingestion_pipeline`)**: tính trước toàn bộ vector embeddings trong bộ nhớ → upsert lên ChromaDB → mở savepoint `db.begin_nested()` lưu bảng `document_chunks` và đặt `status = INDEXED`. Nếu bước SQL gặp lỗi sau khi đã đẩy ChromaDB (`vectors_upserted = True`), khối `except` lập tức chạy **giao dịch bù trừ (compensating rollback)** gọi `delete_by_document()` xóa vector vừa đẩy và chuyển trạng thái file sang `FAILED`.*
   > *(2) **Khi Xóa (`delete_document` / `delete_course`)**: commit xóa trên DB trước để người dùng/API không bao giờ thấy bản ghi ma, sau đó mới xóa vector trên ChromaDB và xóa file trên đĩa.*
   > *(3) **Hậu kiểm định kỳ**: nhóm viết riêng script `scripts/check_data_consistency.py --fix` để quét chéo cả 3 lớp, tự động phát hiện và dọn sạch file mồ côi hoặc vector mồ côi nếu sự cố mất điện/rớt mạng xảy ra đúng thời điểm xóa."*
3. **File code mở lên chứng minh:**
   - `backend/app/services/document_service.py` (`_run_ingestion_pipeline` dòng `134-210`; `delete_document` dòng `504-529`).
   - `backend/scripts/check_data_consistency.py` (`audit_and_repair`, dòng `50-120`).

---

### Câu 1.3: Trong bảng `quiz_attempts`, tại sao vừa lưu cột `user_answers` dạng JSON lại vừa tạo thêm bảng con `quiz_attempt_answers`? Có bị dư thừa dữ liệu (denormalization) không?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra xem nhóm có thực sự hiểu thiết kế CSDL (13 bảng trong `models/`) hay thiết kế tùy tiện dẫn đến dư thừa dữ liệu.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, đây là chủ đích thiết kế tiến hóa qua các Sprint để vừa đảm bảo tương thích ngược (backward compatibility) vừa tối ưu truy vấn phân tích ạ. Ban đầu ở Sprint 6 sơ khai, `QuizAttempt` chỉ lưu danh sách đáp án trong cột JSON `user_answers`. Tuy nhiên, khi làm module **Báo cáo môn học (`AnalyticsService`)** để gom nhóm các chủ đề sinh viên cả lớp hay sai nhất (`top_weak_topics`), việc bung cột JSON ra để `JOIN` với `quiz_questions` vừa chậm vừa khó viết truy vấn chuẩn SQL.*
   > *Vì vậy nhóm chuẩn hóa tách thêm bảng **`quiz_attempt_answers`** có khóa ngoại trực tiếp `attempt_id` và `question_id` cùng cờ boolean `is_correct` để `AnalyticsService` truy vấn cực nhanh. Còn cột JSON `user_answers` vẫn giữ làm bản chụp nguyên trạng lúc nộp bài và làm phương án fallback cho các dữ liệu lượt làm bài cũ (trong `QuizService.get_attempt_detail`)."*
3. **File code mở lên chứng minh:**
   - `backend/app/models/quiz.py` (`QuizAttempt` dòng `57-79`, `QuizAttemptAnswer` dòng `82-94`).
   - `backend/app/services/analytics_service.py` (dòng `101-127`), `backend/app/services/quiz_service.py` (dòng `546-557`).

---

### Câu 1.4: Làm sao đảm bảo sinh viên lớp A không bao giờ đọc trộm slide hoặc chat chéo sang dữ liệu của lớp B, kể cả khi bạn đó dùng Postman tự sửa `course_id` hoặc `selected_document_ids`?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra tư duy bảo mật **Multi-tenant Isolation / IDOR (Insecure Direct Object Reference)** ở tầng Backend (vì ẩn nút ở Frontend không phải là bảo mật).
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, nhóm không bao giờ tin tưởng kiểm tra ở Frontend mà khóa chặt **4 lớp độc lập ở Backend**:*
   > *- **Lớp 1 (Xác thực & Chặn thu hồi):** Mọi request phải qua `get_current_active_user` kiểm tra chữ ký JWT, `is_active` và đối chiếu `token_version` trong DB.*
   > *- **Lớp 2 (Kiểm tra ghi danh môn học):** Mọi service (`DocumentService`, `ChatService`, `QuizService`, `AnalyticsService`) đều gọi `CourseService.get_course_by_id()`, bắt buộc sinh viên phải có bản ghi trong bảng `course_enrollments` cho đúng `course_id` đó, nếu không trả ngay `403 Forbidden`.*
   > *- **Lớp 3 (Lọc giao tài liệu nguồn):** Trong `ChatService._resolve_valid_doc_ids()`, nếu kẻ tấn công truyền `selected_document_ids = [99]` (file thuộc môn khác), Backend truy vấn SQL lọc giao `Document.course_id == course_id AND Document.status == INDEXED`, tự động loại bỏ ID ngoại lai.*
   > *- **Lớp 4 (Cách ly tầng VectorDB):** Mọi truy vấn sang ChromaDB đều ép điều kiện metadata cứng `where={"$and": [{"course_id": course_id}, {"document_id": {"$in": doc_ids}}]}` nên vector môn khác không bao giờ lọt vào tập ứng viên."*
3. **File code mở lên chứng minh:**
   - `backend/app/services/course_service.py` (`get_course_by_id`, dòng `124-144`).
   - `backend/app/services/chat_service.py` (`_resolve_valid_doc_ids`, dòng `29-59`).
   - `backend/app/rag/vector_store.py` (`query`, dòng `84-110`).

---

### Câu 1.5: Tại sao bảng `users` lại có thêm cột `token_version`? JWT vốn sinh ra để stateless (không cần hỏi DB), thêm cột này có đi ngược lại bản chất JWT không?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra sự hiểu biết sâu về đánh đổi (trade-off) giữa **Stateless JWT** và yêu cầu **bảo mật thu hồi phiên tức thì (Immediate Revocation)**.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, đúng là JWT thuần túy là stateless, nhưng điểm yếu kinh điển của nó là khi người dùng vừa đổi mật khẩu hoặc bị Admin khóa tài khoản, Access Token cũ vẫn còn hạn (tới 60 phút) và kẻ trộm token vẫn tiếp tục gọi API được.*
   > *Trong hệ thống của nhóm, do `get_current_user` đằng nào cũng cần truy vấn nhẹ 1 dòng `User` theo khóa chính `id` để lấy `role` hiện tại (đề phòng Admin vừa hạ quyền của user) và `is_active`, nên việc so sánh thêm số nguyên `tv == user.token_version` gần như **không tốn thêm truy vấn DB nào**, nhưng giải quyết triệt để bài toán thu hồi toàn bộ phiên cũ ngay lập tức mà không cần dựng thêm Redis Token Blacklist."*
3. **File code mở lên chứng minh:**
   - `backend/app/core/security.py` (claim `"tv"`, dòng `49, 71`).
   - `backend/app/core/rbac.py` (`get_current_user`, dòng `30, 36-38`).
   - `backend/app/services/auth_service.py` (`change_password`, dòng `238`).

---

## NHÓM 2: AI, KIỂM SOÁT ẢO GIÁC & ĐỘ TIN CẬY CỦA TRÍCH DẪN (5 CÂU)

### Câu 2.1: Khi chạy thực tế, Citation Mapping Engine kiểm tra tính hợp lệ của trích dẫn dựa trên tiêu chí nào — chỉ khớp số thứ tự `[1]` do LLM sinh ra hay có kiểm tra độ tương đồng ngữ nghĩa với nội dung câu trả lời?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra xem nhóm có phân biệt rõ giữa **Metadata Citation Grounding** (đảm bảo nguồn trích dẫn có thật) và **Claim-level Faithfulness / NLI** (đảm bảo LLM không diễn giải sai ý đoạn trích) hay không.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, em xin trả lời trung thực đúng theo thiết kế trong mã nguồn ạ. Ở runtime (`_finalize_answer` trong `generator.py`), Citation Mapping Engine thực hiện **Metadata Mapping chặt chẽ**: chuẩn hóa mọi biến thể `[Nguồn 1]`, `[1][1]` thành `[1]`, và ánh xạ 1-indexed trực tiếp sang metadata thật (`document_id`, `doc_name`, `page_number`, `snippet`) của `Top-K` chunks mà ChromaDB đã trả về — nhờ vậy LLM tuyệt đối không thể bịa ra tên file hay số trang không tồn tại.*
   > *Còn ở tầng kiểm định Benchmark (`evaluator.py`), hệ thống dùng Regex bóc đúng các thẻ `[n]` **thực sự xuất hiện trong câu trả lời** rồi đối chiếu ngược xem nguồn `[n]` đó có khớp `(expected_doc, expected_page)` trong Ground-Truth không.*
   > *Nhóm xin thẳng thắn thừa nhận giới hạn hiện tại: hệ thống **chưa chạy thêm một mô hình NLI (Natural Language Inference)** ở hậu kỳ để kiểm tra từng mệnh đề nhỏ xem LLM có suy diễn quá lời so với đoạn snippet hay không. Thay vào đó, nhóm kiểm soát bằng `temperature = 0.1`, System Prompt cấm suy diễn ngoài context, và cho phép sinh viên bấm thẳng vào `[1]` mở trọn trang PDF gốc tự đối chứng trong 1 giây."*
3. **File code mở lên chứng minh:**
   - `backend/app/rag/generator.py` (`_finalize_answer`, dòng `364-403`).
   - `backend/app/rag/evaluator.py` (dòng `231-282`).

---

### Câu 2.2: Tại sao trên tập Benchmark `CMU-SE 450` (58 câu), `Recall@4` đạt `100%` nhưng `Citation Accuracy` lại là `93.02%` (lệch nhau), trong khi ở phiên bản cũ hai chỉ số này từng bằng nhau?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra tính trung thực khoa học trong đánh giá RAG (không gian lận gộp chung 2 công thức) và khả năng phân tích lỗi thực nghiệm (Error Analysis).
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, ở phiên bản đầu tiên, đúng là hai chỉ số này từng bị bằng nhau vì `Citation Accuracy` lúc đó chỉ kiểm tra danh sách `citations` đính kèm theo chunk thay vì kiểm tra văn bản câu trả lời. Sau khi nhận góp ý của Mentor, nhóm đã sửa lại `evaluator.py` để **tách bạch hoàn toàn hai thước đo**:*
   > *- **`Recall@4`** đo tầng Truy xuất (Retriever): kiểm tra tài liệu & trang đúng có nằm trong **Top-4 chunks** lấy từ ChromaDB không → trên `CMU-SE 450` đạt **`43/43 = 100%`**.*
   > *- **`Citation Accuracy`** đo tầng Sinh câu trả lời (Generator): kiểm tra thẻ inline `[n]` **thực sự được gắn trong câu trả lời** có trỏ đúng tài liệu & trang kỳ vọng không → trên `CMU-SE 450` đạt **`40/43 = 93.02%`**.*
   > *3 câu bị lệch là **`Q04`, `Q14`, `Q15`** do hiện tượng **Multi-Document Aliasing**: trong môn `CMU-SE 450` có 3 file PDF cùng giải thích về kiến trúc SmartStudy AI (bcrypt, ChromaDB, thông điệp từ chối). File kỳ vọng vẫn được truy xuất nằm ở hạng `#2` hoặc `#3` (nên Recall vẫn Pass), nhưng file bổ trợ khác trong cùng môn đạt điểm khớp nhỉnh hơn ở hạng `#1` nên câu trả lời gắn `[1]` vào file kia. Hướng nâng cấp tiếp theo là thêm tầng Cross-Encoder Reranker hoặc hỗ trợ đa nhãn tài liệu đúng trong Ground-Truth."*
3. **File code mở lên chứng minh:**
   - `backend/app/rag/evaluator.py` (dòng `213-282`).
   - `backend/tests/test_benchmark_evaluation.py` (test kiểm chứng tách bạch `Recall` vs `Citation` bằng `StubRetriever`/`StubGenerator`, dòng `73-165`).

---

### Câu 2.3: Tại sao nhóm chọn ngưỡng Cosine mặc định là `0.50` (và hiệu chuẩn dải `[0.55, 0.97]`)? Với câu hỏi tổng hợp nhiều chương hoặc câu hỏi tiếng Việt không dấu thì hệ thống có bị từ chối oan không?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra xem ngưỡng lọc là con số cảm tính hay có cơ sở thực nghiệm, và nhóm có thấy giới hạn với câu hỏi đa ý (multi-hop) hay không.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, ngưỡng `0.50` không phải con số đặt bừa mà được chốt từ kết quả phân bố điểm trên 94 câu Ground-Truth: nhóm câu hỏi đúng phạm vi có điểm thấp nhất (`min_in_scope`) là **`0.704`** (trung bình `0.8974`), còn nhóm câu bẫy (kể cả bẫy cận miền `near_domain`) cao nhất (`max_trap`) chỉ đạt **`0.057`** — tạo ra biên an toàn `Cosine Safety Margin = +0.647`. Nhờ đó ngưỡng `0.50` nằm gọn giữa vùng an toàn, đạt **`0%` từ chối oan (`False Refusal Rate = 0%`)** và chặn **`100%` câu bẫy**.*
   > *Với câu hỏi **tiếng Việt không dấu**, `LocalDeterministicEmbeddingService` và `compute_grounded_similarity` đều chạy hàm `strip_vietnamese_accents` (gập dấu `NFKD` + đổi `đ/Đ -> d`), tự động nhận diện câu hỏi không dấu (`is_unaccented_query`) để so khớp trên không gian bỏ dấu nên không bị rớt điểm.*
   > *Còn với **câu hỏi tổng hợp nhiều chương**, hiện tại hệ thống over-fetch `min(40, max(k*6, 24))` ứng viên rồi chọn `Top-K = 4` chunks tốt nhất từ nhiều trang/file khác nhau. Tuy nhiên nhóm nhìn nhận thẳng thắn: nếu một câu hỏi tổng hợp cần ghép thông tin từ 6–8 trang rời rạc thì `Top-K = 4` vẫn có thể thiếu ý — để giải quyết triệt để sẽ cần thêm kỹ thuật **Multi-Query Decomposition** (tách câu hỏi lớn thành nhiều câu hỏi con) ở phiên bản sau."*
3. **File code mở lên chứng minh:**
   - `backend/app/rag/retriever.py` (`compute_grounded_similarity`, `GENERIC_FRAMING_BIGRAMS`, `retrieve_diagnostics`, dòng `28-164`).
   - `backend/app/rag/embedder.py` (`strip_vietnamese_accents`, dòng `12-22`).

---

### Câu 2.4: Tại sao mặc định nhóm dùng `LocalDeterministicEmbeddingService` (băm từ + 3-gram) thay vì dùng luôn OpenAI/Gemini Embedding? Nếu sinh viên hỏi bằng từ đồng nghĩa hoàn toàn khác từ khóa trong slide thì sao?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra sự hiểu biết bản chất giữa Lexical/Hashing Embedding (nhanh, miễn phí, nhưng yếu ở đồng nghĩa sâu) với Dense Neural Embedding (hiểu ngữ nghĩa sâu nhưng tốn phí/độ trễ).
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, đây là điểm đánh đổi kỹ thuật nhóm cân nhắc rất kỹ giữa **chi phí – tốc độ – độ ổn định** của đồ án sinh viên. `LocalDeterministicEmbeddingService` giúp hệ thống chạy 100% cục bộ không tốn tiền API, tốc độ truy vấn chỉ mất vài mili-giây và cực kỳ chính xác với thuật ngữ chuyên ngành CNPM (như `RBAC`, `Scrum`, `CMMI`, `ISO 9000`, `Cosine`) kể cả khi gõ không dấu.*
   > *Tuy nhiên, nhóm hiểu rất rõ điểm yếu của nó: nếu sinh viên hỏi bằng **từ đồng nghĩa hoàn toàn không trùng mặt chữ hay 3-gram** nào với slide (ví dụ slide viết 'bảo mật dữ liệu', sinh viên hỏi 'chống lộ thông tin'), embedding cục bộ sẽ cho điểm thấp hơn Dense Neural Embedding. Chính vì vậy, nhóm đã thiết kế sẵn lớp trừu tượng **`BaseEmbeddingService`** và cài đặt hoàn chỉnh **`OpenAIEmbeddingService`** (`text-embedding-3-small`, 1536 chiều) — khi triển khai thực tế có ngân sách API, chỉ cần đổi đúng 1 dòng cấu hình `EMBEDDING_PROVIDER=openai` trong `.env` và bấm Re-index là chuyển sang Dense Embedding ngay lập tức."*
3. **File code mở lên chứng minh:**
   - `backend/app/rag/embedder.py` (`BaseEmbeddingService`, `LocalDeterministicEmbeddingService`, `OpenAIEmbeddingService`, dòng `25-149`).

---

### Câu 2.5: Khi chạy chế độ `LLM_PROVIDER=mock` so với `LLM_PROVIDER=gemini` hoặc `openai`, kết quả chất lượng RAG khác nhau ở điểm nào?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra xem nhóm có phân biệt rõ vai trò của tầng Retrieval (chạy thật) và tầng Generation (tổng hợp ngôn ngữ) hay không.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, dù chạy ở chế độ `mock`, `gemini` hay `openai`, toàn bộ tầng **Retrieval, lọc `course_id`/`selected_document_ids`, tính điểm `compute_grounded_similarity` và Guardrail chặn câu bẫy đều chạy giống hệt nhau 100%**.*
   > *Điểm khác biệt duy nhất nằm ở bước cuối (Generation): ở chế độ `mock` (`GroundedMockLLMService`), hệ thống trích xuất nguyên văn 3 câu đầu của đoạn chunk điểm cao nhất kèm `[best_idx]` — nên độ trung thực trích dẫn rất cao nhưng câu văn khô cứng, không biết tóm tắt hay so sánh linh hoạt nhiều đoạn. Khi bật `LLM_PROVIDER=gemini` (`gemini-3.5-flash-lite`) hoặc `openai` (`gpt-4o-mini`), LLM sẽ tổng hợp tự nhiên từ cả `Top-4` chunks, giải thích dễ hiểu bằng tiếng Việt học thuật và gắn thẻ `[1]`, `[2]` xen kẽ, tuy nhiên độ trễ tăng từ ~30ms lên khoảng 1–3 giây do gọi mạng sang Cloud API."*
3. **File code mở lên chứng minh:**
   - `backend/app/rag/generator.py` (`GroundedMockLLMService`, `OpenAILLMService`, `GeminiLLMService`, `_resolve_llm_service`, dòng `36-362`).

---

## NHÓM 3: TÀI NGUYÊN HỆ THỐNG, KIẾN TRÚC TRIỂN KHAI VPS & HIỆU NĂNG (P95 LATENCY) (4 CÂU)

### Câu 3.1: Khi chạy chung PostgreSQL, ChromaDB, FastAPI, PyMuPDF và Nginx trên cùng một máy chủ VPS 4GB RAM, nhóm kiểm soát bộ nhớ RAM và chống tràn bộ nhớ (OOM) thế nào khi nhiều người mở xem/render ảnh PDF?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra tư duy vận hành hệ thống thực tế (Production Readiness & Resource Budgeting), đặc biệt với thư viện C-binding nặng RAM như `PyMuPDF` và `ChromaDB`.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, trong `docker-compose.prod.yml`, nhóm đã cấu hình cứng `mem_limit` cho từng container để không container nào được phép nuốt sạch RAM làm treo VPS: **`postgres` 512MB**, **`chromadb` 896MB**, **`backend` 1280MB** và **`frontend` (Nginx) 192MB** — tổng mức trần là **2.81GB**, luôn chừa hơn 1GB cho hệ điều hành Linux trên VPS 4GB.*
   > *Đối với `PyMuPDF`, nhóm áp dụng 4 biện pháp tiết kiệm RAM: (1) Mọi thao tác mở file đều bọc trong `with pymupdf.open(...) as doc:` để giải phóng bộ nhớ C ngay khi thoát hàm; (2) Giới hạn file upload tối đa `25MB` và đọc từng khúc 64KB; (3) Endpoint render ảnh PNG kẹp cứng DPI trong `[72, 250]` (mặc định `150` DPI) và bật header `Cache-Control: private, max-age=300` để trình duyệt cache lại không gọi render lặp; (4) Ở `CitationDrawer.tsx`, ảnh PNG chỉ được gọi **lazy-load** khi người dùng chủ động bấm sang chế độ 'Ảnh trang (PyMuPDF)', mặc định dùng trình xem PDF native của trình duyệt."*
3. **File code mở lên chứng minh:**
   - `docker-compose.prod.yml` (`mem_limit`, dòng `23, 44, 95, 118`).
   - `backend/app/rag/extractor.py` (`with pymupdf.open`, `safe_dpi`, dòng `61, 99, 125-134`).
   - `frontend/src/components/CitationDrawer.tsx` (lazy-fetch PNG chỉ khi `viewerMode === 'image'`, dòng `135-169`).

---

### Câu 3.2: Tại sao chạy nhiều `--workers` với SQLite hoặc ChromaDB nhúng (embedded) dễ bị xung đột khóa file (file lock)? Nhóm xử lý vấn đề này ở Production như thế nào?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra kiến thức hệ điều hành & concurrency — lỗi kinh điển khi sinh viên đem `uvicorn --workers 4` chạy với SQLite/ChromaDB local dẫn đến `database is locked` hoặc hỏng index HNSW.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, vì SQLite và ChromaDB ở chế độ `PersistentClient` đều ghi trực tiếp xuống file trên ổ đĩa cục bộ, nếu chạy nhiều process Gunicorn worker cùng ghi một lúc sẽ xảy ra tranh chấp file lock và thậm chí làm hỏng chỉ mục HNSW của ChromaDB.*
   > *Nhóm giải quyết triệt để bằng 2 lớp:*
   > *- Ở **Production (`docker-compose.prod.yml`)**, nhóm không dùng SQLite hay ChromaDB nhúng mà tách hẳn thành 2 container dịch vụ độc lập qua mạng nội bộ: **PostgreSQL 16** (hỗ trợ đa kết nối song song) và **ChromaDB 1.5.9 HTTP Server** (`CHROMA_HOST=chromadb`, kết nối bằng `chromadb.HttpClient` trong `vector_store.py`).*
   > *- Trong **`backend/docker-entrypoint.sh`**, nhóm viết sẵn chốt bảo vệ tự động: nếu phát hiện `DATABASE_URL` là `sqlite*` hoặc `CHROMA_HOST` bị bỏ trống (chế độ embedded), script tự ép cứng **`WORKERS=1`** bất kể biến `WEB_CONCURRENCY` đặt bao nhiêu, đảm bảo tuyệt đối không bao giờ xảy ra file-lock corruption."*
3. **File code mở lên chứng minh:**
   - `backend/docker-entrypoint.sh` (dòng `17-33`).
   - `backend/app/rag/vector_store.py` (`HttpClient` vs `PersistentClient`, dòng `15-26`).
   - `backend/app/database.py` (SQLite `WAL` + `busy_timeout=5000`, dòng `16-23`).

---

### Câu 3.3: Thời gian phản hồi thực tế (P95 latency) cho Vector Retrieval, End-to-End LLM Chat và sinh Quiz 20–30 câu có thực sự đạt mục tiêu `<= 4 giây` như Project Plan đề ra không?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra tính trung thực khi báo cáo hiệu năng — phân biệt rạch ròi giữa độ trễ tìm kiếm cục bộ, độ trễ gọi LLM Chat, và thời gian sinh đề thi dài 20–30 câu.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, em xin tách rõ 3 con số thực tế để báo cáo trung thực nhất:*
   > *1. **Vector Retrieval + Hybrid Reranker + Guardrail (phần thuật toán cục bộ):** Chạy rất nhanh, P95 latency chỉ khoảng **`20–59 ms`** trên bộ 94 câu Benchmark (vượt xa mục tiêu 4 giây).*
   > *2. **End-to-End RAG Chat với Cloud LLM (`Gemini` / `OpenAI`):** Thời gian hoàn thành cả câu trả lời dài thường rơi vào **`1.5 – 3.5 giây`** (đạt mục tiêu `<= 4 giây`). Đặc biệt nhờ **SSE Streaming** (cộng cấu hình Nginx `proxy_buffering off`), **Time-To-First-Token (TTFT)** — thời điểm sinh viên thấy chữ đầu tiên hiện ra — chỉ mất dưới **`1 giây`**.*
   > *3. **Sinh đề Quiz 20–30 câu bằng Cloud LLM:** Em xin nói thẳng là tác vụ này **không thể xong trong 4 giây** vì phải chia làm 2–3 batch (mỗi batch 10 câu JSON dài) gọi tuần tự sang LLM để truyền `previous_questions` chống trùng lặp, nên mất khoảng **`10 – 25 giây`** (ở chế độ offline fallback thì dưới `0.5 giây`). Mục tiêu `<= 4 giây` trong Project Plan là dành cho **Hỏi đáp RAG Chat**, còn với Quiz nhóm đã thiết kế thanh tiến trình từng giai đoạn trên UI và nâng timeout Nginx/Gunicorn lên `300s` để người dùng chờ mượt mà."*
3. **File code mở lên chứng minh:**
   - `backend/app/rag/evaluator.py` (đo `mean`/`median`/`p95_latency_ms`, dòng `168-178, 346-348`).
   - `deploy/nginx/default.conf` (`proxy_buffering off`, `proxy_read_timeout 300s`, dòng `44-50`).
   - `backend/app/rag/quiz_generator.py` (`BATCH_SIZE = 10`, `timeout = 60.0`, dòng `21, 197, 528-620`).

---

### Câu 3.4: Tại sao khi đưa lên Nginx Reverse Proxy, nhiều hệ thống SSE bị "đơ" chờ AI sinh hết cả đoạn rồi mới hiện một cục? Nhóm đã cấu hình gì để SSE chạy mượt từng chữ?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra kinh nghiệm DevOps thực chiến với Reverse Proxy và giao thức HTTP streaming.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, mặc định Nginx bật `proxy_buffering on` để gom response từ Backend vào RAM/disk thành cục lớn rồi mới đẩy về trình duyệt — điều này phá hỏng hoàn toàn SSE Streaming. Để từng token chạy mượt theo thời gian thực, nhóm cấu hình đồng bộ ở cả 2 đầu:*
   > *- Ở **FastAPI (`rag_chat.py`)**: trả về `StreamingResponse` với `media_type="text/event-stream"` kèm 3 header chuẩn `Cache-Control: no-cache`, `Connection: keep-alive` và **`X-Accel-Buffering: no`**.*
   > *- Ở **Nginx (`deploy/nginx/default.conf` & `https.conf`)**: trong block `location /api/`, nhóm cấu hình `proxy_http_version 1.1`, `proxy_set_header Connection ""`, **`proxy_buffering off`**, **`proxy_cache off`**, **`proxy_request_buffering off`**, `chunked_transfer_encoding on` và `proxy_read_timeout 300s`."*
3. **File code mở lên chứng minh:**
   - `backend/app/api/v1/endpoints/rag_chat.py` (dòng `134-142`).
   - `deploy/nginx/default.conf` (dòng `35-51`) & `deploy/nginx/https.conf` (dòng `58-74`).

---

## NHÓM 4: CHẤT LƯỢNG, KIỂM THỬ & TRUY VẾT NGUYÊN NHÂN GỐC RỄ (ROOT CAUSE ANALYSIS) (4 CÂU)

### Câu 4.1: Trong quá trình phát triển và chạy Benchmark, nhóm từng gặp lỗi `Citation = 0%` khi bấm chạy đánh giá ở môn học khác (hoặc file đổi tên). Nguyên nhân gốc rễ là gì và nhóm đã sửa thế nào?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra năng lực điều tra lỗi thực tế (Root Cause Analysis) và cách thiết kế phần mềm phòng thủ trước dữ liệu sai phạm vi.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, lúc mới làm Benchmark, hệ thống chỉ có 1 file `ground_truth_eval.json` của môn `CMU-SE 450`. Khi Admin chuyển sang môn khác (hoặc giảng viên upload lại file chuẩn nhưng đổi tên thành `SE.pdf`), hệ thống vẫn cố lấy bộ đề `CMU-SE 450` ra chấm → tên file không khớp nên `Citation Accuracy` tụt xuống `0%` gây hiểu nhầm nghiêm trọng.*
   > *Nhóm đã sửa triệt để ở 3 tầng trong `endpoints/evaluation.py`:*
   > *(1) Tự động định tuyến bộ Ground-Truth tương ứng theo mã môn (`CMU-SE 450`, `CMU-SE 403`, `CMU-SE 433`).*
   > *(2) Bổ sung cơ chế **khớp mã băm SHA-256** (`_compute_file_sha256` & `doc_alias_map`): dù giảng viên đổi tên file gốc thành `SE.pdf`, hệ thống thấy trùng SHA-256 với file chuẩn sẽ tự ánh xạ để chấm đúng Citation.*
   > *(3) Nếu môn học chưa có bộ Ground-Truth phù hợp hoặc chưa có file `INDEXED`, API trả `dataset_compatible = False` kèm thông báo cảnh báo rõ ràng thay vì chạy bừa ra `0%`."*
3. **File code mở lên chứng minh:**
   - `backend/app/api/v1/endpoints/evaluation.py` (`auto_course_datasets`, SHA-256 aliasing và compatibility check, dòng `86-219`).

---

### Câu 4.2: Khi test thực tế với tài liệu PDF bị lỗi hoặc mạng chập chờn, nhóm từng gặp tình trạng tài liệu bị kẹt mãi ở trạng thái `UPLOADING`/`PROCESSING`, hoặc lỗi mạng API nhưng khung chat lại hiện nhầm thông báo Guardrail. Nhóm đã xử lý ra sao?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra cách xử lý ngoại lệ (Exception Handling & State Machine Integrity) ở cả Backend lẫn Frontend.
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, đây đúng là 2 lỗi thực tế rất khó chịu mà nhóm đã gặp và vá triệt để:*
   > *- **Lỗi kẹt trạng thái Upload:** Trước đây khi gặp PDF ảnh scan không có chữ hoặc lỗi DB giữa chừng, exception văng ra làm SQLAlchemy session rơi vào trạng thái invalidated khiến dòng `documents` bị kẹt vĩnh viễn ở `PROCESSING`. Nhóm viết riêng hàm **`DocumentService._mark_document_failed()`** luôn gọi `db.rollback()` nếu cần rồi cập nhật dứt khoát `status = FAILED` kèm `error_message` cụ thể (ví dụ: 'File PDF không có lớp văn bản...'), đồng thời cho phép giảng viên bấm nút thử lại hoặc upload lại đè lên bản `FAILED` đó.*
   > *- **Lỗi mạng bị hiện nhầm khung Guardrail:** Trong `ChatView.tsx`, nhóm tách rạch ròi 2 cờ boolean trên mỗi tin nhắn: **`isOutOfScope`** (chỉ bật khi Backend trả `event: done` với `has_insufficient_info = True` → hiện khung vàng Guardrail) và **`isError`** (bật khi HTTP lỗi, `event: error` từ `LLMServiceError`, hoặc đứt kết nối mạng → hiện khung đỏ báo lỗi kỹ thuật kèm nút **Thử lại** với `failedQuery`). Nhờ đó người dùng không bao giờ hiểu nhầm lỗi mạng là 'tài liệu không có thông tin'."*
3. **File code mở lên chứng minh:**
   - `backend/app/services/document_service.py` (`_mark_document_failed`, dòng `80-99`, `190-210`).
   - `frontend/src/components/ChatView.tsx` (`isError` vs `isOutOfScope`, dòng `76-87`, `330-358`, `400-498`).

---

### Câu 4.3: Tính đến hôm nay, bộ kiểm thử tự động (`pytest` và `vitest`) của nhóm có tổng cộng bao nhiêu test case, bao phủ những mảng nào và kết quả chạy lại (re-test) đạt bao nhiêu?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra kỷ luật kiểm thử thực sự (không nói số ảo) và khả năng duy trì chất lượng sau mỗi lần sửa lỗi (Regression Testing).
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, toàn bộ hệ thống hiện có **158 test cases tự động**, đã chạy xác thực trực tiếp trên repository đạt **100% PASS (0 lỗi)**:*
   > *- **Backend (`pytest`):** **81/81 tests PASS** trên 17 file test trong `backend/tests/`, dùng SQLite `:memory:` và thư mục ChromaDB/uploads tạm (`conftest.py`) để mỗi test case chạy độc lập hoàn toàn. Bao phủ đầy đủ: Auth/JWT/token_version, RBAC 3 vai trò, Profile Mass Assignment, Enrollment 6 ký tự, PDF upload/magic bytes/NFKC/xóa 3 lớp, RAG Pipeline & SSE Streaming, Quiz 20–30 câu & StudyAdvisor, và Benchmark Evaluator (gồm cả test biên `threshold = 0.99`).*
   > *- **Frontend (`vitest`):** **77/77 tests PASS** trên 13 file test trong `frontend/src/`, kiểm thử từ Axios Refresh Token interceptor (`api.test.ts`), SSE ChatView, CitationDrawer, highlightText, Sidebar khóa 3 vai trò, cho đến Responsive Mobile.*
   > *- **End-to-End Smoke Test:** Có thêm script `scripts/preflight_check.py` chạy kiểm thử trực tiếp trên server thật qua HTTP cho toàn bộ hành trình của 3 vai trò."*
3. **File code mở lên chứng minh:**
   - `backend/tests/` (17 file, chạy `pytest -q` → `81 passed`).
   - `frontend/src/**/*.test.ts(x)` (13 file, chạy `npm test` → `77 passed`).
   - `scripts/preflight_check.py`.

---

### Câu 4.4: Nhóm đã mở rộng bộ Ground-Truth từ 25 lên bao nhiêu câu rồi? Nếu có thêm 3 tháng phát triển tiếp sau Capstone 1, 3 cải tiến ưu tiên nhất của nhóm là gì?

1. **Thầy/Cô đang muốn kiểm tra gì?**
   Kiểm tra mức độ hoàn thiện thực nghiệm hiện tại và tầm nhìn kỹ sư phần mềm (Roadmap nhận diện đúng nút cổ chai của chính hệ thống mình).
2. **Cách trả lời tự nhiên, thuyết phục:**
   > *"Thưa Thầy/Cô, bộ Ground-Truth hiện tại đã được nhóm mở rộng vượt xa mốc 25 câu ban đầu lên tổng cộng **94 câu hỏi** trải đều trên 3 môn học thật: **`CMU-SE 450` (58 câu: 43 kiến thức + 12 bẫy OOD + 3 bẫy cận miền `near_domain`)**, **`CMU-SE 403` (18 câu)** và **`CMU-SE 433` (18 câu)**.*
   > *Nếu có thêm 3 tháng để đưa sản phẩm lên quy mô toàn trường Đại học Duy Tân, 3 hạng mục ưu tiên hàng đầu của nhóm là:*
   > *1. **Nâng cấp tầng Retrieval & Verification:** Kết hợp Dense Neural Embedding (như `text-embedding-3-small` hoặc `bge-m3` hỗ trợ đa ngôn ngữ) + **Cross-Encoder Reranker** để giải quyết dứt điểm 3 ca lệch *Multi-Document Aliasing* (`Q04`, `Q14`, `Q15`), kèm **Multi-Query Decomposition** cho câu hỏi tổng hợp nhiều chương và kiểm chứng **Claim-level NLI**.*
   > *2. **Hỗ trợ PDF Scan & Bảng biểu phức tạp:** Tích hợp OCR (PaddleOCR / Tesseract) cho tài liệu ảnh scan và parser cấu trúc bảng (Docling) + render LaTeX/KaTeX cho các môn Khoa học Tự nhiên.*
   > *3. **Hạ tầng chịu tải lớn:** Tách Ingestion PDF sang **Celery + Redis** chạy bất đồng bộ, bổ sung **Rate Limiting (`SlowAPI` + Redis)** chống spam đốt quota API Key, và dùng **Alembic** quản lý database migration chính quy."*
3. **File code mở lên chứng minh:**
   - `backend/data/ground_truth_eval.json` (58 câu), `ground_truth_eval_se403.json` (18 câu), `ground_truth_eval_se433.json` (18 câu).
   - `backend/app/rag/embedder.py` (lớp trừu tượng `BaseEmbeddingService` đã sẵn sàng mở rộng).

---

*Tài liệu này được kiểm chứng trực tiếp trên mã nguồn thực tế của repository SmartStudy AI (Nhóm C1SE.60 — CMU-SE 450). Chúc cả nhóm bảo vệ tự tin, mạch lạc và đạt điểm xuất sắc!*
