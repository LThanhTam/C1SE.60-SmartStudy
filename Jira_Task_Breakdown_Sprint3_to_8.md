# BẢNG PHÂN CHIA CÔNG VIỆC CHI TIẾT TRÊN JIRA (SPRINT 3 ĐẾN SPRINT 8)
## DỰ ÁN: SMARTSTUDY AI – CAPSTONE 1 (CMU-SE 450)
**Nhóm**: C1SE.60 | **Giảng viên hướng dẫn**: TS. Hong Soon Goo  
**Tổng số task thiết kế**: 58 tasks | **Tổng ngân sách giờ**: 1,100 giờ (tổng toàn dự án 8 Sprints là 1,500 giờ)  
**Tập tin CSV import trực tiếp vào Jira**: `SmartStudy/Jira_Tasks_Sprint3_to_8.csv`  

---

### QUY ƯỚC & THÔNG TIN THÀNH VIÊN TRÊN JIRA
| Họ và tên | Vai trò | Tên tài khoản / Assignee trên Jira |
| :--- | :--- | :--- |
| **Lê Thanh Tâm** | Leader / AI & Backend Engineer | `Le Thanh Tam` (hoặc `Tam`) |
| **Lê Văn Nghĩa** | Backend & DevOps Engineer | `Le Van Nghia` (hoặc `Nghia`) |
| **Lê Thị Diễm Trinh** | Frontend Developer & UI/UX Designer | `Le Thi Diem Trinh` (hoặc `Trinh`) |
| **Lê Thị Thanh Nguyệt** | Frontend Developer & QA / Tester | `Le Thi Thanh Nguyet` (hoặc `Nguyet`) |
| **Kiều Minh Thư** | Frontend Developer & QA / Tester | `Kieu Minh Thu` (hoặc `Thu`) |

---

## SPRINT 3 (22/09 - 05/10/2026) (Tổng ngân sách: 200h | 50 Story Points)

| Issue Key | Type | Summary | Assignee | Comp. | Est (h) | SP | Priority |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **SS-301** | `Task` | Thiết kế ERD & dựng Database Schema PostgreSQL (Users, Roles, Permissions) | **Le Van Nghia** | Database | 20h | 5 | High |
| **SS-302** | `Task` | Cấu hình FastAPI Boilerplate, cấu trúc thư mục Clean Architecture & Alembic Migrations | **Le Thanh Tam** | Backend | 18h | 5 | High |
| **SS-303** | `Story` | Phát triển REST API Đăng ký, Đăng nhập, Hashing Bcrypt & Cấp phát JWT Tokens | **Le Van Nghia** | Backend | 24h | 8 | Highest |
| **SS-304** | `Task` | Xây dựng Middleware & Dependency RBAC bảo vệ các endpoints theo Role | **Le Thanh Tam** | Backend | 16h | 3 | Highest |
| **SS-305** | `Task` | Thiết kế UI/UX & Design System (Tailwind CSS, Font, Colors, Form controls) | **Le Thi Diem Trinh** | Frontend | 20h | 5 | High |
| **SS-306** | `Story` | Lập trình Giao diện Đăng ký, Đăng nhập & Validation Form | **Le Thi Diem Trinh** | Frontend | 22h | 5 | Highest |
| **SS-307** | `Task` | Tích hợp Client State Management (Zustand) & Axios Interceptors tự động refresh token | **Le Thi Thanh Nguyet** | Frontend | 16h | 3 | High |
| **SS-308** | `Story` | Xây dựng REST API Admin Dashboard: Quản lý người dùng và gán quyền Role | **Le Van Nghia** | Backend | 18h | 5 | Medium |
| **SS-309** | `Story` | Lập trình Giao diện Quản trị viên (Admin Portal) quản lý Users và Role | **Kieu Minh Thu** | Frontend | 18h | 5 | Medium |
| **SS-310** | `Task` | Viết Unit Test & Integration Test cho Auth Service & RBAC Middleware | **Le Thanh Tam** | QA / Testing | 14h | 3 | High |
| **SS-311** | `Task` | Thiết kế Test Cases & Kiểm thử chức năng Auth / RBAC trên giao diện Frontend | **Le Thi Thanh Nguyet** | QA / Testing | 14h | 3 | High |

#### Chi tiết Acceptance Criteria từng Task trong Sprint 3:

##### **[SS-301] Thiết kế ERD & dựng Database Schema PostgreSQL (Users, Roles, Permissions)**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Van Nghia` | **Component**: `Database` | **Estimate**: `20h` (5 SP) | **Priority**: `High`
- **Mô tả**: Thiết kế mô hình quan hệ cơ sở dữ liệu (ERD) cho người dùng, phân quyền RBAC và viết script tạo bảng / migration PostgreSQL.
- **Acceptance Criteria (AC)**:
```text
- Bảng `users` chứa id (UUID), email (unique), hashed_password, full_name, role_id, is_active, created_at.
- Bảng `roles` gồm 3 vai trò cố định: 'STUDENT', 'LECTURER', 'ADMIN'.
- Script migration chạy thành công không có lỗi trên PostgreSQL.
```

##### **[SS-302] Cấu hình FastAPI Boilerplate, cấu trúc thư mục Clean Architecture & Alembic Migrations**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Thanh Tam` | **Component**: `Backend` | **Estimate**: `18h` (5 SP) | **Priority**: `High`
- **Mô tả**: Khởi tạo repo Backend FastAPI theo mô hình nhiều tầng (api, core, models, schemas, services, db), thiết lập Pydantic Settings đọc biến môi trường .env và Alembic để tự động hóa migration.
- **Acceptance Criteria (AC)**:
```text
- Cấu trúc thư mục chuẩn FastAPI phân tách rõ ràng controllers/routes, services và repository.
- Swagger UI hiển thị tại `/docs` và ReDoc tại `/redoc`.
- Alembic `alembic upgrade head` thực thi mượt mà.
```

##### **[SS-303] Phát triển REST API Đăng ký, Đăng nhập, Hashing Bcrypt & Cấp phát JWT Tokens**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Van Nghia` | **Component**: `Backend` | **Estimate**: `24h` (8 SP) | **Priority**: `Highest`
- **Mô tả**: Xây dựng các endpoints: POST `/api/v1/auth/register`, POST `/api/v1/auth/login`, POST `/api/v1/auth/refresh`, GET `/api/v1/auth/me` sử dụng PyJWT và passlib/bcrypt.
- **Acceptance Criteria (AC)**:
```text
- Mật khẩu người dùng được hash an toàn bằng bcrypt với salt rounds phù hợp.
- Access Token thời hạn 30 phút, Refresh Token thời hạn 7 ngày.
- Validation thông tin đầu vào chặt chẽ qua Pydantic schemas.
```

##### **[SS-304] Xây dựng Middleware & Dependency RBAC bảo vệ các endpoints theo Role**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Thanh Tam` | **Component**: `Backend` | **Estimate**: `16h` (3 SP) | **Priority**: `Highest`
- **Mô tả**: Tạo FastAPI Dependencies `get_current_user` và `require_roles(['ADMIN', 'LECTURER'])` để kiểm tra quyền hạn của JWT token trước khi cho phép truy cập route.
- **Acceptance Criteria (AC)**:
```text
- Trả về HTTP 401 Unauthorized khi token thiếu, hết hạn hoặc sai signature.
- Trả về HTTP 403 Forbidden khi người dùng truy cập tài nguyên không đúng role.
- Dễ dàng gắn dependency vào router bằng decorator.
```

##### **[SS-305] Thiết kế UI/UX & Design System (Tailwind CSS, Font, Colors, Form controls)**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Frontend` | **Estimate**: `20h` (5 SP) | **Priority**: `High`
- **Mô tả**: Thiết kế wireframe và mockup giao diện hoàn chỉnh trên Figma; cấu hình theme Tailwind CSS, bảng màu primary/neutral, typography và các component cơ sở (Button, Input, Modal, Badge).
- **Acceptance Criteria (AC)**:
```text
- Bộ UI Kit nhất quán, hiện đại, tối ưu cho học tập.
- Theme cấu hình đúng chuẩn trong `tailwind.config.js`.
- Component có states đầy đủ: default, hover, active, disabled, error.
```

##### **[SS-306] Lập trình Giao diện Đăng ký, Đăng nhập & Validation Form**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Frontend` | **Estimate**: `22h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Xây dựng trang Login và Register bằng React + Vite + TypeScript, sử dụng React Hook Form và Zod để validate format email, độ mạnh mật khẩu và hiển thị thông báo lỗi trực quan.
- **Acceptance Criteria (AC)**:
```text
- Form chặn submit khi thông tin không hợp lệ, hiển thị tooltip lỗi rõ ràng.
- Nhớ trạng thái đăng nhập và tự chuyển hướng sang Dashboard khi thành công.
- Giao diện đáp ứng mượt mà trên cả desktop và mobile.
```

##### **[SS-307] Tích hợp Client State Management (Zustand) & Axios Interceptors tự động refresh token**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Thi Thanh Nguyet` | **Component**: `Frontend` | **Estimate**: `16h` (3 SP) | **Priority**: `High`
- **Mô tả**: Quản lý state Authentication qua Zustand; cấu hình Axios Client tự động đính kèm Bearer token vào header và bắt lỗi HTTP 401 để gọi refresh token.
- **Acceptance Criteria (AC)**:
```text
- Lưu trữ access token và thông tin user an toàn trong state client.
- Tự động gọi API refresh token ngầm khi access token hết hạn mà không làm gián đoạn trải nghiệm người dùng.
- Chuyển hướng về `/login` nếu refresh token cũng hết hạn.
```

##### **[SS-308] Xây dựng REST API Admin Dashboard: Quản lý người dùng và gán quyền Role**
- **Parent Epic**: PB02 - Admin User & Role Management
- **Assignee**: `Le Van Nghia` | **Component**: `Backend` | **Estimate**: `18h` (5 SP) | **Priority**: `Medium`
- **Mô tả**: Phát triển các endpoints cho quản trị viên: GET `/api/v1/admin/users` (phân trang, search email), PUT `/api/v1/admin/users/{id}/role`, PUT `/api/v1/admin/users/{id}/status`.
- **Acceptance Criteria (AC)**:
```text
- Endpoint bắt buộc quyền ADMIN qua RBAC dependency.
- Cho phép lọc user theo vai trò và trạng thái hoạt động.
- Ghi log hành động thay đổi trạng thái user vào hệ thống.
```

##### **[SS-309] Lập trình Giao diện Quản trị viên (Admin Portal) quản lý Users và Role**
- **Parent Epic**: PB02 - Admin User & Role Management
- **Assignee**: `Kieu Minh Thu` | **Component**: `Frontend` | **Estimate**: `18h` (5 SP) | **Priority**: `Medium`
- **Mô tả**: Xây dựng màn hình Admin Users Dashboard hiển thị danh sách dạng bảng, thanh tìm kiếm, bộ lọc role, switch kích hoạt/khóa tài khoản và dropdown chuyển đổi role.
- **Acceptance Criteria (AC)**:
```text
- Bảng dữ liệu có phân trang mượt mà.
- Modal xác nhận hiển thị trước khi đổi quyền hoặc khóa tài khoản.
- Toast notification hiển thị thông báo thành công hoặc thất bại tương ứng.
```

##### **[SS-310] Viết Unit Test & Integration Test cho Auth Service & RBAC Middleware**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Thanh Tam` | **Component**: `QA / Testing` | **Estimate**: `14h` (3 SP) | **Priority**: `High`
- **Mô tả**: Sử dụng Pytest và HTTPX TestClient để viết bộ test tự động kiểm thử toàn diện các trường hợp đăng ký trùng email, sai mật khẩu, token giả mạo và phân quyền RBAC.
- **Acceptance Criteria (AC)**:
```text
- Tối thiểu 15 unit/integration test cases cho module Auth.
- Tỉ lệ pass test 100%.
- Code coverage của Auth module đạt > 85%.
```

##### **[SS-311] Thiết kế Test Cases & Kiểm thử chức năng Auth / RBAC trên giao diện Frontend**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Thi Thanh Nguyet` | **Component**: `QA / Testing` | **Estimate**: `14h` (3 SP) | **Priority**: `High`
- **Mô tả**: Soạn thảo tài liệu Test Case chi tiết cho màn hình Auth và Admin User Management; thực hiện Manual QA và kiểm tra hành vi UI trên các trình duyệt.
- **Acceptance Criteria (AC)**:
```text
- Bộ tài liệu Test Case hoàn chỉnh gồm Positive & Negative cases.
- Báo cáo lỗi (Defect log) được tạo trên Jira nếu phát hiện bug giao diện.
- Xác nhận luồng đăng nhập và chuyển hướng role hoạt động chuẩn xác.
```

---

## SPRINT 4 (06/10 - 19/10/2026) (Tổng ngân sách: 200h | 50 Story Points)

| Issue Key | Type | Summary | Assignee | Comp. | Est (h) | SP | Priority |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **SS-401** | `Task` | Mở rộng Database Schema PostgreSQL cho Course, Enrollment, Document | **Le Van Nghia** | Database | 14h | 3 | High |
| **SS-402** | `Story` | Phát triển REST API Quản lý Môn học (CRUD Course, sinh mã tham gia) | **Le Van Nghia** | Backend | 22h | 5 | Highest |
| **SS-403** | `Story` | Phát triển REST API Tham gia Môn học (Join course by code, sinh viên môn học) | **Le Van Nghia** | Backend | 16h | 3 | High |
| **SS-404** | `Story` | Thiết kế UI Course Dashboard (Thẻ môn học, Modal tạo môn, Bộ lọc) | **Le Thi Diem Trinh** | Frontend | 20h | 5 | High |
| **SS-405** | `Story` | Lập trình Giao diện Quản lý Chi tiết Môn học cho Giảng viên | **Le Thi Thanh Nguyet** | Frontend | 18h | 5 | High |
| **SS-406** | `Story` | Lập trình Giao diện Khóa học & Modal nhập mã tham gia cho Sinh viên | **Kieu Minh Thu** | Frontend | 16h | 3 | High |
| **SS-407** | `Story` | Xây dựng REST API Upload file PDF tài liệu môn học | **Le Thanh Tam** | Backend | 20h | 5 | Highest |
| **SS-408** | `Task` | Tích hợp Background Worker kích hoạt Ingestion Pipeline (Extract, Chunk, Vectorize) | **Le Thanh Tam** | AI / RAG | 24h | 8 | Highest |
| **SS-409** | `Story` | Lập trình Giao diện Quản lý Tài liệu & Tiến độ Ingestion (Drag-and-Drop) | **Le Thi Diem Trinh** | Frontend | 18h | 5 | High |
| **SS-410** | `Story` | Tích hợp Trình xem tài liệu PDF (PDF Viewer) trong web có điều hướng trang | **Kieu Minh Thu** | Frontend | 14h | 3 | Medium |
| **SS-411** | `Task` | Viết Test Cases & Kiểm thử chức năng Quản lý Môn học & Ingestion | **Le Thi Thanh Nguyet** | QA / Testing | 18h | 5 | High |

#### Chi tiết Acceptance Criteria từng Task trong Sprint 4:

##### **[SS-401] Mở rộng Database Schema PostgreSQL cho Course, Enrollment, Document**
- **Parent Epic**: PB03 - Course Creation & Management
- **Assignee**: `Le Van Nghia` | **Component**: `Database` | **Estimate**: `14h` (3 SP) | **Priority**: `High`
- **Mô tả**: Thiết kế và chạy migration cho các bảng: `courses`, `course_enrollments`, `documents`, `document_chunks` liên kết foreign keys và đánh chỉ mục tối ưu.
- **Acceptance Criteria (AC)**:
```text
- Khóa ngoại giữa `documents` và `courses` có ràng buộc toàn vẹn.
- Bảng `documents` lưu trữ file_name, file_path, file_size, mime_type, status ('UPLOADED', 'INDEXING', 'READY', 'FAILED').
- Migration chạy mượt mà bằng Alembic.
```

##### **[SS-402] Phát triển REST API Quản lý Môn học (CRUD Course, sinh mã tham gia)**
- **Parent Epic**: PB03 - Course Creation & Management
- **Assignee**: `Le Van Nghia` | **Component**: `Backend` | **Estimate**: `22h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Xây dựng các endpoints: POST `/api/v1/courses`, GET `/api/v1/courses`, GET `/api/v1/courses/{id}`, PUT `/api/v1/courses/{id}`, DELETE `/api/v1/courses/{id}` dành cho Giảng viên.
- **Acceptance Criteria (AC)**:
```text
- Tự động sinh mã mời duy nhất (6 ký tự alphanumeric) khi tạo course.
- Giảng viên chỉ có quyền chỉnh sửa/xóa môn học do chính mình tạo ra.
- Trả về danh sách môn học kèm theo tổng số sinh viên và tài liệu.
```

##### **[SS-403] Phát triển REST API Tham gia Môn học (Join course by code, sinh viên môn học)**
- **Parent Epic**: PB04 - Course Enrollment & Document Viewer
- **Assignee**: `Le Van Nghia` | **Component**: `Backend` | **Estimate**: `16h` (3 SP) | **Priority**: `High`
- **Mô tả**: Xây dựng endpoints: POST `/api/v1/courses/enroll` (sinh viên nhập mã code để ghi danh), GET `/api/v1/courses/{id}/students` (giảng viên xem danh sách sinh viên).
- **Acceptance Criteria (AC)**:
```text
- Kiểm tra mã mời hợp lệ; trả về lỗi nếu mã sai hoặc sinh viên đã tham gia rồi.
- Ghi nhận thời gian sinh viên tham gia (`enrolled_at`).
- Sinh viên có thể xem danh sách các khóa học mình đã đăng ký.
```

##### **[SS-404] Thiết kế UI Course Dashboard (Thẻ môn học, Modal tạo môn, Bộ lọc)**
- **Parent Epic**: PB03 - Course Creation & Management
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Frontend` | **Estimate**: `20h` (5 SP) | **Priority**: `High`
- **Mô tả**: Thiết kế và code giao diện Dashboard hiển thị danh sách môn học dạng lưới (Grid cards), có thanh tìm kiếm môn học, nút tạo môn học mới (cho GV) và nút tham gia môn (cho SV).
- **Acceptance Criteria (AC)**:
```text
- Thẻ môn học hiển thị tiêu đề, tên giảng viên, số lượng tài liệu, mã môn.
- Modal tạo môn học có validation tên môn, mô tả và học kỳ.
- Trực quan, dễ sử dụng trên cả máy tính và máy tính bảng.
```

##### **[SS-405] Lập trình Giao diện Quản lý Chi tiết Môn học cho Giảng viên**
- **Parent Epic**: PB03 - Course Creation & Management
- **Assignee**: `Le Thi Thanh Nguyet` | **Component**: `Frontend` | **Estimate**: `18h` (5 SP) | **Priority**: `High`
- **Mô tả**: Xây dựng giao diện trang chi tiết môn học cho Giảng viên gồm các tabs: Tài liệu (Documents), Sinh viên (Students), Cài đặt môn học (Settings).
- **Acceptance Criteria (AC)**:
```text
- Tab Students hiển thị danh sách sinh viên tham gia kèm ngày tham gia.
- Giảng viên có thể sao chép nhanh mã tham gia khóa học (Copy to Clipboard).
- Cho phép giảng viên cập nhật thông tin giới thiệu môn học.
```

##### **[SS-406] Lập trình Giao diện Khóa học & Modal nhập mã tham gia cho Sinh viên**
- **Parent Epic**: PB04 - Course Enrollment & Document Viewer
- **Assignee**: `Kieu Minh Thu` | **Component**: `Frontend` | **Estimate**: `16h` (3 SP) | **Priority**: `High`
- **Mô tả**: Xây dựng màn hình xem chi tiết môn học cho sinh viên và modal nhập mã 6 ký tự để gia nhập lớp học nhanh chóng.
- **Acceptance Criteria (AC)**:
```text
- Modal nhập mã code có auto-uppercase và tự động focus.
- Hiển thị toast thông báo thành công và chuyển ngay vào môn học vừa tham gia.
- Sinh viên chỉ xem được tài liệu của các môn học mình đã enroll.
```

##### **[SS-407] Xây dựng REST API Upload file PDF tài liệu môn học**
- **Parent Epic**: PB05 - Course Document Upload & Ingestion
- **Assignee**: `Le Thanh Tam` | **Component**: `Backend` | **Estimate**: `20h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Phát triển endpoint POST `/api/v1/courses/{id}/documents` nhận multipart/form-data, kiểm tra MIME type application/pdf, giới hạn kích thước tối đa 50MB và lưu file vào thư mục lưu trữ an toàn.
- **Acceptance Criteria (AC)**:
```text
- Chỉ Giảng viên sở hữu môn học mới có quyền upload tài liệu.
- Chặn upload các định dạng nguy hại (exe, sh, js); kiểm tra file magic number.
- Tạo bản ghi trong database với trạng thái ban đầu là `UPLOADED`.
```

##### **[SS-408] Tích hợp Background Worker kích hoạt Ingestion Pipeline (Extract, Chunk, Vectorize)**
- **Parent Epic**: PB05 - Course Document Upload & Ingestion
- **Assignee**: `Le Thanh Tam` | **Component**: `AI / RAG` | **Estimate**: `24h` (8 SP) | **Priority**: `Highest`
- **Mô tả**: Kết nối hàm Ingestion từ Sprint 1 vào luồng xử lý nền (FastAPI BackgroundTasks), tự động cập nhật trạng thái `INDEXING`, trích xuất text, chia chunks, sinh embeddings và nạp vào vector store.
- **Acceptance Criteria (AC)**:
```text
- Upload API trả về response 200 ngay lập tức, việc trích xuất và vectorize chạy ngầm không gây block request.
- Trạng thái tài liệu chuyển sang `READY` khi hoàn thành, hoặc `FAILED` kèm error message nếu gặp lỗi.
- Lưu số lượng chunks và số trang vào metadata của document.
```

##### **[SS-409] Lập trình Giao diện Quản lý Tài liệu & Tiến độ Ingestion (Drag-and-Drop)**
- **Parent Epic**: PB05 - Course Document Upload & Ingestion
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Frontend` | **Estimate**: `18h` (5 SP) | **Priority**: `High`
- **Mô tả**: Xây dựng khu vực tải file kéo thả (Drag and Drop) đẹp mắt, danh sách tài liệu hiển thị dung lượng, ngày đăng, badge trạng thái (Ready/Processing/Failed) và nút xóa tài liệu.
- **Acceptance Criteria (AC)**:
```text
- Kéo thả file PDF hiển thị thanh tiến độ upload (progress bar).
- Tự động polling hoặc nhận event cập nhật trạng thái Ingestion từ backend.
- Modal cảnh báo xác nhận trước khi xóa tài liệu.
```

##### **[SS-410] Tích hợp Trình xem tài liệu PDF (PDF Viewer) trong web có điều hướng trang**
- **Parent Epic**: PB04 - Course Enrollment & Document Viewer
- **Assignee**: `Kieu Minh Thu` | **Component**: `Frontend` | **Estimate**: `14h` (3 SP) | **Priority**: `Medium`
- **Mô tả**: Tích hợp thư viện hiển thị PDF (react-pdf hoặc PDF.js) vào giao diện môn học, hỗ trợ xem trước bài giảng, phóng to/thu nhỏ và nhảy tới số trang cụ thể.
- **Acceptance Criteria (AC)**:
```text
- Người dùng có thể đọc trực tiếp PDF trên trình duyệt mà không cần tải về máy.
- Hỗ trợ truyền prop `initialPage` để tự động cuộn đến trang chỉ định (phục vụ tính năng Citation sau này).
- Tốc độ tải trang nhanh, mượt mà.
```

##### **[SS-411] Viết Test Cases & Kiểm thử chức năng Quản lý Môn học & Ingestion**
- **Parent Epic**: PB05 - Course Document Upload & Ingestion
- **Assignee**: `Le Thi Thanh Nguyet` | **Component**: `QA / Testing` | **Estimate**: `18h` (5 SP) | **Priority**: `High`
- **Mô tả**: Kiểm thử các tình huống tải file PDF dung lượng lớn (40-50MB), file PDF có mật khẩu, file định dạng sai và kiểm thử quyền bảo mật (sinh viên không thể xóa môn học hoặc upload tài liệu).
- **Acceptance Criteria (AC)**:
```text
- Bộ test case chi tiết được cập nhật đầy đủ.
- Báo cáo kết quả kiểm thử tải 10 file tài liệu khác nhau vào hệ thống.
- Xác nhận luồng Background Task xử lý trích xuất ổn định 100% không crash server.
```

---

## SPRINT 5 (20/10 - 02/11/2026) (Tổng ngân sách: 200h | 54 Story Points)

| Issue Key | Type | Summary | Assignee | Comp. | Est (h) | SP | Priority |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **SS-501** | `Task` | Database Schema cho ChatSession và ChatMessage trong PostgreSQL | **Le Van Nghia** | Database | 12h | 3 | High |
| **SS-502** | `Story` | Xây dựng REST API Quản lý phiên hội thoại (CRUD Chat Sessions) | **Le Van Nghia** | Backend | 20h | 5 | High |
| **SS-503** | `Story` | Phát triển API Endpoint Chat RAG hỗ trợ Server-Sent Events (SSE) Streaming | **Le Thanh Tam** | Backend | 26h | 8 | Highest |
| **SS-504** | `Task` | Tích hợp bộ lọc truy vấn Vector theo course_id hiện tại và inject Top-K context | **Le Thanh Tam** | AI / RAG | 22h | 5 | Highest |
| **SS-505** | `Story` | Xây dựng module trích xuất & đối soát Citation Tag [Doc, Page] từ context | **Le Thanh Tam** | AI / RAG | 18h | 5 | Highest |
| **SS-506** | `Story` | Thiết kế UI Giao diện Chatbot học tập (Sidebar lịch sử, Khung chat) | **Le Thi Diem Trinh** | Frontend | 24h | 8 | Highest |
| **SS-507** | `Story` | Lập trình Render Markdown, Code Highlighting và công thức Toán học ($...$) | **Kieu Minh Thu** | Frontend | 20h | 5 | High |
| **SS-508** | `Story` | Lập trình Thẻ Citation Badge tương tác: Click mở Side Drawer xem trích đoạn và trang PDF | **Le Thi Diem Trinh** | Frontend | 22h | 5 | Highest |
| **SS-509** | `Task` | Tích hợp quản lý trạng thái Chat (Zustand), xử lý SSE streaming trên Frontend | **Le Thi Thanh Nguyet** | Frontend | 18h | 5 | High |
| **SS-510** | `Task` | Viết Test Cases kiểm thử tải đồng thời, độ trễ SSE và test unanswerable questions | **Kieu Minh Thu** | QA / Testing | 18h | 5 | High |

#### Chi tiết Acceptance Criteria từng Task trong Sprint 5:

##### **[SS-501] Database Schema cho ChatSession và ChatMessage trong PostgreSQL**
- **Parent Epic**: PB16 - Chat Conversation & History
- **Assignee**: `Le Van Nghia` | **Component**: `Database` | **Estimate**: `12h` (3 SP) | **Priority**: `High`
- **Mô tả**: Thiết kế bảng `chat_sessions` (id, user_id, course_id, title, created_at) và `chat_messages` (id, session_id, role ['user', 'assistant'], content, citations (JSONB), created_at).
- **Acceptance Criteria (AC)**:
```text
- Schema hỗ trợ lưu trữ metadata citation dạng JSONB (doc_id, doc_title, page_number, snippet).
- Tạo chỉ mục trên `session_id` và `course_id` để tối ưu tốc độ truy vấn lịch sử.
- Migration Alembic chạy thành công.
```

##### **[SS-502] Xây dựng REST API Quản lý phiên hội thoại (CRUD Chat Sessions)**
- **Parent Epic**: PB16 - Chat Conversation & History
- **Assignee**: `Le Van Nghia` | **Component**: `Backend` | **Estimate**: `20h` (5 SP) | **Priority**: `High`
- **Mô tả**: Phát triển các endpoints: GET `/api/v1/courses/{id}/chat-sessions`, POST `/api/v1/courses/{id}/chat-sessions`, GET `/api/v1/chat-sessions/{id}/messages`, DELETE `/api/v1/chat-sessions/{id}`.
- **Acceptance Criteria (AC)**:
```text
- Sinh viên chỉ xem và xóa được lịch sử chat của chính mình.
- Khi bắt đầu phiên chat mới, tự động đặt title theo 10 từ đầu tiên của câu hỏi đầu tiên.
- Xóa session sẽ xóa cascading các messages thuộc session đó.
```

##### **[SS-503] Phát triển API Endpoint Chat RAG hỗ trợ Server-Sent Events (SSE) Streaming**
- **Parent Epic**: PB10 - Student AI Chat Interface
- **Assignee**: `Le Thanh Tam` | **Component**: `Backend` | **Estimate**: `26h` (8 SP) | **Priority**: `Highest`
- **Mô tả**: Xây dựng endpoint POST `/api/v1/chat-sessions/{id}/query` nhận câu hỏi sinh viên, gọi pipeline RAG và stream từng token trả lời về client bằng giao thức Server-Sent Events (SSE).
- **Acceptance Criteria (AC)**:
```text
- Response dạng `text/event-stream` trả về từng đoạn text khi LLM sinh câu trả lời.
- Sự kiện cuối cùng trong stream gửi kèm JSON danh sách citation sources.
- Xử lý ngắt kết nối an toàn khi client đóng tab đột ngột.
```

##### **[SS-504] Tích hợp bộ lọc truy vấn Vector theo course_id hiện tại và inject Top-K context**
- **Parent Epic**: PB11 - Course-scoped Top-K Retrieval
- **Assignee**: `Le Thanh Tam` | **Component**: `AI / RAG` | **Estimate**: `22h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Kết nối Vector Store client vào API chat; chuyển đổi câu hỏi thành embedding vector, lọc nghiêm ngặt theo `metadata.course_id == current_course_id`, lấy Top-K=4 chunks có độ tương đồng cao nhất.
- **Acceptance Criteria (AC)**:
```text
- Tuyệt đối không để rò rỉ tài liệu giữa các môn học khác nhau (NFR02).
- Áp dụng similarity threshold $\ge 0.65$; nếu không có chunk nào đạt, kích hoạt ngay fallback không đủ thông tin.
- Thời gian tìm kiếm vector $\le 200\text{ms}$.
```

##### **[SS-505] Xây dựng module trích xuất & đối soát Citation Tag [Doc, Page] từ context**
- **Parent Epic**: PB14 - Traceable Source Citation
- **Assignee**: `Le Thanh Tam` | **Component**: `AI / RAG` | **Estimate**: `18h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Lập trình hàm kiểm tra và mapping các thẻ trích dẫn do LLM sinh ra trong câu trả lời với danh sách Top-K chunks thực tế để loại bỏ trích dẫn rác hoặc sai trang.
- **Acceptance Criteria (AC)**:
```text
- Đảm bảo 100% citation hiển thị đều khớp với tài liệu và số trang đã nạp vào context.
- Đính kèm đoạn văn trích dẫn (snippet excerpt) vào payload gửi về client.
- Chuẩn hóa format hiển thị: `[Tên tài liệu, Trang X]`.
```

##### **[SS-506] Thiết kế UI Giao diện Chatbot học tập (Sidebar lịch sử, Khung chat)**
- **Parent Epic**: PB10 - Student AI Chat Interface
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Frontend` | **Estimate**: `24h` (8 SP) | **Priority**: `Highest`
- **Mô tả**: Thiết kế và code giao diện Chat Assistant chuẩn mực hiện đại: Sidebar bên trái hiển thị danh sách các phiên chat trong môn học, khu vực trung tâm hiển thị tin nhắn, input bar có nút gửi và gợi ý câu hỏi.
- **Acceptance Criteria (AC)**:
```text
- Trải nghiệm mượt mà, khung chat tự động cuộn xuống dưới cùng khi có tin nhắn mới.
- Cho phép tạo mới phiên chat, đổi tên hoặc xóa phiên chat ngay trên sidebar.
- Hiển thị avatar phân biệt giữa Sinh viên và AI Assistant.
```

##### **[SS-507] Lập trình Render Markdown, Code Highlighting và công thức Toán học ($...$)**
- **Parent Epic**: PB10 - Student AI Chat Interface
- **Assignee**: `Kieu Minh Thu` | **Component**: `Frontend` | **Estimate**: `20h` (5 SP) | **Priority**: `High`
- **Mô tả**: Tích hợp `react-markdown`, `remark-gfm`, `rehype-katex` và thư viện syntax highlighter để hiển thị câu trả lời AI đẹp mắt, bao gồm bảng, danh sách, khối code có nút copy và công thức toán học.
- **Acceptance Criteria (AC)**:
```text
- Công thức toán LaTeX (ví dụ: $O(n \log n)$, $\sum_{i=1}^n$) hiển thị chuẩn xác qua KaTeX.
- Khối code có nút 'Copy code' tiện lợi và màu cú pháp chuẩn.
- Markdown không bị vỡ giao diện khi token đang stream từng phần.
```

##### **[SS-508] Lập trình Thẻ Citation Badge tương tác: Click mở Side Drawer xem trích đoạn và trang PDF**
- **Parent Epic**: PB14 - Traceable Source Citation
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Frontend` | **Estimate**: `22h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Hiển thị các trích dẫn nguồn dạng badge bấm được trong bong bóng chat. Khi người dùng click, mở Side Drawer bên phải màn hình hiển thị đoạn trích nguyên văn và mở PDF viewer tại đúng trang đó.
- **Acceptance Criteria (AC)**:
```text
- Badge trích dẫn nổi bật với icon tài liệu và số trang rõ ràng.
- Drawer trượt ra mượt mà, hiển thị: Tên file PDF, Số trang, Đoạn văn trích dẫn gốc được highlight.
- Có nút 'Xem toàn trang' để mở PDF Viewer tại vị trí đó.
```

##### **[SS-509] Tích hợp quản lý trạng thái Chat (Zustand), xử lý SSE streaming trên Frontend**
- **Parent Epic**: PB10 - Student AI Chat Interface
- **Assignee**: `Le Thi Thanh Nguyet` | **Component**: `Frontend` | **Estimate**: `18h` (5 SP) | **Priority**: `High`
- **Mô tả**: Sử dụng `@microsoft/fetch-event-source` để đón nhận event stream từ backend, nối chuỗi token vào state của tin nhắn hiện tại và xử lý trạng thái đang trả lời (typing indicator).
- **Acceptance Criteria (AC)**:
```text
- Hiệu ứng chữ gõ mượt mà theo thời gian thực.
- Bắt lỗi mất kết nối mạng và cho phép người dùng bấm nút 'Thử lại' (Retry).
- Nút gửi tự động disable và hiển thị nút Stop Generating khi AI đang trả lời.
```

##### **[SS-510] Viết Test Cases kiểm thử tải đồng thời, độ trễ SSE và test unanswerable questions**
- **Parent Epic**: PB15 - Insufficient Info Detection
- **Assignee**: `Kieu Minh Thu` | **Component**: `QA / Testing` | **Estimate**: `18h` (5 SP) | **Priority**: `High`
- **Mô tả**: Kiểm thử 20 câu hỏi có trong tài liệu và 10 câu hỏi không có trong tài liệu để kiểm tra tính năng phát hiện thiếu thông tin; đo lường độ trễ từ khi gửi đến khi nhận token đầu tiên.
- **Acceptance Criteria (AC)**:
```text
- Câu hỏi ngoài phạm vi tài liệu phải nhận được câu trả lời từ chối lịch sự, không bịa đặt kiến thức.
- Độ trễ token đầu tiên (Time to First Token - TTFT) đạt dưới 2 giây.
- Lập báo cáo kết quả kiểm thử giao diện và độ ổn định kết nối SSE.
```

---

## SPRINT 6 (03/11 - 16/11/2026) (Tổng ngân sách: 200h | 51 Story Points)

| Issue Key | Type | Summary | Assignee | Comp. | Est (h) | SP | Priority |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **SS-601** | `Task` | Database Schema cho Quiz, QuizQuestion, QuizAttempt, QuizAnswer | **Le Van Nghia** | Database | 14h | 3 | High |
| **SS-602** | `Story` | Xây dựng Prompt Generator cho Quiz: Sinh câu hỏi trắc nghiệm có trích dẫn nguồn | **Le Thanh Tam** | AI / RAG | 24h | 8 | Highest |
| **SS-603** | `Story` | REST API Sinh Quiz và Quản lý Bộ câu hỏi Quiz | **Le Van Nghia** | Backend | 22h | 5 | Highest |
| **SS-604** | `Story` | REST API Nộp bài làm Quiz, Chấm điểm tự động và Lưu lịch sử kết quả | **Le Van Nghia** | Backend | 18h | 5 | High |
| **SS-605** | `Story` | Thiết kế UI Giao diện Tạo Quiz & Màn hình Làm bài kiểm tra trắc nghiệm | **Le Thi Diem Trinh** | Frontend | 22h | 5 | High |
| **SS-606** | `Story` | Lập trình Giao diện Làm bài Quiz: Chọn đáp án, đếm ngược và nộp bài | **Le Thi Thanh Nguyet** | Frontend | 22h | 5 | Highest |
| **SS-607** | `Story` | Lập trình Giao diện Kết quả Quiz: Bảng điểm, giải thích và link xem trang bài giảng | **Kieu Minh Thu** | Frontend | 22h | 5 | High |
| **SS-608** | `Story` | Lập trình Giao diện Lịch sử làm Quiz và Biểu đồ tiến độ học tập | **Le Thi Diem Trinh** | Frontend | 18h | 5 | Medium |
| **SS-609** | `Task` | Kiểm thử tính chính xác của đề thi Quiz sinh ra từ tài liệu môn học | **Le Thanh Tam** | AI / RAG | 18h | 5 | High |
| **SS-610** | `Task` | Viết Test Suite cho luồng chấm điểm Quiz và tính toán kết quả | **Le Thi Thanh Nguyet** | QA / Testing | 20h | 5 | High |

#### Chi tiết Acceptance Criteria từng Task trong Sprint 6:

##### **[SS-601] Database Schema cho Quiz, QuizQuestion, QuizAttempt, QuizAnswer**
- **Parent Epic**: PB17 - AI Practice Quiz Generation
- **Assignee**: `Le Van Nghia` | **Component**: `Database` | **Estimate**: `14h` (3 SP) | **Priority**: `High`
- **Mô tả**: Thiết kế các bảng: `quizzes` (title, course_id, creator_id), `quiz_questions` (quiz_id, question_text, options [JSON], correct_option, explanation, source_page), `quiz_attempts` (user_id, score, total_questions, duration).
- **Acceptance Criteria (AC)**:
```text
- Hỗ trợ lưu trữ 4 lựa chọn (A, B, C, D) và số thứ tự trang tài liệu gốc.
- Schema hỗ trợ lưu lại toàn bộ các câu trả lời của sinh viên để xem lại lịch sử làm bài.
- Alembic migration thực thi chính xác.
```

##### **[SS-602] Xây dựng Prompt Generator cho Quiz: Sinh câu hỏi trắc nghiệm có trích dẫn nguồn**
- **Parent Epic**: PB17 - AI Practice Quiz Generation
- **Assignee**: `Le Thanh Tam` | **Component**: `AI / RAG` | **Estimate**: `24h` (8 SP) | **Priority**: `Highest`
- **Mô tả**: Thiết kế và tinh chỉnh cấu trúc prompt yêu cầu LLM sinh ra cấu trúc JSON chuẩn gồm các câu hỏi trắc nghiệm khách quan dựa trên nội dung trích xuất từ tài liệu bài giảng được chọn.
- **Acceptance Criteria (AC)**:
```text
- Trả về JSON hợp lệ theo schema Pydantic định nghĩa sẵn (Question, 4 Options, Correct Index, Explanation, Page Citation).
- Nội dung câu hỏi bám sát 100% vào tài liệu, không hỏi kiến thức chung ngoài luồng.
- Xử lý parse JSON an toàn bằng json-repair nếu LLM trả về markdown code fence.
```

##### **[SS-603] REST API Sinh Quiz và Quản lý Bộ câu hỏi Quiz**
- **Parent Epic**: PB17 - AI Practice Quiz Generation
- **Assignee**: `Le Van Nghia` | **Component**: `Backend` | **Estimate**: `22h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Phát triển các endpoints: POST `/api/v1/courses/{id}/quizzes/generate`, GET `/api/v1/courses/{id}/quizzes`, GET `/api/v1/quizzes/{id}`, PUT `/api/v1/quizzes/{id}`.
- **Acceptance Criteria (AC)**:
```text
- Cho phép chọn sinh 5, 10 hoặc 15 câu hỏi từ một hoặc nhiều tài liệu cụ thể.
- Giảng viên có quyền sửa đổi câu hỏi hoặc đáp án trước khi xuất bản cho sinh viên làm bài.
- Lưu trữ quiz vào PostgreSQL kèm mã định danh.
```

##### **[SS-604] REST API Nộp bài làm Quiz, Chấm điểm tự động và Lưu lịch sử kết quả**
- **Parent Epic**: PB18 - Student Quiz Practice & Instant Feedback
- **Assignee**: `Le Van Nghia` | **Component**: `Backend` | **Estimate**: `18h` (5 SP) | **Priority**: `High`
- **Mô tả**: Phát triển endpoints: POST `/api/v1/quizzes/{id}/submit` nhận danh sách lựa chọn của sinh viên, so khớp với đáp án đúng, tính điểm và trả về kết quả chi tiết; GET `/api/v1/quizzes/{id}/attempts`.
- **Acceptance Criteria (AC)**:
```text
- Đáp án đúng chỉ được tiết lộ sau khi sinh viên đã hoàn thành và nộp bài.
- Tính toán chính xác điểm số, số câu đúng/sai và thời gian làm bài.
- Lưu bản ghi vào bảng `quiz_attempts`.
```

##### **[SS-605] Thiết kế UI Giao diện Tạo Quiz & Màn hình Làm bài kiểm tra trắc nghiệm**
- **Parent Epic**: PB17 - AI Practice Quiz Generation
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Frontend` | **Estimate**: `22h` (5 SP) | **Priority**: `High`
- **Mô tả**: Thiết kế giao diện cấu hình sinh Quiz (chọn tài liệu, số câu hỏi) và giao diện làm bài thi trắc nghiệm tập trung (bộ đếm ngược thời gian, thanh câu hỏi dạng số, giao diện chọn A/B/C/D).
- **Acceptance Criteria (AC)**:
```text
- Thiết kế trực quan, rõ ràng, không gây xao nhãng trong quá trình làm bài.
- Hộp số câu hỏi đổi màu khi câu đó đã được chọn đáp án.
- Cảnh báo khi người dùng nhấn nộp bài mà chưa làm hết các câu hỏi.
```

##### **[SS-606] Lập trình Giao diện Làm bài Quiz: Chọn đáp án, đếm ngược và nộp bài**
- **Parent Epic**: PB18 - Student Quiz Practice & Instant Feedback
- **Assignee**: `Le Thi Thanh Nguyet` | **Component**: `Frontend` | **Estimate**: `22h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Lập trình logic làm bài Quiz trên React: lưu tạm đáp án vào local state để tránh mất dữ liệu khi vô tình reload, đồng hồ đếm ngược tự động nộp bài khi hết giờ.
- **Acceptance Criteria (AC)**:
```text
- Chuyển câu hỏi linh hoạt bằng cách bấm nút Next/Prev hoặc bấm vào số câu.
- Đồng hồ đếm ngược hiển thị nổi bật, đổi màu đỏ khi còn dưới 1 phút.
- Tự động nộp bài khi hết thời gian quy định.
```

##### **[SS-607] Lập trình Giao diện Kết quả Quiz: Bảng điểm, giải thích và link xem trang bài giảng**
- **Parent Epic**: PB18 - Student Quiz Practice & Instant Feedback
- **Assignee**: `Kieu Minh Thu` | **Component**: `Frontend` | **Estimate**: `22h` (5 SP) | **Priority**: `High`
- **Mô tả**: Xây dựng màn hình tổng kết kết quả: Điểm số, phần trăm hoàn thành, danh sách từng câu hỏi đánh dấu màu Xanh (Đúng) / Đỏ (Sai), hiển thị phần giải thích cặn kẽ và nút mở trang slide bài giảng liên quan.
- **Acceptance Criteria (AC)**:
```text
- Hiển thị rõ đáp án sinh viên đã chọn và đáp án đúng của hệ thống.
- Giải thích chi tiết lý do vì sao đúng/sai theo văn bản trong tài liệu.
- Nút 'Xem lại tài liệu' mở PDF viewer ngay tại trang bài giảng chứa câu hỏi đó.
```

##### **[SS-608] Lập trình Giao diện Lịch sử làm Quiz và Biểu đồ tiến độ học tập**
- **Parent Epic**: PB18 - Student Quiz Practice & Instant Feedback
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Frontend` | **Estimate**: `18h` (5 SP) | **Priority**: `Medium`
- **Mô tả**: Xây dựng tab lịch sử làm bài trong khóa học cho sinh viên xem lại các lần làm bài trước đó, điểm số đã đạt và biểu đồ tiến bộ điểm số qua thời gian.
- **Acceptance Criteria (AC)**:
```text
- Bảng danh sách các lượt làm bài kèm ngày giờ và điểm số.
- Cho phép sinh viên bấm vào xem lại chi tiết bài làm cũ bất kỳ lúc nào.
- Biểu đồ đường thể hiện xu hướng điểm số cải thiện.
```

##### **[SS-609] Kiểm thử tính chính xác của đề thi Quiz sinh ra từ tài liệu môn học**
- **Parent Epic**: PB17 - AI Practice Quiz Generation
- **Assignee**: `Le Thanh Tam` | **Component**: `AI / RAG` | **Estimate**: `18h` (5 SP) | **Priority**: `High`
- **Mô tả**: Thực hiện sinh thử 10 bộ đề thi từ các giáo trình thực tế, rà soát thủ công xem các câu hỏi có bị mơ hồ, có 2 đáp án đúng hay không và kiểm tra tính xác thực của lời giải thích.
- **Acceptance Criteria (AC)**:
```text
- Tỉ lệ câu hỏi hợp lệ đạt $\ge 92\%$.
- Không có câu hỏi nào bịa đặt kiến thức ngoài tài liệu.
- Đưa ra khuyến nghị tinh chỉnh prompt nếu phát hiện câu hỏi chưa chuẩn.
```

##### **[SS-610] Viết Test Suite cho luồng chấm điểm Quiz và tính toán kết quả**
- **Parent Epic**: PB18 - Student Quiz Practice & Instant Feedback
- **Assignee**: `Le Thi Thanh Nguyet` | **Component**: `QA / Testing` | **Estimate**: `20h` (5 SP) | **Priority**: `High`
- **Mô tả**: Viết unit test cho hàm tính điểm (trường hợp làm đúng hết, sai hết, bỏ trống một số câu) và test integration toàn bộ luồng tạo quiz -> làm bài -> nộp bài -> xem kết quả.
- **Acceptance Criteria (AC)**:
```text
- Bộ test tự động bao phủ 100% các nhánh logic tính điểm.
- Kiểm tra tính toàn vẹn dữ liệu khi nhiều sinh viên nộp bài cùng một thời điểm.
- Test suite tích hợp vào CI/CD pipeline.
```

---

## SPRINT 7 (17/11 - 30/11/2026) (Tổng ngân sách: 200h | 54 Story Points)

| Issue Key | Type | Summary | Assignee | Comp. | Est (h) | SP | Priority |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **SS-701** | `Story` | Xây dựng REST API Thống kê cho Giảng viên (Analytics Dashboard API) | **Le Van Nghia** | Backend | 24h | 5 | High |
| **SS-702** | `Story` | Thiết kế & Lập trình Giao diện Lecturer Analytics Dashboard (Biểu đồ trực quan) | **Le Thi Diem Trinh** | Frontend | 26h | 8 | High |
| **SS-703** | `Task` | Tinh chỉnh RAG Pipeline: Tối ưu Chunking, Reranking & Triệt tiêu ảo giác | **Le Thanh Tam** | AI / RAG | 24h | 8 | Highest |
| **SS-704** | `Task` | Tối ưu hóa hiệu năng API & Vector Search (Indexing, Connection Pooling) | **Le Thanh Tam** | Backend | 22h | 5 | High |
| **SS-705** | `Story` | Xây dựng trang Admin System Health: Giám sát tài nguyên & Quota LLM | **Le Van Nghia** | Backend | 20h | 5 | Medium |
| **SS-706** | `Task` | Kiểm thử bảo mật & Phân quyền (RBAC Penetration Testing, SQL Injection) | **Le Van Nghia** | QA / Testing | 18h | 5 | Highest |
| **SS-707** | `Task` | Kiểm thử hồi quy toàn diện End-to-End (E2E Test) trên toàn bộ hệ thống | **Le Thi Thanh Nguyet** | QA / Testing | 24h | 8 | Highest |
| **SS-708** | `Task` | Kiểm thử tương thích trình duyệt (Cross-Browser) và Responsive Design | **Kieu Minh Thu** | QA / Testing | 22h | 5 | Medium |
| **SS-709** | `Task` | Đánh giá khả năng chịu tải nhẹ (Load Test) cho đồng thời 20-30 người dùng | **Le Thanh Tam** | QA / Testing | 20h | 5 | High |

#### Chi tiết Acceptance Criteria từng Task trong Sprint 7:

##### **[SS-701] Xây dựng REST API Thống kê cho Giảng viên (Analytics Dashboard API)**
- **Parent Epic**: PB19 - Lecturer Course Analytics
- **Assignee**: `Le Van Nghia` | **Component**: `Backend` | **Estimate**: `24h` (5 SP) | **Priority**: `High`
- **Mô tả**: Phát triển các endpoints tổng hợp dữ liệu: GET `/api/v1/courses/{id}/analytics` trả về tổng số câu hỏi sinh viên đã hỏi, danh sách tài liệu được tra cứu nhiều nhất, điểm trung bình các bài quiz.
- **Acceptance Criteria (AC)**:
```text
- Câu lệnh truy vấn SQL tổng hợp (Aggregations) tối ưu, không làm chậm database.
- Bảo vệ tính riêng tư: dữ liệu được ẩn danh, không làm lộ tin nhắn riêng tư của từng sinh viên.
- Dữ liệu trả về có cấu trúc sẵn sàng cho việc vẽ biểu đồ.
```

##### **[SS-702] Thiết kế & Lập trình Giao diện Lecturer Analytics Dashboard (Biểu đồ trực quan)**
- **Parent Epic**: PB19 - Lecturer Course Analytics
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Frontend` | **Estimate**: `26h` (8 SP) | **Priority**: `High`
- **Mô tả**: Xây dựng màn hình Dashboard dành cho Giảng viên sử dụng Recharts: Biểu đồ cột thể hiện mức độ tra cứu theo từng chương, biểu đồ tròn phân bố điểm quiz và danh sách các chủ đề khó sinh viên hay hỏi.
- **Acceptance Criteria (AC)**:
```text
- Giao diện đồ họa chuyên nghiệp, có tooltip tương tác khi rê chuột vào biểu đồ.
- Bộ lọc theo mốc thời gian (7 ngày qua, 30 ngày qua, toàn khóa học).
- Giúp giảng viên nắm bắt ngay được phần kiến thức sinh viên đang gặp khó khăn.
```

##### **[SS-703] Tinh chỉnh RAG Pipeline: Tối ưu Chunking, Reranking & Triệt tiêu ảo giác**
- **Parent Epic**: PB20 - RAG Benchmark Evaluation
- **Assignee**: `Le Thanh Tam` | **Component**: `AI / RAG` | **Estimate**: `24h` (8 SP) | **Priority**: `Highest`
- **Mô tả**: Thực hiện thí nghiệm với các kích thước chunk (500, 800, 1000 ký tự) và overlap (100, 150, 200 ký tự); thử nghiệm bộ lọc cross-encoder hoặc similarity threshold để nâng cao độ chính xác truy xuất.
- **Acceptance Criteria (AC)**:
```text
- Giảm tỉ lệ ảo giác (Hallucination Rate) xuống dưới mức cam kết $\le 5\%$.
- Nâng cao Recall@3 trên bộ dữ liệu thực tế.
- Ghi chép chi tiết kết quả so sánh các tham số vào tài liệu kỹ thuật.
```

##### **[SS-704] Tối ưu hóa hiệu năng API & Vector Search (Indexing, Connection Pooling)**
- **Parent Epic**: PB20 - RAG Benchmark Evaluation
- **Assignee**: `Le Thanh Tam` | **Component**: `Backend` | **Estimate**: `22h` (5 SP) | **Priority**: `High`
- **Mô tả**: Cấu hình HNSW index trong pgvector / ChromaDB để tăng tốc tìm kiếm vector; thiết lập SQLAlchemy AsyncEngine với connection pool size hợp lý và bổ sung Redis/In-memory caching cho các truy vấn môn học.
- **Acceptance Criteria (AC)**:
```text
- Tốc độ truy vấn vector giảm xuống còn $\le 120\text{ms}$ khi nạp 10,000 vectors.
- API danh sách môn học và tài liệu phản hồi dưới $100\text{ms}$.
- Không bị leak kết nối database khi có nhiều request đồng thời.
```

##### **[SS-705] Xây dựng trang Admin System Health: Giám sát tài nguyên & Quota LLM**
- **Parent Epic**: PB02 - Admin User & Role Management
- **Assignee**: `Le Van Nghia` | **Component**: `Backend` | **Estimate**: `20h` (5 SP) | **Priority**: `Medium`
- **Mô tả**: Xây dựng API và giao diện cho Admin theo dõi tình trạng server: kết nối PostgreSQL, kết nối Vector DB, dung lượng ổ đĩa lưu trữ file PDF và thống kê số lượng token/chi phí API LLM đã dùng.
- **Acceptance Criteria (AC)**:
```text
- Hiển thị trạng thái màu Xanh (Healthy) / Đỏ (Degraded) của các dịch vụ phụ trợ.
- Biểu đồ theo dõi số lượt request API theo ngày.
- Cảnh báo khi dung lượng lưu trữ hoặc quota API sắp vượt ngưỡng.
```

##### **[SS-706] Kiểm thử bảo mật & Phân quyền (RBAC Penetration Testing, SQL Injection)**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Van Nghia` | **Component**: `QA / Testing` | **Estimate**: `18h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Thực hiện rà soát lỗ hổng bảo mật: kiểm tra injection trên các câu truy vấn, kiểm tra việc truy cập tài nguyên trái phép bằng cách sửa ID môn học/tài liệu trên URL, kiểm tra token tampering.
- **Acceptance Criteria (AC)**:
```text
- 100% endpoint được bảo vệ đúng quyền theo ma trận RBAC.
- Bịt kín các lỗi truy cập chéo (IDOR - Insecure Direct Object References).
- Lập báo cáo kết quả đánh giá bảo mật (Security Audit Report).
```

##### **[SS-707] Kiểm thử hồi quy toàn diện End-to-End (E2E Test) trên toàn bộ hệ thống**
- **Parent Epic**: PB20 - RAG Benchmark Evaluation
- **Assignee**: `Le Thi Thanh Nguyet` | **Component**: `QA / Testing` | **Estimate**: `24h` (8 SP) | **Priority**: `Highest`
- **Mô tả**: Thực hiện kiểm thử thông suốt từ đầu đến cuối cho cả 3 roles: Giảng viên tạo môn -> Upload giáo trình -> Sinh viên vào lớp -> Đọc tài liệu -> Chat hỏi đáp AI -> Làm bài Quiz -> Giảng viên xem Analytics.
- **Acceptance Criteria (AC)**:
```text
- Toàn bộ quy trình diễn ra trơn tru không phát sinh lỗi nghiêm trọng (Critical/High bug).
- Tất cả các lỗi giao diện phát hiện trong quá trình test được ghi nhận và fix triệt để.
- Bảng ma trận truy xuất nguồn gốc yêu cầu (Traceability Matrix) đạt 100% bao phủ FR01-FR20.
```

##### **[SS-708] Kiểm thử tương thích trình duyệt (Cross-Browser) và Responsive Design**
- **Parent Epic**: PB04 - Course Enrollment & Document Viewer
- **Assignee**: `Kieu Minh Thu` | **Component**: `QA / Testing` | **Estimate**: `22h` (5 SP) | **Priority**: `Medium`
- **Mô tả**: Kiểm tra hiển thị và chức năng của website trên các trình duyệt phổ biến: Google Chrome, Microsoft Edge, Mozilla Firefox và Safari; kiểm tra co giãn màn hình trên Laptop, Tablet và Mobile.
- **Acceptance Criteria (AC)**:
```text
- Giao diện hiển thị nhất quán, không bị tràn viền hay lỗi font trên tất cả trình duyệt kiểm thử.
- Menu điều hướng co giãn linh hoạt (Hamburger menu trên màn hình nhỏ).
- Lập danh sách kết quả kiểm thử tương thích thiết bị.
```

##### **[SS-709] Đánh giá khả năng chịu tải nhẹ (Load Test) cho đồng thời 20-30 người dùng**
- **Parent Epic**: PB20 - RAG Benchmark Evaluation
- **Assignee**: `Le Thanh Tam` | **Component**: `QA / Testing` | **Estimate**: `20h` (5 SP) | **Priority**: `High`
- **Mô tả**: Sử dụng công cụ kiểm thử tải (Locust hoặc k6) để mô phỏng 20-30 sinh viên đồng thời truy cập website, tải tài liệu và gửi câu hỏi hỏi đáp đến server.
- **Acceptance Criteria (AC)**:
```text
- Server duy trì ổn định, không bị crash hoặc tràn bộ nhớ RAM.
- Tỉ lệ request lỗi $\le 1\%$.
- Thời gian phản hồi trung bình của hệ thống dưới tải trọng vẫn nằm trong ngưỡng chấp nhận.
```

---

## SPRINT 8 (01/12 - 05/12/2026) (Tổng ngân sách: 100h | 28 Story Points)

| Issue Key | Type | Summary | Assignee | Comp. | Est (h) | SP | Priority |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **SS-801** | `Task` | Chạy toàn bộ Benchmark RAG trên 75 câu hỏi ground-truth, trích xuất báo cáo số liệu | **Le Thanh Tam** | AI / RAG | 16h | 5 | Highest |
| **SS-802** | `Task` | Đóng gói toàn bộ ứng dụng bằng Docker Compose (FastAPI, React, Postgres, VectorDB) | **Le Van Nghia** | DevOps | 18h | 5 | Highest |
| **SS-803** | `Task` | Triển khai thử nghiệm hệ thống lên VPS/Cloud Server, cấu hình Nginx & SSL | **Le Van Nghia** | DevOps | 12h | 3 | High |
| **SS-804** | `Task` | Hoàn thiện tài liệu kỹ thuật SRS, SAD và Hướng dẫn sử dụng chuẩn CMU | **Le Thanh Tam** | Documentation | 18h | 5 | Highest |
| **SS-805** | `Task` | Tổng hợp Báo cáo kết quả kiểm thử (Test Report) & Đánh giá thực nghiệm RAG | **Le Thi Thanh Nguyet** | QA / Testing | 16h | 5 | High |
| **SS-806** | `Task` | Biên tập Slide thuyết trình bảo vệ đồ án và quay video Demo kịch bản tương tác | **Le Thi Diem Trinh** | Documentation | 12h | 3 | High |
| **SS-807** | `Task` | Tổng duyệt thuyết trình thử (Dry Run) trước Hội đồng cùng GVHD TS. Hong Soon Goo | **Le Thanh Tam** | Management | 8h | 2 | Highest |

#### Chi tiết Acceptance Criteria từng Task trong Sprint 8:

##### **[SS-801] Chạy toàn bộ Benchmark RAG trên 75 câu hỏi ground-truth, trích xuất báo cáo số liệu**
- **Parent Epic**: PB20 - RAG Benchmark Evaluation
- **Assignee**: `Le Thanh Tam` | **Component**: `AI / RAG` | **Estimate**: `16h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Chạy script kiểm thử benchmark tự động trên tập 75 câu hỏi chuẩn đối với 5-10 giáo trình đại diện; tính toán và ghi nhận chính thức các chỉ số: Recall@K, Answer Correctness, Citation Accuracy, Hallucination Rate, End-to-End Latency.
- **Acceptance Criteria (AC)**:
```text
- Đạt các chỉ tiêu cam kết trong Proposal: Recall@K $\ge 85\%$, Citation Accuracy $\ge 90\%$, Hallucination $\le 5\%$, Latency $\le 4.0\text{s}$.
- Xuất kết quả ra file bảng biểu CSV/Excel phục vụ trực tiếp cho báo cáo tốt nghiệp.
```

##### **[SS-802] Đóng gói toàn bộ ứng dụng bằng Docker Compose (FastAPI, React, Postgres, VectorDB)**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Van Nghia` | **Component**: `DevOps` | **Estimate**: `18h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Viết `Dockerfile` cho Backend và Frontend; cấu hình file `docker-compose.yml` tích hợp sẵn các service: backend-api, frontend-web, postgres-db, chromadb/pgvector và volume dữ liệu.
- **Acceptance Criteria (AC)**:
```text
- Chỉ cần chạy lệnh duy nhất `docker-compose up -d` là toàn bộ hệ thống tự động khởi động và sẵn sàng hoạt động.
- Image kích thước tối ưu (multi-stage build), bảo mật biến môi trường bằng file `.env`.
- Viết hướng dẫn triển khai rõ ràng trong README.md.
```

##### **[SS-803] Triển khai thử nghiệm hệ thống lên VPS/Cloud Server, cấu hình Nginx & SSL**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Van Nghia` | **Component**: `DevOps` | **Estimate**: `12h` (3 SP) | **Priority**: `High`
- **Mô tả**: Thuê/cấu hình máy chủ đám mây (Cloud VPS), cài đặt Docker, cấu hình Nginx làm Reverse Proxy, mở port và kích hoạt chứng chỉ bảo mật HTTPS miễn phí qua Let's Encrypt / Certbot.
- **Acceptance Criteria (AC)**:
```text
- Website hoạt động trực tuyến qua domain/IP với giao thức bảo mật HTTPS an toàn.
- API Backend và Frontend giao tiếp thông suốt không bị lỗi CORS.
- Tốc độ tải trang ổn định khi truy cập từ mạng ngoài.
```

##### **[SS-804] Hoàn thiện tài liệu kỹ thuật SRS, SAD và Hướng dẫn sử dụng chuẩn CMU**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Thanh Tam` | **Component**: `Documentation` | **Estimate**: `18h` (5 SP) | **Priority**: `Highest`
- **Mô tả**: Tổng hợp và hoàn thiện toàn bộ bộ tài liệu học thuật theo quy định khoa CMU: Software Requirements Specification (SRS), Software Architecture Document (SAD), User Guide cho SV và GV.
- **Acceptance Criteria (AC)**:
```text
- Tài liệu định dạng chuẩn font, canh lề theo hướng dẫn khoa.
- Đầy đủ sơ đồ kiến trúc hệ thống, sơ đồ tuần tự (Sequence Diagram), sơ đồ cơ sở dữ liệu (ERD).
- Đầy đủ mục kiểm soát liêm chính học thuật và đạo đức AI.
```

##### **[SS-805] Tổng hợp Báo cáo kết quả kiểm thử (Test Report) & Đánh giá thực nghiệm RAG**
- **Parent Epic**: PB20 - RAG Benchmark Evaluation
- **Assignee**: `Le Thi Thanh Nguyet` | **Component**: `QA / Testing` | **Estimate**: `16h` (5 SP) | **Priority**: `High`
- **Mô tả**: Viết tài liệu Test Summary Report: thống kê số lượng test cases đã chạy, tỉ lệ pass/fail, danh sách bug đã sửa, và biểu đồ so sánh kết quả thực nghiệm RAG giữa các mô hình.
- **Acceptance Criteria (AC)**:
```text
- Báo cáo rõ ràng, số liệu minh bạch, có dẫn chứng bảng điểm thực nghiệm.
- Đối chiếu chi tiết với các tiêu chí phi chức năng (NFR01-NFR10).
- Đính kèm phụ lục các câu hỏi benchmark mẫu.
```

##### **[SS-806] Biên tập Slide thuyết trình bảo vệ đồ án và quay video Demo kịch bản tương tác**
- **Parent Epic**: PB10 - Student AI Chat Interface
- **Assignee**: `Le Thi Diem Trinh` | **Component**: `Documentation` | **Estimate**: `12h` (3 SP) | **Priority**: `High`
- **Mô tả**: Thiết kế bộ Slide PowerPoint thuyết trình đẹp mắt, chuyên nghiệp cho buổi bảo vệ Capstone 1; quay và dựng video Demo dài 3-5 phút quay lại toàn bộ các tính năng nổi bật của SmartStudy.
- **Acceptance Criteria (AC)**:
```text
- Slide súc tích, làm nổi bật được tính phức tạp kỹ thuật và điểm sáng tạo của giải pháp RAG kèm trích dẫn.
- Video Demo có thuyết minh rõ ràng các tình huống sử dụng thực tế của Sinh viên và Giảng viên.
- Slide tuân thủ mẫu chuẩn của chương trình CMU.
```

##### **[SS-807] Tổng duyệt thuyết trình thử (Dry Run) trước Hội đồng cùng GVHD TS. Hong Soon Goo**
- **Parent Epic**: PB01 - User Registration, Login & RBAC
- **Assignee**: `Le Thanh Tam` | **Component**: `Management` | **Estimate**: `8h` (2 SP) | **Priority**: `Highest`
- **Mô tả**: Toàn bộ 5 thành viên trong nhóm tham gia buổi thuyết trình thử nội bộ; phân chia thời gian trình bày cho từng thành viên, chuẩn bị trước các câu hỏi phản biện của hội đồng và tiếp thu ý kiến của mentor.
- **Acceptance Criteria (AC)**:
```text
- Đúng thời gian quy định của buổi bảo vệ (20 phút thuyết trình + 10 phút demo/Q&A).
- Bản demo trực tiếp chạy mượt mà, không gặp lỗi runtime.
- Nhóm tự tin trả lời các câu hỏi về kiến trúc phần mềm, quy trình Scrum và kỹ thuật RAG.
```

---
