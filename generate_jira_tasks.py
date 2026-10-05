import csv
import json

tasks_data = [
    # =========================================================================
    # SPRINT 3: Core System & Authentication (22/09/2026 - 05/10/2026) - 200h
    # =========================================================================
    {
        "Issue Key": "SS-301", "Issue Type": "Task", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Thiết kế ERD & dựng Database Schema PostgreSQL (Users, Roles, Permissions)",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "Database",
        "Assignee": "Le Van Nghia", "Priority": "High", "Estimate Hours": 20, "Story Points": 5,
        "Description": "Thiết kế mô hình quan hệ cơ sở dữ liệu (ERD) cho người dùng, phân quyền RBAC và viết script tạo bảng / migration PostgreSQL.",
        "Acceptance Criteria": "- Bảng `users` chứa id (UUID), email (unique), hashed_password, full_name, role_id, is_active, created_at.\n- Bảng `roles` gồm 3 vai trò cố định: 'STUDENT', 'LECTURER', 'ADMIN'.\n- Script migration chạy thành công không có lỗi trên PostgreSQL."
    },
    {
        "Issue Key": "SS-302", "Issue Type": "Task", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Cấu hình FastAPI Boilerplate, cấu trúc thư mục Clean Architecture & Alembic Migrations",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "Backend",
        "Assignee": "Le Thanh Tam", "Priority": "High", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Khởi tạo repo Backend FastAPI theo mô hình nhiều tầng (api, core, models, schemas, services, db), thiết lập Pydantic Settings đọc biến môi trường .env và Alembic để tự động hóa migration.",
        "Acceptance Criteria": "- Cấu trúc thư mục chuẩn FastAPI phân tách rõ ràng controllers/routes, services và repository.\n- Swagger UI hiển thị tại `/docs` và ReDoc tại `/redoc`.\n- Alembic `alembic upgrade head` thực thi mượt mà."
    },
    {
        "Issue Key": "SS-303", "Issue Type": "Story", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Phát triển REST API Đăng ký, Đăng nhập, Hashing Bcrypt & Cấp phát JWT Tokens",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "Backend",
        "Assignee": "Le Van Nghia", "Priority": "Highest", "Estimate Hours": 24, "Story Points": 8,
        "Description": "Xây dựng các endpoints: POST `/api/v1/auth/register`, POST `/api/v1/auth/login`, POST `/api/v1/auth/refresh`, GET `/api/v1/auth/me` sử dụng PyJWT và passlib/bcrypt.",
        "Acceptance Criteria": "- Mật khẩu người dùng được hash an toàn bằng bcrypt với salt rounds phù hợp.\n- Access Token thời hạn 30 phút, Refresh Token thời hạn 7 ngày.\n- Validation thông tin đầu vào chặt chẽ qua Pydantic schemas."
    },
    {
        "Issue Key": "SS-304", "Issue Type": "Task", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Xây dựng Middleware & Dependency RBAC bảo vệ các endpoints theo Role",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "Backend",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 16, "Story Points": 3,
        "Description": "Tạo FastAPI Dependencies `get_current_user` và `require_roles(['ADMIN', 'LECTURER'])` để kiểm tra quyền hạn của JWT token trước khi cho phép truy cập route.",
        "Acceptance Criteria": "- Trả về HTTP 401 Unauthorized khi token thiếu, hết hạn hoặc sai signature.\n- Trả về HTTP 403 Forbidden khi người dùng truy cập tài nguyên không đúng role.\n- Dễ dàng gắn dependency vào router bằng decorator."
    },
    {
        "Issue Key": "SS-305", "Issue Type": "Task", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Thiết kế UI/UX & Design System (Tailwind CSS, Font, Colors, Form controls)",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "Frontend",
        "Assignee": "Le Thi Diem Trinh", "Priority": "High", "Estimate Hours": 20, "Story Points": 5,
        "Description": "Thiết kế wireframe và mockup giao diện hoàn chỉnh trên Figma; cấu hình theme Tailwind CSS, bảng màu primary/neutral, typography và các component cơ sở (Button, Input, Modal, Badge).",
        "Acceptance Criteria": "- Bộ UI Kit nhất quán, hiện đại, tối ưu cho học tập.\n- Theme cấu hình đúng chuẩn trong `tailwind.config.js`.\n- Component có states đầy đủ: default, hover, active, disabled, error."
    },
    {
        "Issue Key": "SS-306", "Issue Type": "Story", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Lập trình Giao diện Đăng ký, Đăng nhập & Validation Form",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "Frontend",
        "Assignee": "Le Thi Diem Trinh", "Priority": "Highest", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Xây dựng trang Login và Register bằng React + Vite + TypeScript, sử dụng React Hook Form và Zod để validate format email, độ mạnh mật khẩu và hiển thị thông báo lỗi trực quan.",
        "Acceptance Criteria": "- Form chặn submit khi thông tin không hợp lệ, hiển thị tooltip lỗi rõ ràng.\n- Nhớ trạng thái đăng nhập và tự chuyển hướng sang Dashboard khi thành công.\n- Giao diện đáp ứng mượt mà trên cả desktop và mobile."
    },
    {
        "Issue Key": "SS-307", "Issue Type": "Task", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Tích hợp Client State Management (Zustand) & Axios Interceptors tự động refresh token",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "Frontend",
        "Assignee": "Le Thi Thanh Nguyet", "Priority": "High", "Estimate Hours": 16, "Story Points": 3,
        "Description": "Quản lý state Authentication qua Zustand; cấu hình Axios Client tự động đính kèm Bearer token vào header và bắt lỗi HTTP 401 để gọi refresh token.",
        "Acceptance Criteria": "- Lưu trữ access token và thông tin user an toàn trong state client.\n- Tự động gọi API refresh token ngầm khi access token hết hạn mà không làm gián đoạn trải nghiệm người dùng.\n- Chuyển hướng về `/login` nếu refresh token cũng hết hạn."
    },
    {
        "Issue Key": "SS-308", "Issue Type": "Story", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Xây dựng REST API Admin Dashboard: Quản lý người dùng và gán quyền Role",
        "Parent Epic": "PB02 - Admin User & Role Management", "Component": "Backend",
        "Assignee": "Le Van Nghia", "Priority": "Medium", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Phát triển các endpoints cho quản trị viên: GET `/api/v1/admin/users` (phân trang, search email), PUT `/api/v1/admin/users/{id}/role`, PUT `/api/v1/admin/users/{id}/status`.",
        "Acceptance Criteria": "- Endpoint bắt buộc quyền ADMIN qua RBAC dependency.\n- Cho phép lọc user theo vai trò và trạng thái hoạt động.\n- Ghi log hành động thay đổi trạng thái user vào hệ thống."
    },
    {
        "Issue Key": "SS-309", "Issue Type": "Story", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Lập trình Giao diện Quản trị viên (Admin Portal) quản lý Users và Role",
        "Parent Epic": "PB02 - Admin User & Role Management", "Component": "Frontend",
        "Assignee": "Kieu Minh Thu", "Priority": "Medium", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Xây dựng màn hình Admin Users Dashboard hiển thị danh sách dạng bảng, thanh tìm kiếm, bộ lọc role, switch kích hoạt/khóa tài khoản và dropdown chuyển đổi role.",
        "Acceptance Criteria": "- Bảng dữ liệu có phân trang mượt mà.\n- Modal xác nhận hiển thị trước khi đổi quyền hoặc khóa tài khoản.\n- Toast notification hiển thị thông báo thành công hoặc thất bại tương ứng."
    },
    {
        "Issue Key": "SS-310", "Issue Type": "Task", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Viết Unit Test & Integration Test cho Auth Service & RBAC Middleware",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "QA / Testing",
        "Assignee": "Le Thanh Tam", "Priority": "High", "Estimate Hours": 14, "Story Points": 3,
        "Description": "Sử dụng Pytest và HTTPX TestClient để viết bộ test tự động kiểm thử toàn diện các trường hợp đăng ký trùng email, sai mật khẩu, token giả mạo và phân quyền RBAC.",
        "Acceptance Criteria": "- Tối thiểu 15 unit/integration test cases cho module Auth.\n- Tỉ lệ pass test 100%.\n- Code coverage của Auth module đạt > 85%."
    },
    {
        "Issue Key": "SS-311", "Issue Type": "Task", "Sprint": "Sprint 3 (22/09 - 05/10/2026)",
        "Summary": "Thiết kế Test Cases & Kiểm thử chức năng Auth / RBAC trên giao diện Frontend",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "QA / Testing",
        "Assignee": "Le Thi Thanh Nguyet", "Priority": "High", "Estimate Hours": 14, "Story Points": 3,
        "Description": "Soạn thảo tài liệu Test Case chi tiết cho màn hình Auth và Admin User Management; thực hiện Manual QA và kiểm tra hành vi UI trên các trình duyệt.",
        "Acceptance Criteria": "- Bộ tài liệu Test Case hoàn chỉnh gồm Positive & Negative cases.\n- Báo cáo lỗi (Defect log) được tạo trên Jira nếu phát hiện bug giao diện.\n- Xác nhận luồng đăng nhập và chuyển hướng role hoạt động chuẩn xác."
    },

    # =========================================================================
    # SPRINT 4: Course & Document Management (06/10/2026 - 19/10/2026) - 200h
    # =========================================================================
    {
        "Issue Key": "SS-401", "Issue Type": "Task", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Mở rộng Database Schema PostgreSQL cho Course, Enrollment, Document",
        "Parent Epic": "PB03 - Course Creation & Management", "Component": "Database",
        "Assignee": "Le Van Nghia", "Priority": "High", "Estimate Hours": 14, "Story Points": 3,
        "Description": "Thiết kế và chạy migration cho các bảng: `courses`, `course_enrollments`, `documents`, `document_chunks` liên kết foreign keys và đánh chỉ mục tối ưu.",
        "Acceptance Criteria": "- Khóa ngoại giữa `documents` và `courses` có ràng buộc toàn vẹn.\n- Bảng `documents` lưu trữ file_name, file_path, file_size, mime_type, status ('UPLOADED', 'INDEXING', 'READY', 'FAILED').\n- Migration chạy mượt mà bằng Alembic."
    },
    {
        "Issue Key": "SS-402", "Issue Type": "Story", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Phát triển REST API Quản lý Môn học (CRUD Course, sinh mã tham gia)",
        "Parent Epic": "PB03 - Course Creation & Management", "Component": "Backend",
        "Assignee": "Le Van Nghia", "Priority": "Highest", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Xây dựng các endpoints: POST `/api/v1/courses`, GET `/api/v1/courses`, GET `/api/v1/courses/{id}`, PUT `/api/v1/courses/{id}`, DELETE `/api/v1/courses/{id}` dành cho Giảng viên.",
        "Acceptance Criteria": "- Tự động sinh mã mời duy nhất (6 ký tự alphanumeric) khi tạo course.\n- Giảng viên chỉ có quyền chỉnh sửa/xóa môn học do chính mình tạo ra.\n- Trả về danh sách môn học kèm theo tổng số sinh viên và tài liệu."
    },
    {
        "Issue Key": "SS-403", "Issue Type": "Story", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Phát triển REST API Tham gia Môn học (Join course by code, sinh viên môn học)",
        "Parent Epic": "PB04 - Course Enrollment & Document Viewer", "Component": "Backend",
        "Assignee": "Le Van Nghia", "Priority": "High", "Estimate Hours": 16, "Story Points": 3,
        "Description": "Xây dựng endpoints: POST `/api/v1/courses/enroll` (sinh viên nhập mã code để ghi danh), GET `/api/v1/courses/{id}/students` (giảng viên xem danh sách sinh viên).",
        "Acceptance Criteria": "- Kiểm tra mã mời hợp lệ; trả về lỗi nếu mã sai hoặc sinh viên đã tham gia rồi.\n- Ghi nhận thời gian sinh viên tham gia (`enrolled_at`).\n- Sinh viên có thể xem danh sách các khóa học mình đã đăng ký."
    },
    {
        "Issue Key": "SS-404", "Issue Type": "Story", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Thiết kế UI Course Dashboard (Thẻ môn học, Modal tạo môn, Bộ lọc)",
        "Parent Epic": "PB03 - Course Creation & Management", "Component": "Frontend",
        "Assignee": "Le Thi Diem Trinh", "Priority": "High", "Estimate Hours": 20, "Story Points": 5,
        "Description": "Thiết kế và code giao diện Dashboard hiển thị danh sách môn học dạng lưới (Grid cards), có thanh tìm kiếm môn học, nút tạo môn học mới (cho GV) và nút tham gia môn (cho SV).",
        "Acceptance Criteria": "- Thẻ môn học hiển thị tiêu đề, tên giảng viên, số lượng tài liệu, mã môn.\n- Modal tạo môn học có validation tên môn, mô tả và học kỳ.\n- Trực quan, dễ sử dụng trên cả máy tính và máy tính bảng."
    },
    {
        "Issue Key": "SS-405", "Issue Type": "Story", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Lập trình Giao diện Quản lý Chi tiết Môn học cho Giảng viên",
        "Parent Epic": "PB03 - Course Creation & Management", "Component": "Frontend",
        "Assignee": "Le Thi Thanh Nguyet", "Priority": "High", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Xây dựng giao diện trang chi tiết môn học cho Giảng viên gồm các tabs: Tài liệu (Documents), Sinh viên (Students), Cài đặt môn học (Settings).",
        "Acceptance Criteria": "- Tab Students hiển thị danh sách sinh viên tham gia kèm ngày tham gia.\n- Giảng viên có thể sao chép nhanh mã tham gia khóa học (Copy to Clipboard).\n- Cho phép giảng viên cập nhật thông tin giới thiệu môn học."
    },
    {
        "Issue Key": "SS-406", "Issue Type": "Story", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Lập trình Giao diện Khóa học & Modal nhập mã tham gia cho Sinh viên",
        "Parent Epic": "PB04 - Course Enrollment & Document Viewer", "Component": "Frontend",
        "Assignee": "Kieu Minh Thu", "Priority": "High", "Estimate Hours": 16, "Story Points": 3,
        "Description": "Xây dựng màn hình xem chi tiết môn học cho sinh viên và modal nhập mã 6 ký tự để gia nhập lớp học nhanh chóng.",
        "Acceptance Criteria": "- Modal nhập mã code có auto-uppercase và tự động focus.\n- Hiển thị toast thông báo thành công và chuyển ngay vào môn học vừa tham gia.\n- Sinh viên chỉ xem được tài liệu của các môn học mình đã enroll."
    },
    {
        "Issue Key": "SS-407", "Issue Type": "Story", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Xây dựng REST API Upload file PDF tài liệu môn học",
        "Parent Epic": "PB05 - Course Document Upload & Ingestion", "Component": "Backend",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 20, "Story Points": 5,
        "Description": "Phát triển endpoint POST `/api/v1/courses/{id}/documents` nhận multipart/form-data, kiểm tra MIME type application/pdf, giới hạn kích thước tối đa 50MB và lưu file vào thư mục lưu trữ an toàn.",
        "Acceptance Criteria": "- Chỉ Giảng viên sở hữu môn học mới có quyền upload tài liệu.\n- Chặn upload các định dạng nguy hại (exe, sh, js); kiểm tra file magic number.\n- Tạo bản ghi trong database với trạng thái ban đầu là `UPLOADED`."
    },
    {
        "Issue Key": "SS-408", "Issue Type": "Task", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Tích hợp Background Worker kích hoạt Ingestion Pipeline (Extract, Chunk, Vectorize)",
        "Parent Epic": "PB05 - Course Document Upload & Ingestion", "Component": "AI / RAG",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 24, "Story Points": 8,
        "Description": "Kết nối hàm Ingestion từ Sprint 1 vào luồng xử lý nền (FastAPI BackgroundTasks), tự động cập nhật trạng thái `INDEXING`, trích xuất text, chia chunks, sinh embeddings và nạp vào vector store.",
        "Acceptance Criteria": "- Upload API trả về response 200 ngay lập tức, việc trích xuất và vectorize chạy ngầm không gây block request.\n- Trạng thái tài liệu chuyển sang `READY` khi hoàn thành, hoặc `FAILED` kèm error message nếu gặp lỗi.\n- Lưu số lượng chunks và số trang vào metadata của document."
    },
    {
        "Issue Key": "SS-409", "Issue Type": "Story", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Lập trình Giao diện Quản lý Tài liệu & Tiến độ Ingestion (Drag-and-Drop)",
        "Parent Epic": "PB05 - Course Document Upload & Ingestion", "Component": "Frontend",
        "Assignee": "Le Thi Diem Trinh", "Priority": "High", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Xây dựng khu vực tải file kéo thả (Drag and Drop) đẹp mắt, danh sách tài liệu hiển thị dung lượng, ngày đăng, badge trạng thái (Ready/Processing/Failed) và nút xóa tài liệu.",
        "Acceptance Criteria": "- Kéo thả file PDF hiển thị thanh tiến độ upload (progress bar).\n- Tự động polling hoặc nhận event cập nhật trạng thái Ingestion từ backend.\n- Modal cảnh báo xác nhận trước khi xóa tài liệu."
    },
    {
        "Issue Key": "SS-410", "Issue Type": "Story", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Tích hợp Trình xem tài liệu PDF (PDF Viewer) trong web có điều hướng trang",
        "Parent Epic": "PB04 - Course Enrollment & Document Viewer", "Component": "Frontend",
        "Assignee": "Kieu Minh Thu", "Priority": "Medium", "Estimate Hours": 14, "Story Points": 3,
        "Description": "Tích hợp thư viện hiển thị PDF (react-pdf hoặc PDF.js) vào giao diện môn học, hỗ trợ xem trước bài giảng, phóng to/thu nhỏ và nhảy tới số trang cụ thể.",
        "Acceptance Criteria": "- Người dùng có thể đọc trực tiếp PDF trên trình duyệt mà không cần tải về máy.\n- Hỗ trợ truyền prop `initialPage` để tự động cuộn đến trang chỉ định (phục vụ tính năng Citation sau này).\n- Tốc độ tải trang nhanh, mượt mà."
    },
    {
        "Issue Key": "SS-411", "Issue Type": "Task", "Sprint": "Sprint 4 (06/10 - 19/10/2026)",
        "Summary": "Viết Test Cases & Kiểm thử chức năng Quản lý Môn học & Ingestion",
        "Parent Epic": "PB05 - Course Document Upload & Ingestion", "Component": "QA / Testing",
        "Assignee": "Le Thi Thanh Nguyet", "Priority": "High", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Kiểm thử các tình huống tải file PDF dung lượng lớn (40-50MB), file PDF có mật khẩu, file định dạng sai và kiểm thử quyền bảo mật (sinh viên không thể xóa môn học hoặc upload tài liệu).",
        "Acceptance Criteria": "- Bộ test case chi tiết được cập nhật đầy đủ.\n- Báo cáo kết quả kiểm thử tải 10 file tài liệu khác nhau vào hệ thống.\n- Xác nhận luồng Background Task xử lý trích xuất ổn định 100% không crash server."
    },

    # =========================================================================
    # SPRINT 5: RAG Integration & AI Chat (20/10/2026 - 02/11/2026) - 200h
    # =========================================================================
    {
        "Issue Key": "SS-501", "Issue Type": "Task", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Database Schema cho ChatSession và ChatMessage trong PostgreSQL",
        "Parent Epic": "PB16 - Chat Conversation & History", "Component": "Database",
        "Assignee": "Le Van Nghia", "Priority": "High", "Estimate Hours": 12, "Story Points": 3,
        "Description": "Thiết kế bảng `chat_sessions` (id, user_id, course_id, title, created_at) và `chat_messages` (id, session_id, role ['user', 'assistant'], content, citations (JSONB), created_at).",
        "Acceptance Criteria": "- Schema hỗ trợ lưu trữ metadata citation dạng JSONB (doc_id, doc_title, page_number, snippet).\n- Tạo chỉ mục trên `session_id` và `course_id` để tối ưu tốc độ truy vấn lịch sử.\n- Migration Alembic chạy thành công."
    },
    {
        "Issue Key": "SS-502", "Issue Type": "Story", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Xây dựng REST API Quản lý phiên hội thoại (CRUD Chat Sessions)",
        "Parent Epic": "PB16 - Chat Conversation & History", "Component": "Backend",
        "Assignee": "Le Van Nghia", "Priority": "High", "Estimate Hours": 20, "Story Points": 5,
        "Description": "Phát triển các endpoints: GET `/api/v1/courses/{id}/chat-sessions`, POST `/api/v1/courses/{id}/chat-sessions`, GET `/api/v1/chat-sessions/{id}/messages`, DELETE `/api/v1/chat-sessions/{id}`.",
        "Acceptance Criteria": "- Sinh viên chỉ xem và xóa được lịch sử chat của chính mình.\n- Khi bắt đầu phiên chat mới, tự động đặt title theo 10 từ đầu tiên của câu hỏi đầu tiên.\n- Xóa session sẽ xóa cascading các messages thuộc session đó."
    },
    {
        "Issue Key": "SS-503", "Issue Type": "Story", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Phát triển API Endpoint Chat RAG hỗ trợ Server-Sent Events (SSE) Streaming",
        "Parent Epic": "PB10 - Student AI Chat Interface", "Component": "Backend",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 26, "Story Points": 8,
        "Description": "Xây dựng endpoint POST `/api/v1/chat-sessions/{id}/query` nhận câu hỏi sinh viên, gọi pipeline RAG và stream từng token trả lời về client bằng giao thức Server-Sent Events (SSE).",
        "Acceptance Criteria": "- Response dạng `text/event-stream` trả về từng đoạn text khi LLM sinh câu trả lời.\n- Sự kiện cuối cùng trong stream gửi kèm JSON danh sách citation sources.\n- Xử lý ngắt kết nối an toàn khi client đóng tab đột ngột."
    },
    {
        "Issue Key": "SS-504", "Issue Type": "Task", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Tích hợp bộ lọc truy vấn Vector theo course_id hiện tại và inject Top-K context",
        "Parent Epic": "PB11 - Course-scoped Top-K Retrieval", "Component": "AI / RAG",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Kết nối Vector Store client vào API chat; chuyển đổi câu hỏi thành embedding vector, lọc nghiêm ngặt theo `metadata.course_id == current_course_id`, lấy Top-K=4 chunks có độ tương đồng cao nhất.",
        "Acceptance Criteria": "- Tuyệt đối không để rò rỉ tài liệu giữa các môn học khác nhau (NFR02).\n- Áp dụng similarity threshold $\\ge 0.65$; nếu không có chunk nào đạt, kích hoạt ngay fallback không đủ thông tin.\n- Thời gian tìm kiếm vector $\\le 200\\text{ms}$."
    },
    {
        "Issue Key": "SS-505", "Issue Type": "Story", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Xây dựng module trích xuất & đối soát Citation Tag [Doc, Page] từ context",
        "Parent Epic": "PB14 - Traceable Source Citation", "Component": "AI / RAG",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Lập trình hàm kiểm tra và mapping các thẻ trích dẫn do LLM sinh ra trong câu trả lời với danh sách Top-K chunks thực tế để loại bỏ trích dẫn rác hoặc sai trang.",
        "Acceptance Criteria": "- Đảm bảo 100% citation hiển thị đều khớp với tài liệu và số trang đã nạp vào context.\n- Đính kèm đoạn văn trích dẫn (snippet excerpt) vào payload gửi về client.\n- Chuẩn hóa format hiển thị: `[Tên tài liệu, Trang X]`."
    },
    {
        "Issue Key": "SS-506", "Issue Type": "Story", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Thiết kế UI Giao diện Chatbot học tập (Sidebar lịch sử, Khung chat)",
        "Parent Epic": "PB10 - Student AI Chat Interface", "Component": "Frontend",
        "Assignee": "Le Thi Diem Trinh", "Priority": "Highest", "Estimate Hours": 24, "Story Points": 8,
        "Description": "Thiết kế và code giao diện Chat Assistant chuẩn mực hiện đại: Sidebar bên trái hiển thị danh sách các phiên chat trong môn học, khu vực trung tâm hiển thị tin nhắn, input bar có nút gửi và gợi ý câu hỏi.",
        "Acceptance Criteria": "- Trải nghiệm mượt mà, khung chat tự động cuộn xuống dưới cùng khi có tin nhắn mới.\n- Cho phép tạo mới phiên chat, đổi tên hoặc xóa phiên chat ngay trên sidebar.\n- Hiển thị avatar phân biệt giữa Sinh viên và AI Assistant."
    },
    {
        "Issue Key": "SS-507", "Issue Type": "Story", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Lập trình Render Markdown, Code Highlighting và công thức Toán học ($...$)",
        "Parent Epic": "PB10 - Student AI Chat Interface", "Component": "Frontend",
        "Assignee": "Kieu Minh Thu", "Priority": "High", "Estimate Hours": 20, "Story Points": 5,
        "Description": "Tích hợp `react-markdown`, `remark-gfm`, `rehype-katex` và thư viện syntax highlighter để hiển thị câu trả lời AI đẹp mắt, bao gồm bảng, danh sách, khối code có nút copy và công thức toán học.",
        "Acceptance Criteria": "- Công thức toán LaTeX (ví dụ: $O(n \\log n)$, $\\sum_{i=1}^n$) hiển thị chuẩn xác qua KaTeX.\n- Khối code có nút 'Copy code' tiện lợi và màu cú pháp chuẩn.\n- Markdown không bị vỡ giao diện khi token đang stream từng phần."
    },
    {
        "Issue Key": "SS-508", "Issue Type": "Story", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Lập trình Thẻ Citation Badge tương tác: Click mở Side Drawer xem trích đoạn và trang PDF",
        "Parent Epic": "PB14 - Traceable Source Citation", "Component": "Frontend",
        "Assignee": "Le Thi Diem Trinh", "Priority": "Highest", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Hiển thị các trích dẫn nguồn dạng badge bấm được trong bong bóng chat. Khi người dùng click, mở Side Drawer bên phải màn hình hiển thị đoạn trích nguyên văn và mở PDF viewer tại đúng trang đó.",
        "Acceptance Criteria": "- Badge trích dẫn nổi bật với icon tài liệu và số trang rõ ràng.\n- Drawer trượt ra mượt mà, hiển thị: Tên file PDF, Số trang, Đoạn văn trích dẫn gốc được highlight.\n- Có nút 'Xem toàn trang' để mở PDF Viewer tại vị trí đó."
    },
    {
        "Issue Key": "SS-509", "Issue Type": "Task", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Tích hợp quản lý trạng thái Chat (Zustand), xử lý SSE streaming trên Frontend",
        "Parent Epic": "PB10 - Student AI Chat Interface", "Component": "Frontend",
        "Assignee": "Le Thi Thanh Nguyet", "Priority": "High", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Sử dụng `@microsoft/fetch-event-source` để đón nhận event stream từ backend, nối chuỗi token vào state của tin nhắn hiện tại và xử lý trạng thái đang trả lời (typing indicator).",
        "Acceptance Criteria": "- Hiệu ứng chữ gõ mượt mà theo thời gian thực.\n- Bắt lỗi mất kết nối mạng và cho phép người dùng bấm nút 'Thử lại' (Retry).\n- Nút gửi tự động disable và hiển thị nút Stop Generating khi AI đang trả lời."
    },
    {
        "Issue Key": "SS-510", "Issue Type": "Task", "Sprint": "Sprint 5 (20/10 - 02/11/2026)",
        "Summary": "Viết Test Cases kiểm thử tải đồng thời, độ trễ SSE và test unanswerable questions",
        "Parent Epic": "PB15 - Insufficient Info Detection", "Component": "QA / Testing",
        "Assignee": "Kieu Minh Thu", "Priority": "High", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Kiểm thử 20 câu hỏi có trong tài liệu và 10 câu hỏi không có trong tài liệu để kiểm tra tính năng phát hiện thiếu thông tin; đo lường độ trễ từ khi gửi đến khi nhận token đầu tiên.",
        "Acceptance Criteria": "- Câu hỏi ngoài phạm vi tài liệu phải nhận được câu trả lời từ chối lịch sự, không bịa đặt kiến thức.\n- Độ trễ token đầu tiên (Time to First Token - TTFT) đạt dưới 2 giây.\n- Lập báo cáo kết quả kiểm thử giao diện và độ ổn định kết nối SSE."
    },

    # =========================================================================
    # SPRINT 6: Quiz & Learning Support Features (03/11/2026 - 16/11/2026) - 200h
    # =========================================================================
    {
        "Issue Key": "SS-601", "Issue Type": "Task", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "Database Schema cho Quiz, QuizQuestion, QuizAttempt, QuizAnswer",
        "Parent Epic": "PB17 - AI Practice Quiz Generation", "Component": "Database",
        "Assignee": "Le Van Nghia", "Priority": "High", "Estimate Hours": 14, "Story Points": 3,
        "Description": "Thiết kế các bảng: `quizzes` (title, course_id, creator_id), `quiz_questions` (quiz_id, question_text, options [JSON], correct_option, explanation, source_page), `quiz_attempts` (user_id, score, total_questions, duration).",
        "Acceptance Criteria": "- Hỗ trợ lưu trữ 4 lựa chọn (A, B, C, D) và số thứ tự trang tài liệu gốc.\n- Schema hỗ trợ lưu lại toàn bộ các câu trả lời của sinh viên để xem lại lịch sử làm bài.\n- Alembic migration thực thi chính xác."
    },
    {
        "Issue Key": "SS-602", "Issue Type": "Story", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "Xây dựng Prompt Generator cho Quiz: Sinh câu hỏi trắc nghiệm có trích dẫn nguồn",
        "Parent Epic": "PB17 - AI Practice Quiz Generation", "Component": "AI / RAG",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 24, "Story Points": 8,
        "Description": "Thiết kế và tinh chỉnh cấu trúc prompt yêu cầu LLM sinh ra cấu trúc JSON chuẩn gồm các câu hỏi trắc nghiệm khách quan dựa trên nội dung trích xuất từ tài liệu bài giảng được chọn.",
        "Acceptance Criteria": "- Trả về JSON hợp lệ theo schema Pydantic định nghĩa sẵn (Question, 4 Options, Correct Index, Explanation, Page Citation).\n- Nội dung câu hỏi bám sát 100% vào tài liệu, không hỏi kiến thức chung ngoài luồng.\n- Xử lý parse JSON an toàn bằng json-repair nếu LLM trả về markdown code fence."
    },
    {
        "Issue Key": "SS-603", "Issue Type": "Story", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "REST API Sinh Quiz và Quản lý Bộ câu hỏi Quiz",
        "Parent Epic": "PB17 - AI Practice Quiz Generation", "Component": "Backend",
        "Assignee": "Le Van Nghia", "Priority": "Highest", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Phát triển các endpoints: POST `/api/v1/courses/{id}/quizzes/generate`, GET `/api/v1/courses/{id}/quizzes`, GET `/api/v1/quizzes/{id}`, PUT `/api/v1/quizzes/{id}`.",
        "Acceptance Criteria": "- Cho phép chọn sinh 5, 10 hoặc 15 câu hỏi từ một hoặc nhiều tài liệu cụ thể.\n- Giảng viên có quyền sửa đổi câu hỏi hoặc đáp án trước khi xuất bản cho sinh viên làm bài.\n- Lưu trữ quiz vào PostgreSQL kèm mã định danh."
    },
    {
        "Issue Key": "SS-604", "Issue Type": "Story", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "REST API Nộp bài làm Quiz, Chấm điểm tự động và Lưu lịch sử kết quả",
        "Parent Epic": "PB18 - Student Quiz Practice & Instant Feedback", "Component": "Backend",
        "Assignee": "Le Van Nghia", "Priority": "High", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Phát triển endpoints: POST `/api/v1/quizzes/{id}/submit` nhận danh sách lựa chọn của sinh viên, so khớp với đáp án đúng, tính điểm và trả về kết quả chi tiết; GET `/api/v1/quizzes/{id}/attempts`.",
        "Acceptance Criteria": "- Đáp án đúng chỉ được tiết lộ sau khi sinh viên đã hoàn thành và nộp bài.\n- Tính toán chính xác điểm số, số câu đúng/sai và thời gian làm bài.\n- Lưu bản ghi vào bảng `quiz_attempts`."
    },
    {
        "Issue Key": "SS-605", "Issue Type": "Story", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "Thiết kế UI Giao diện Tạo Quiz & Màn hình Làm bài kiểm tra trắc nghiệm",
        "Parent Epic": "PB17 - AI Practice Quiz Generation", "Component": "Frontend",
        "Assignee": "Le Thi Diem Trinh", "Priority": "High", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Thiết kế giao diện cấu hình sinh Quiz (chọn tài liệu, số câu hỏi) và giao diện làm bài thi trắc nghiệm tập trung (bộ đếm ngược thời gian, thanh câu hỏi dạng số, giao diện chọn A/B/C/D).",
        "Acceptance Criteria": "- Thiết kế trực quan, rõ ràng, không gây xao nhãng trong quá trình làm bài.\n- Hộp số câu hỏi đổi màu khi câu đó đã được chọn đáp án.\n- Cảnh báo khi người dùng nhấn nộp bài mà chưa làm hết các câu hỏi."
    },
    {
        "Issue Key": "SS-606", "Issue Type": "Story", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "Lập trình Giao diện Làm bài Quiz: Chọn đáp án, đếm ngược và nộp bài",
        "Parent Epic": "PB18 - Student Quiz Practice & Instant Feedback", "Component": "Frontend",
        "Assignee": "Le Thi Thanh Nguyet", "Priority": "Highest", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Lập trình logic làm bài Quiz trên React: lưu tạm đáp án vào local state để tránh mất dữ liệu khi vô tình reload, đồng hồ đếm ngược tự động nộp bài khi hết giờ.",
        "Acceptance Criteria": "- Chuyển câu hỏi linh hoạt bằng cách bấm nút Next/Prev hoặc bấm vào số câu.\n- Đồng hồ đếm ngược hiển thị nổi bật, đổi màu đỏ khi còn dưới 1 phút.\n- Tự động nộp bài khi hết thời gian quy định."
    },
    {
        "Issue Key": "SS-607", "Issue Type": "Story", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "Lập trình Giao diện Kết quả Quiz: Bảng điểm, giải thích và link xem trang bài giảng",
        "Parent Epic": "PB18 - Student Quiz Practice & Instant Feedback", "Component": "Frontend",
        "Assignee": "Kieu Minh Thu", "Priority": "High", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Xây dựng màn hình tổng kết kết quả: Điểm số, phần trăm hoàn thành, danh sách từng câu hỏi đánh dấu màu Xanh (Đúng) / Đỏ (Sai), hiển thị phần giải thích cặn kẽ và nút mở trang slide bài giảng liên quan.",
        "Acceptance Criteria": "- Hiển thị rõ đáp án sinh viên đã chọn và đáp án đúng của hệ thống.\n- Giải thích chi tiết lý do vì sao đúng/sai theo văn bản trong tài liệu.\n- Nút 'Xem lại tài liệu' mở PDF viewer ngay tại trang bài giảng chứa câu hỏi đó."
    },
    {
        "Issue Key": "SS-608", "Issue Type": "Story", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "Lập trình Giao diện Lịch sử làm Quiz và Biểu đồ tiến độ học tập",
        "Parent Epic": "PB18 - Student Quiz Practice & Instant Feedback", "Component": "Frontend",
        "Assignee": "Le Thi Diem Trinh", "Priority": "Medium", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Xây dựng tab lịch sử làm bài trong khóa học cho sinh viên xem lại các lần làm bài trước đó, điểm số đã đạt và biểu đồ tiến bộ điểm số qua thời gian.",
        "Acceptance Criteria": "- Bảng danh sách các lượt làm bài kèm ngày giờ và điểm số.\n- Cho phép sinh viên bấm vào xem lại chi tiết bài làm cũ bất kỳ lúc nào.\n- Biểu đồ đường thể hiện xu hướng điểm số cải thiện."
    },
    {
        "Issue Key": "SS-609", "Issue Type": "Task", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "Kiểm thử tính chính xác của đề thi Quiz sinh ra từ tài liệu môn học",
        "Parent Epic": "PB17 - AI Practice Quiz Generation", "Component": "AI / RAG",
        "Assignee": "Le Thanh Tam", "Priority": "High", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Thực hiện sinh thử 10 bộ đề thi từ các giáo trình thực tế, rà soát thủ công xem các câu hỏi có bị mơ hồ, có 2 đáp án đúng hay không và kiểm tra tính xác thực của lời giải thích.",
        "Acceptance Criteria": "- Tỉ lệ câu hỏi hợp lệ đạt $\\ge 92\\%$.\n- Không có câu hỏi nào bịa đặt kiến thức ngoài tài liệu.\n- Đưa ra khuyến nghị tinh chỉnh prompt nếu phát hiện câu hỏi chưa chuẩn."
    },
    {
        "Issue Key": "SS-610", "Issue Type": "Task", "Sprint": "Sprint 6 (03/11 - 16/11/2026)",
        "Summary": "Viết Test Suite cho luồng chấm điểm Quiz và tính toán kết quả",
        "Parent Epic": "PB18 - Student Quiz Practice & Instant Feedback", "Component": "QA / Testing",
        "Assignee": "Le Thi Thanh Nguyet", "Priority": "High", "Estimate Hours": 20, "Story Points": 5,
        "Description": "Viết unit test cho hàm tính điểm (trường hợp làm đúng hết, sai hết, bỏ trống một số câu) và test integration toàn bộ luồng tạo quiz -> làm bài -> nộp bài -> xem kết quả.",
        "Acceptance Criteria": "- Bộ test tự động bao phủ 100% các nhánh logic tính điểm.\n- Kiểm tra tính toàn vẹn dữ liệu khi nhiều sinh viên nộp bài cùng một thời điểm.\n- Test suite tích hợp vào CI/CD pipeline."
    },

    # =========================================================================
    # SPRINT 7: Testing, RAG Improvement & Administration (17/11/2026 - 30/11/2026) - 200h
    # =========================================================================
    {
        "Issue Key": "SS-701", "Issue Type": "Story", "Sprint": "Sprint 7 (17/11 - 30/11/2026)",
        "Summary": "Xây dựng REST API Thống kê cho Giảng viên (Analytics Dashboard API)",
        "Parent Epic": "PB19 - Lecturer Course Analytics", "Component": "Backend",
        "Assignee": "Le Van Nghia", "Priority": "High", "Estimate Hours": 24, "Story Points": 5,
        "Description": "Phát triển các endpoints tổng hợp dữ liệu: GET `/api/v1/courses/{id}/analytics` trả về tổng số câu hỏi sinh viên đã hỏi, danh sách tài liệu được tra cứu nhiều nhất, điểm trung bình các bài quiz.",
        "Acceptance Criteria": "- Câu lệnh truy vấn SQL tổng hợp (Aggregations) tối ưu, không làm chậm database.\n- Bảo vệ tính riêng tư: dữ liệu được ẩn danh, không làm lộ tin nhắn riêng tư của từng sinh viên.\n- Dữ liệu trả về có cấu trúc sẵn sàng cho việc vẽ biểu đồ."
    },
    {
        "Issue Key": "SS-702", "Issue Type": "Story", "Sprint": "Sprint 7 (17/11 - 30/11/2026)",
        "Summary": "Thiết kế & Lập trình Giao diện Lecturer Analytics Dashboard (Biểu đồ trực quan)",
        "Parent Epic": "PB19 - Lecturer Course Analytics", "Component": "Frontend",
        "Assignee": "Le Thi Diem Trinh", "Priority": "High", "Estimate Hours": 26, "Story Points": 8,
        "Description": "Xây dựng màn hình Dashboard dành cho Giảng viên sử dụng Recharts: Biểu đồ cột thể hiện mức độ tra cứu theo từng chương, biểu đồ tròn phân bố điểm quiz và danh sách các chủ đề khó sinh viên hay hỏi.",
        "Acceptance Criteria": "- Giao diện đồ họa chuyên nghiệp, có tooltip tương tác khi rê chuột vào biểu đồ.\n- Bộ lọc theo mốc thời gian (7 ngày qua, 30 ngày qua, toàn khóa học).\n- Giúp giảng viên nắm bắt ngay được phần kiến thức sinh viên đang gặp khó khăn."
    },
    {
        "Issue Key": "SS-703", "Issue Type": "Task", "Sprint": "Sprint 7 (17/11 - 30/11/2026)",
        "Summary": "Tinh chỉnh RAG Pipeline: Tối ưu Chunking, Reranking & Triệt tiêu ảo giác",
        "Parent Epic": "PB20 - RAG Benchmark Evaluation", "Component": "AI / RAG",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 24, "Story Points": 8,
        "Description": "Thực hiện thí nghiệm với các kích thước chunk (500, 800, 1000 ký tự) và overlap (100, 150, 200 ký tự); thử nghiệm bộ lọc cross-encoder hoặc similarity threshold để nâng cao độ chính xác truy xuất.",
        "Acceptance Criteria": "- Giảm tỉ lệ ảo giác (Hallucination Rate) xuống dưới mức cam kết $\\le 5\\%$.\n- Nâng cao Recall@3 trên bộ dữ liệu thực tế.\n- Ghi chép chi tiết kết quả so sánh các tham số vào tài liệu kỹ thuật."
    },
    {
        "Issue Key": "SS-704", "Issue Type": "Task", "Sprint": "Sprint 7 (17/11 - 30/11/2026)",
        "Summary": "Tối ưu hóa hiệu năng API & Vector Search (Indexing, Connection Pooling)",
        "Parent Epic": "PB20 - RAG Benchmark Evaluation", "Component": "Backend",
        "Assignee": "Le Thanh Tam", "Priority": "High", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Cấu hình HNSW index trong pgvector / ChromaDB để tăng tốc tìm kiếm vector; thiết lập SQLAlchemy AsyncEngine với connection pool size hợp lý và bổ sung Redis/In-memory caching cho các truy vấn môn học.",
        "Acceptance Criteria": "- Tốc độ truy vấn vector giảm xuống còn $\\le 120\\text{ms}$ khi nạp 10,000 vectors.\n- API danh sách môn học và tài liệu phản hồi dưới $100\\text{ms}$.\n- Không bị leak kết nối database khi có nhiều request đồng thời."
    },
    {
        "Issue Key": "SS-705", "Issue Type": "Story", "Sprint": "Sprint 7 (17/11 - 30/11/2026)",
        "Summary": "Xây dựng trang Admin System Health: Giám sát tài nguyên & Quota LLM",
        "Parent Epic": "PB02 - Admin User & Role Management", "Component": "Backend",
        "Assignee": "Le Van Nghia", "Priority": "Medium", "Estimate Hours": 20, "Story Points": 5,
        "Description": "Xây dựng API và giao diện cho Admin theo dõi tình trạng server: kết nối PostgreSQL, kết nối Vector DB, dung lượng ổ đĩa lưu trữ file PDF và thống kê số lượng token/chi phí API LLM đã dùng.",
        "Acceptance Criteria": "- Hiển thị trạng thái màu Xanh (Healthy) / Đỏ (Degraded) của các dịch vụ phụ trợ.\n- Biểu đồ theo dõi số lượt request API theo ngày.\n- Cảnh báo khi dung lượng lưu trữ hoặc quota API sắp vượt ngưỡng."
    },
    {
        "Issue Key": "SS-706", "Issue Type": "Task", "Sprint": "Sprint 7 (17/11 - 30/11/2026)",
        "Summary": "Kiểm thử bảo mật & Phân quyền (RBAC Penetration Testing, SQL Injection)",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "QA / Testing",
        "Assignee": "Le Van Nghia", "Priority": "Highest", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Thực hiện rà soát lỗ hổng bảo mật: kiểm tra injection trên các câu truy vấn, kiểm tra việc truy cập tài nguyên trái phép bằng cách sửa ID môn học/tài liệu trên URL, kiểm tra token tampering.",
        "Acceptance Criteria": "- 100% endpoint được bảo vệ đúng quyền theo ma trận RBAC.\n- Bịt kín các lỗi truy cập chéo (IDOR - Insecure Direct Object References).\n- Lập báo cáo kết quả đánh giá bảo mật (Security Audit Report)."
    },
    {
        "Issue Key": "SS-707", "Issue Type": "Task", "Sprint": "Sprint 7 (17/11 - 30/11/2026)",
        "Summary": "Kiểm thử hồi quy toàn diện End-to-End (E2E Test) trên toàn bộ hệ thống",
        "Parent Epic": "PB20 - RAG Benchmark Evaluation", "Component": "QA / Testing",
        "Assignee": "Le Thi Thanh Nguyet", "Priority": "Highest", "Estimate Hours": 24, "Story Points": 8,
        "Description": "Thực hiện kiểm thử thông suốt từ đầu đến cuối cho cả 3 roles: Giảng viên tạo môn -> Upload giáo trình -> Sinh viên vào lớp -> Đọc tài liệu -> Chat hỏi đáp AI -> Làm bài Quiz -> Giảng viên xem Analytics.",
        "Acceptance Criteria": "- Toàn bộ quy trình diễn ra trơn tru không phát sinh lỗi nghiêm trọng (Critical/High bug).\n- Tất cả các lỗi giao diện phát hiện trong quá trình test được ghi nhận và fix triệt để.\n- Bảng ma trận truy xuất nguồn gốc yêu cầu (Traceability Matrix) đạt 100% bao phủ FR01-FR20."
    },
    {
        "Issue Key": "SS-708", "Issue Type": "Task", "Sprint": "Sprint 7 (17/11 - 30/11/2026)",
        "Summary": "Kiểm thử tương thích trình duyệt (Cross-Browser) và Responsive Design",
        "Parent Epic": "PB04 - Course Enrollment & Document Viewer", "Component": "QA / Testing",
        "Assignee": "Kieu Minh Thu", "Priority": "Medium", "Estimate Hours": 22, "Story Points": 5,
        "Description": "Kiểm tra hiển thị và chức năng của website trên các trình duyệt phổ biến: Google Chrome, Microsoft Edge, Mozilla Firefox và Safari; kiểm tra co giãn màn hình trên Laptop, Tablet và Mobile.",
        "Acceptance Criteria": "- Giao diện hiển thị nhất quán, không bị tràn viền hay lỗi font trên tất cả trình duyệt kiểm thử.\n- Menu điều hướng co giãn linh hoạt (Hamburger menu trên màn hình nhỏ).\n- Lập danh sách kết quả kiểm thử tương thích thiết bị."
    },
    {
        "Issue Key": "SS-709", "Issue Type": "Task", "Sprint": "Sprint 7 (17/11 - 30/11/2026)",
        "Summary": "Đánh giá khả năng chịu tải nhẹ (Load Test) cho đồng thời 20-30 người dùng",
        "Parent Epic": "PB20 - RAG Benchmark Evaluation", "Component": "QA / Testing",
        "Assignee": "Le Thanh Tam", "Priority": "High", "Estimate Hours": 20, "Story Points": 5,
        "Description": "Sử dụng công cụ kiểm thử tải (Locust hoặc k6) để mô phỏng 20-30 sinh viên đồng thời truy cập website, tải tài liệu và gửi câu hỏi hỏi đáp đến server.",
        "Acceptance Criteria": "- Server duy trì ổn định, không bị crash hoặc tràn bộ nhớ RAM.\n- Tỉ lệ request lỗi $\\le 1\\%$.\n- Thời gian phản hồi trung bình của hệ thống dưới tải trọng vẫn nằm trong ngưỡng chấp nhận."
    },

    # =========================================================================
    # SPRINT 8: Final Evaluation, Deployment & Submission (01/12/2026 - 05/12/2026) - 100h
    # =========================================================================
    {
        "Issue Key": "SS-801", "Issue Type": "Task", "Sprint": "Sprint 8 (01/12 - 05/12/2026)",
        "Summary": "Chạy toàn bộ Benchmark RAG trên 75 câu hỏi ground-truth, trích xuất báo cáo số liệu",
        "Parent Epic": "PB20 - RAG Benchmark Evaluation", "Component": "AI / RAG",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 16, "Story Points": 5,
        "Description": "Chạy script kiểm thử benchmark tự động trên tập 75 câu hỏi chuẩn đối với 5-10 giáo trình đại diện; tính toán và ghi nhận chính thức các chỉ số: Recall@K, Answer Correctness, Citation Accuracy, Hallucination Rate, End-to-End Latency.",
        "Acceptance Criteria": "- Đạt các chỉ tiêu cam kết trong Proposal: Recall@K $\\ge 85\\%$, Citation Accuracy $\\ge 90\\%$, Hallucination $\\le 5\\%$, Latency $\\le 4.0\\text{s}$.\n- Xuất kết quả ra file bảng biểu CSV/Excel phục vụ trực tiếp cho báo cáo tốt nghiệp."
    },
    {
        "Issue Key": "SS-802", "Issue Type": "Task", "Sprint": "Sprint 8 (01/12 - 05/12/2026)",
        "Summary": "Đóng gói toàn bộ ứng dụng bằng Docker Compose (FastAPI, React, Postgres, VectorDB)",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "DevOps",
        "Assignee": "Le Van Nghia", "Priority": "Highest", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Viết `Dockerfile` cho Backend và Frontend; cấu hình file `docker-compose.yml` tích hợp sẵn các service: backend-api, frontend-web, postgres-db, chromadb/pgvector và volume dữ liệu.",
        "Acceptance Criteria": "- Chỉ cần chạy lệnh duy nhất `docker-compose up -d` là toàn bộ hệ thống tự động khởi động và sẵn sàng hoạt động.\n- Image kích thước tối ưu (multi-stage build), bảo mật biến môi trường bằng file `.env`.\n- Viết hướng dẫn triển khai rõ ràng trong README.md."
    },
    {
        "Issue Key": "SS-803", "Issue Type": "Task", "Sprint": "Sprint 8 (01/12 - 05/12/2026)",
        "Summary": "Triển khai thử nghiệm hệ thống lên VPS/Cloud Server, cấu hình Nginx & SSL",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "DevOps",
        "Assignee": "Le Van Nghia", "Priority": "High", "Estimate Hours": 12, "Story Points": 3,
        "Description": "Thuê/cấu hình máy chủ đám mây (Cloud VPS), cài đặt Docker, cấu hình Nginx làm Reverse Proxy, mở port và kích hoạt chứng chỉ bảo mật HTTPS miễn phí qua Let's Encrypt / Certbot.",
        "Acceptance Criteria": "- Website hoạt động trực tuyến qua domain/IP với giao thức bảo mật HTTPS an toàn.\n- API Backend và Frontend giao tiếp thông suốt không bị lỗi CORS.\n- Tốc độ tải trang ổn định khi truy cập từ mạng ngoài."
    },
    {
        "Issue Key": "SS-804", "Issue Type": "Task", "Sprint": "Sprint 8 (01/12 - 05/12/2026)",
        "Summary": "Hoàn thiện tài liệu kỹ thuật SRS, SAD và Hướng dẫn sử dụng chuẩn CMU",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "Documentation",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 18, "Story Points": 5,
        "Description": "Tổng hợp và hoàn thiện toàn bộ bộ tài liệu học thuật theo quy định khoa CMU: Software Requirements Specification (SRS), Software Architecture Document (SAD), User Guide cho SV và GV.",
        "Acceptance Criteria": "- Tài liệu định dạng chuẩn font, canh lề theo hướng dẫn khoa.\n- Đầy đủ sơ đồ kiến trúc hệ thống, sơ đồ tuần tự (Sequence Diagram), sơ đồ cơ sở dữ liệu (ERD).\n- Đầy đủ mục kiểm soát liêm chính học thuật và đạo đức AI."
    },
    {
        "Issue Key": "SS-805", "Issue Type": "Task", "Sprint": "Sprint 8 (01/12 - 05/12/2026)",
        "Summary": "Tổng hợp Báo cáo kết quả kiểm thử (Test Report) & Đánh giá thực nghiệm RAG",
        "Parent Epic": "PB20 - RAG Benchmark Evaluation", "Component": "QA / Testing",
        "Assignee": "Le Thi Thanh Nguyet", "Priority": "High", "Estimate Hours": 16, "Story Points": 5,
        "Description": "Viết tài liệu Test Summary Report: thống kê số lượng test cases đã chạy, tỉ lệ pass/fail, danh sách bug đã sửa, và biểu đồ so sánh kết quả thực nghiệm RAG giữa các mô hình.",
        "Acceptance Criteria": "- Báo cáo rõ ràng, số liệu minh bạch, có dẫn chứng bảng điểm thực nghiệm.\n- Đối chiếu chi tiết với các tiêu chí phi chức năng (NFR01-NFR10).\n- Đính kèm phụ lục các câu hỏi benchmark mẫu."
    },
    {
        "Issue Key": "SS-806", "Issue Type": "Task", "Sprint": "Sprint 8 (01/12 - 05/12/2026)",
        "Summary": "Biên tập Slide thuyết trình bảo vệ đồ án và quay video Demo kịch bản tương tác",
        "Parent Epic": "PB10 - Student AI Chat Interface", "Component": "Documentation",
        "Assignee": "Le Thi Diem Trinh", "Priority": "High", "Estimate Hours": 12, "Story Points": 3,
        "Description": "Thiết kế bộ Slide PowerPoint thuyết trình đẹp mắt, chuyên nghiệp cho buổi bảo vệ Capstone 1; quay và dựng video Demo dài 3-5 phút quay lại toàn bộ các tính năng nổi bật của SmartStudy.",
        "Acceptance Criteria": "- Slide súc tích, làm nổi bật được tính phức tạp kỹ thuật và điểm sáng tạo của giải pháp RAG kèm trích dẫn.\n- Video Demo có thuyết minh rõ ràng các tình huống sử dụng thực tế của Sinh viên và Giảng viên.\n- Slide tuân thủ mẫu chuẩn của chương trình CMU."
    },
    {
        "Issue Key": "SS-807", "Issue Type": "Task", "Sprint": "Sprint 8 (01/12 - 05/12/2026)",
        "Summary": "Tổng duyệt thuyết trình thử (Dry Run) trước Hội đồng cùng GVHD TS. Hong Soon Goo",
        "Parent Epic": "PB01 - User Registration, Login & RBAC", "Component": "Management",
        "Assignee": "Le Thanh Tam", "Priority": "Highest", "Estimate Hours": 8, "Story Points": 2,
        "Description": "Toàn bộ 5 thành viên trong nhóm tham gia buổi thuyết trình thử nội bộ; phân chia thời gian trình bày cho từng thành viên, chuẩn bị trước các câu hỏi phản biện của hội đồng và tiếp thu ý kiến của mentor.",
        "Acceptance Criteria": "- Đúng thời gian quy định của buổi bảo vệ (20 phút thuyết trình + 10 phút demo/Q&A).\n- Bản demo trực tiếp chạy mượt mà, không gặp lỗi runtime.\n- Nhóm tự tin trả lời các câu hỏi về kiến trúc phần mềm, quy trình Scrum và kỹ thuật RAG."
    }
]

# 1. Export CSV format for direct Jira Import
csv_file_path = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\Jira_Tasks_Sprint3_to_8.csv"
fieldnames = [
    "Issue Key", "Issue Type", "Sprint", "Summary", "Parent Epic",
    "Component", "Assignee", "Priority", "Estimate Hours", "Story Points",
    "Description", "Acceptance Criteria"
]

with open(csv_file_path, mode="w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for t in tasks_data:
        writer.writerow(t)

print(f"Exported CSV successfully: {csv_file_path} with {len(tasks_data)} tasks.")

# 2. Export detailed Markdown document
md_file_path = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\Jira_Task_Breakdown_Sprint3_to_8.md"

sprints = [
    "Sprint 3 (22/09 - 05/10/2026)",
    "Sprint 4 (06/10 - 19/10/2026)",
    "Sprint 5 (20/10 - 02/11/2026)",
    "Sprint 6 (03/11 - 16/11/2026)",
    "Sprint 7 (17/11 - 30/11/2026)",
    "Sprint 8 (01/12 - 05/12/2026)"
]

md_lines = [
    "# BẢNG PHÂN CHIA CÔNG VIỆC CHI TIẾT TRÊN JIRA (SPRINT 3 ĐẾN SPRINT 8)",
    "## DỰ ÁN: SMARTSTUDY AI – CAPSTONE 1 (CMU-SE 450)",
    "**Nhóm**: C1SE.60 | **Giảng viên hướng dẫn**: TS. Hong Soon Goo  ",
    "**Tổng số task thiết kế**: 58 tasks | **Tổng ngân sách giờ**: 1,100 giờ (tổng toàn dự án 8 Sprints là 1,500 giờ)  ",
    "**Tập tin CSV import trực tiếp vào Jira**: `SmartStudy/Jira_Tasks_Sprint3_to_8.csv`  ",
    "",
    "---",
    "",
    "### QUY ƯỚC & THÔNG TIN THÀNH VIÊN TRÊN JIRA",
    "| Họ và tên | Vai trò | Tên tài khoản / Assignee trên Jira |",
    "| :--- | :--- | :--- |",
    "| **Lê Thanh Tâm** | Leader / AI & Backend Engineer | `Le Thanh Tam` (hoặc `Tam`) |",
    "| **Lê Văn Nghĩa** | Backend & DevOps Engineer | `Le Van Nghia` (hoặc `Nghia`) |",
    "| **Lê Thị Diễm Trinh** | Frontend Developer & UI/UX Designer | `Le Thi Diem Trinh` (hoặc `Trinh`) |",
    "| **Lê Thị Thanh Nguyệt** | Frontend Developer & QA / Tester | `Le Thi Thanh Nguyet` (hoặc `Nguyet`) |",
    "| **Kiều Minh Thư** | Frontend Developer & QA / Tester | `Kieu Minh Thu` (hoặc `Thu`) |",
    "",
    "---",
    ""
]

for sp in sprints:
    sp_tasks = [t for t in tasks_data if t["Sprint"] == sp]
    total_sp_hours = sum(t["Estimate Hours"] for t in sp_tasks)
    total_sp_sp = sum(t["Story Points"] for t in sp_tasks)
    
    md_lines.append(f"## {sp.upper()} (Tổng ngân sách: {total_sp_hours}h | {total_sp_sp} Story Points)")
    md_lines.append("")
    md_lines.append("| Issue Key | Type | Summary | Assignee | Comp. | Est (h) | SP | Priority |")
    md_lines.append("| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |")
    
    for t in sp_tasks:
        md_lines.append(f"| **{t['Issue Key']}** | `{t['Issue Type']}` | {t['Summary']} | **{t['Assignee']}** | {t['Component']} | {t['Estimate Hours']}h | {t['Story Points']} | {t['Priority']} |")
    
    md_lines.append("")
    md_lines.append("#### Chi tiết Acceptance Criteria từng Task trong " + sp.split(" (")[0] + ":")
    md_lines.append("")
    
    for t in sp_tasks:
        md_lines.append(f"##### **[{t['Issue Key']}] {t['Summary']}**")
        md_lines.append(f"- **Parent Epic**: {t['Parent Epic']}")
        md_lines.append(f"- **Assignee**: `{t['Assignee']}` | **Component**: `{t['Component']}` | **Estimate**: `{t['Estimate Hours']}h` ({t['Story Points']} SP) | **Priority**: `{t['Priority']}`")
        md_lines.append(f"- **Mô tả**: {t['Description']}")
        md_lines.append(f"- **Acceptance Criteria (AC)**:\n```text\n{t['Acceptance Criteria']}\n```")
        md_lines.append("")
    
    md_lines.append("---")
    md_lines.append("")

with open(md_file_path, mode="w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))

print(f"Exported Markdown documentation successfully: {md_file_path}")
