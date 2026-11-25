# KẾ HOẠCH DỰ ÁN (PROJECT MANAGEMENT PLAN)
## DỰ ÁN: SMARTSTUDY AI – TRỢ LÝ HỌC TẬP THÔNG MINH DỰA TRÊN TÀI LIỆU MÔN HỌC
**Mã đồ án / Khóa**: CMU-SE 450 (Capstone Project 1)  
**Nhóm thực hiện**: C1SE.60 – Đại học Duy Tân (Chương trình tiên tiến CMU)  
**Giảng viên hướng dẫn (Mentor / Product Owner)**: TS. Hong Soon Goo  
**Thời gian thực hiện**: 25/08/2026 – 05/12/2026 (103 ngày / 15 tuần)  
**Tổng ngân sách nỗ lực (Total Effort)**: 1,500 person-hours  

---

## 1. TỔNG QUAN VÀ NHẬN DIỆN DỰ ÁN (PROJECT OVERVIEW)

### 1.1. Thông tin chung
* **Tên đề tài tiếng Anh**: SmartStudy AI – AI-Powered Learning Assistant Based on Course Materials
* **Tên đề tài tiếng Việt**: Trợ lý học tập thông minh dựa trên tài liệu môn học
* **Mô hình phát triển**: Agile / Scrum (8 Sprints, độ dài 14 ngày/sprint, riêng Sprint 8 là 5 ngày nghiệm thu)
* **Khách hàng / Stakeholders**: Sinh viên, Giảng viên bộ môn, Hội đồng phản biện Capstone CMU Duy Tân.

### 1.2. Danh sách thành viên và phân công vai trò (Team Members & Roles)
| STT | Họ và tên | Mã sinh viên | Email | Vai trò chính trong dự án |
| :---: | :--- | :---: | :--- | :--- |
| 1 | **Lê Thanh Tâm** | 29200250783 | lethanhtam2k5@gmail.com | **Project Leader / Scrum Master / AI & Backend Engineer** |
| 2 | **Lê Văn Nghĩa** | 29211153918 | Nghia0743@gmail.com | **Backend Developer / Database & DevOps Engineer** |
| 3 | **Lê Thị Diễm Trinh** | 29209256873 | lethidiemtrinh7799@gmail.com | **Frontend Developer / UI/UX Designer** |
| 4 | **Lê Thị Thanh Nguyệt** | 29201155172 | thanhnguyet2204@gmail.com | **Frontend Developer / QA & Test Engineer** |
| 5 | **Kiều Minh Thư** | 29200250783 | kmt14112004@gmail.com | **Frontend Developer / QA & Test Engineer** |

---

## 2. MỤC TIÊU DỰ ÁN (SMART OBJECTIVES) & CHỈ SỐ ĐO LƯỜNG (KPIs)

1. **Mục tiêu 1 (Hệ thống MVP hoàn chỉnh)**: Triển khai ứng dụng web SmartStudy hỗ trợ 3 nhóm vai trò: Sinh viên (Student), Giảng viên (Lecturer), Quản trị viên (Admin) với phân quyền RBAC và luồng quản lý môn học, tài liệu hoàn chỉnh trước tuần 12.
2. **Mục tiêu 2 (Pipeline RAG tự chủ kỹ thuật)**: Xây dựng và kiểm thử pipeline RAG (Retrieval-Augmented Generation) hoàn chỉnh do nhóm tự kiểm soát các khâu: Text extraction, Chunking, Embedding vector, Top-K Similarity Search, và Grounded Prompting.
3. **Mục tiêu 3 (Hỏi đáp kèm trích dẫn nguồn & chống ảo giác)**: Cung cấp tính năng hỏi đáp thông minh có trích dẫn chính xác đến từng trang tài liệu (Document & Page-level Citations), đồng thời phát hiện và phản hồi khi tài liệu không chứa đủ thông tin để trả lời (Insufficient Information Handling).
4. **Mục tiêu 4 (Đánh giá định lượng chất lượng RAG)**: Xây dựng bộ dữ liệu benchmark chuẩn gồm 50–100 câu hỏi ground-truth và đo lường định lượng các chỉ số kỹ thuật:
   * **Recall@K (K=3..5)**: $\ge 85\%$
   * **Citation Accuracy (Độ chính xác trích dẫn)**: $\ge 90\%$
   * **Hallucination Rate (Tỉ lệ ảo giác / thông tin sai lệch)**: $\le 5\%$
   * **End-to-End Latency (Thời gian phản hồi hỏi đáp)**: $\le 4.0$ giây.
5. **Mục tiêu 5 (Tính năng hỗ trợ học tập)**: Cung cấp tính năng tự động tạo Quiz trắc nghiệm ôn tập từ tài liệu và chấm điểm giải thích chi tiết.

---

## 3. PHẠM VI DỰ ÁN (PROJECT SCOPE)

### 3.1. Trong phạm vi (In-Scope - Core MVP)
* **Xác thực & Phân quyền**: Đăng ký, đăng nhập JWT, phân quyền 3 roles (Admin, Lecturer, Student).
* **Quản lý Môn học & Tài liệu**: Tạo course, sinh mã tham gia, tải lên PDF tài liệu bài giảng/giáo trình (giới hạn tối đa 50MB/file).
* **Xử lý tài liệu (Ingestion)**: Trích xuất text và lưu trữ metadata số trang (pypdf/pdfplumber), Recursive Character Chunking (500–1000 ký tự, overlap 100–200 ký tự).
* **Vector Storage & Retrieval**: Lưu vector vào ChromaDB / PostgreSQL pgvector, truy vấn Top-K cosine similarity có lọc theo `course_id`.
* **Grounded AI Q&A**: System prompt bắt buộc dựa trên context tài liệu, tạo câu trả lời tự nhiên kèm highlight citation badge dẫn về trang nguồn.
* **Xử lý câu hỏi ngoài phạm vi**: Phát hiện độ tương đồng thấp và hiển thị thông báo "Tài liệu môn học hiện tại không đủ thông tin để trả lời".
* **Lịch sử hội thoại**: Lưu trữ và quản lý các phiên chat theo từng môn học.
* **Trắc nghiệm ôn tập (Quiz)**: Sinh câu hỏi trắc nghiệm tự động theo tài liệu và chấm điểm kèm giải thích.

### 3.2. Ngoài phạm vi (Out-of-Scope)
* Không tự huấn luyện LLM hoặc Embedding model từ đầu (sử dụng pre-trained API).
* Không xây dựng vector database engine hoặc PDF parser engine từ đầu.
* Không cam kết độ chính xác với tài liệu PDF scan dạng hình ảnh chất lượng thấp (không có text layer) trong giai đoạn MVP (ưu tiên tài liệu PDF có text layer chuẩn).

---

## 4. CẤU TRÚC PHÂN RÃ CÔNG VIỆC (WORK BREAKDOWN STRUCTURE - WBS)

* **1.0 Quản lý dự án & Quy trình (Project Management)**
  * 1.1 Khởi tạo dự án, lập Project Proposal & Presentation bảo vệ
  * 1.2 Thiết lập Scrum artifacts (Product Backlog, Sprint Backlogs, Burndown Chart)
  * 1.3 Tổ chức Daily Standup, Sprint Planning, Sprint Review & Retrospective
* **2.0 Nghiên cứu & Thử nghiệm RAG (RAG Pilot & Core Engine)**
  * 2.1 PDF Ingestion: Trích xuất text, lọc nhiễu, mapping số trang
  * 2.2 Chunking Module: Cấu hình chunk size, overlap, chunk metadata schema
  * 2.3 Embedding Client: Tích hợp API OpenAI/Gemini Embeddings, batching & rate-limit
  * 2.4 Vector Database: Thiết lập schema, chỉ mục HNSW/IVFFlat trong pgvector / ChromaDB
  * 2.5 Retrieval & Prompting: Similarity threshold, Top-K reranking, Grounded System Prompt
  * 2.6 Citation Engine: Trích xuất và đối soát citation metadata
  * 2.7 RAG Evaluation Suite: Benchmark script, đo lường Recall@K, Latency, Accuracy
* **3.0 Phát triển Backend & Cơ sở dữ liệu (FastAPI & PostgreSQL)**
  * 3.1 Thiết kế ERD & dựng PostgreSQL migrations (SQLAlchemy / Alembic)
  * 3.2 API Auth & User Management (JWT, bcrypt, RBAC middleware)
  * 3.3 API Course & Enrollment Management
  * 3.4 API Document Ingestion & Background Task Processing (Celery / BackgroundTasks)
  * 3.5 API Chat Stream & History Persistence
  * 3.6 API Quiz Generation & Scoring
* **4.0 Phát triển Giao diện người dùng (React & TypeScript)**
  * 4.1 Thiết kế hệ thống Design System (Tailwind CSS, UI Components)
  * 4.2 Module Đăng ký / Đăng nhập / Profile
  * 4.3 Dashboard Khóa học & Trình xem tài liệu PDF tích hợp
  * 4.4 Giao diện AI Chatbot thông minh: Markdown, Math formula, Citation badge click preview
  * 4.5 Giao diện làm bài trắc nghiệm (Quiz interface) & xem kết quả
  * 4.6 Dashboard phân tích cho Giảng viên (Lecturer Analytics)
* **5.0 Đảm bảo chất lượng & Triển khai (QA, Testing & DevOps)**
  * 5.1 Viết Unit Tests & Integration Tests (Pytest, Vitest)
  * 5.2 Xây dựng bộ test RAG Ground-Truth (75 câu hỏi)
  * 5.3 Đóng gói Docker Compose (Backend, Frontend, PostgreSQL, ChromaDB)
  * 5.4 Soạn thảo tài liệu kỹ thuật: Software Requirements Specification (SRS), Software Architecture Document (SAD), Báo cáo cuối kỳ.

---

## 5. LỊCH TRÌNH 8 SPRINT CHI TIẾT (SPRINT SCHEDULE & MILESTONES)

| Sprint | Thời gian | Trọng tâm công việc | Deliverables chính | Ngân sách giờ | Trạng thái |
| :---: | :---: | :--- | :--- | :---: | :---: |
| **Sprint 1** | 25/08 – 07/09/2026 | **RAG Pilot – Core Feasibility** | Pipeline trích xuất PDF, Chunking metadata, Embedding & Vector store chạy thử nghiệm thành công | 200h | **Hoàn thành** (196h) |
| **Sprint 2** | 08/09 – 21/09/2026 | **RAG Retrieval, Citation & Evaluation** | Thuật toán Top-K retrieval, Grounded Prompting, Citation parser, Bộ test benchmark 75 câu hỏi | 200h | **Hoàn thành** (202h) |
| **Sprint 3** | 22/09 – 05/10/2026 | **Core System & Authentication** | Database PostgreSQL, REST API Auth JWT, Phân quyền RBAC, Admin UI quản lý user | 200h | **Đang thực hiện** (185h) |
| **Sprint 4** | 06/10 – 19/10/2026 | **Course & Document Management** | API/UI Quản lý môn học, upload PDF tài liệu, trigger Ingestion tự động, PDF viewer | 200h | Dự kiến |
| **Sprint 5** | 20/10 – 02/11/2026 | **RAG Integration & AI Chat** | Tích hợp hoàn chỉnh Backend RAG với Web Chat UI, Citation Drawer, Streaming response | 200h | Dự kiến |
| **Sprint 6** | 03/11 – 16/11/2026 | **Quiz & Learning Support Features** | Module AI sinh câu hỏi Quiz trắc nghiệm, Giao diện làm bài kiểm tra & chấm điểm tự động | 200h | Dự kiến |
| **Sprint 7** | 17/11 – 30/11/2026 | **Testing, RAG Improvement & Administration** | Kiểm thử End-to-End, tinh chỉnh hiệu năng RAG, Lecturer Analytics Dashboard | 200h | Dự kiến |
| **Sprint 8** | 01/12 – 05/12/2026 | **Final Evaluation, Deployment & Submission** | Chạy benchmark nghiệm thu cuối, đóng gói Docker, hoàn thiện báo cáo và Slide thuyết trình | 100h | Dự kiến |
| **TỔNG** | **15 Tuần** | | | **1,500h** | |

---

## 6. MA TRẬN PHÂN CÔNG TRÁCH NHIỆM (RACI MATRIX)

* **R (Responsible)**: Người trực tiếp thực hiện công việc.
* **A (Accountable)**: Người chịu trách nhiệm phê duyệt và kết quả cuối cùng (Leader).
* **C (Consulted)**: Người được tham vấn chuyên môn hoặc đóng góp ý kiến.
* **I (Informed)**: Người được thông báo tiến độ.

| Hạng mục công việc / Giai đoạn | Lê Thanh Tâm (Leader) | Lê Văn Nghĩa | Lê Thị Diễm Trinh | Lê Thị Thanh Nguyệt | Kiều Minh Thư |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Quản lý Sprint, Backlog, Điều phối | **A / R** | C | C | C | C |
| Nghiên cứu kiến trúc RAG, Chunking, Prompting | **A / R** | R | C | I | I |
| Xây dựng Vector DB & Embedding Integration | **A / R** | R | I | I | I |
| Thiết kế Cơ sở dữ liệu PostgreSQL & Migrations | C | **A / R** | I | I | I |
| Xây dựng REST API (FastAPI) & Auth RBAC | A | **R** | C | I | I |
| Thiết kế giao diện UI/UX (Figma, Tailwind) | C | I | **A / R** | C | C |
| Lập trình Giao diện Web (React + TypeScript) | C | I | **A / R** | R | R |
| Xây dựng Chatbot UI & Citation Preview Drawer | C | I | **A / R** | R | R |
| Soạn thảo Test Case, Chạy kiểm thử tự động | A | C | I | **R** | **R** |
| Xây dựng Dataset 75 câu hỏi Benchmark RAG | **A / R** | C | I | R | R |
| Đo lường số liệu RAG (Recall, Accuracy, Latency) | **A / R** | R | I | R | R |
| Đóng gói Docker & Triển khai hệ thống | A | **R** | I | I | I |

---

## 7. QUẢN LÝ RỦI RO (RISK MANAGEMENT MATRIX)

| Mã | Rủi ro tiềm ẩn | Mức độ | Khả năng | Tác động dự án | Biện pháp phòng ngừa & Ứng phó |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **RS01** | Độ chính xác truy xuất RAG thấp do tài liệu phức tạp hoặc nhiều bảng biểu | Cao | Trung bình | Câu trả lời AI sai lệch, không đúng nội dung môn học | Thử nghiệm RecursiveChunker kết hợp giữ nguyên metadata số trang; lọc threshold cosine $\ge 0.65$; ưu tiên tài liệu text-based chuẩn. |
| **RS02** | Mô hình LLM sinh thông tin ảo giác (hallucination) | Cao | Trung bình | Làm sai lệch kiến thức môn học của sinh viên | Thiết kế System Prompt grounding nghiêm ngặt (Answer strictly using context); fallback về thông báo "Không đủ dữ liệu" khi context thiếu. |
| **RS03** | Trích xuất citation sai số trang hoặc trích dẫn nguồn giả | Trung bình | Thấp | Mất tính minh bạch và độ tin cậy học thuật | Mapping trực tiếp citation từ chunk metadata trả về trong Top-K; cấm LLM tự bịa ra số trang không có trong context. |
| **RS04** | Vượt giới hạn chi phí / Rate-limit của API Embedding & LLM | Trung bình | Cao | Block tiến độ kiểm thử và phát triển | Tích hợp cơ chế cache vector theo MD5 hash nội dung; batching 50 chunks/request; sử dụng model có chi phí tối ưu (Gemini 1.5 Flash / GPT-4o-mini). |
| **RS05** | Trễ tiến độ do phạm vi mở rộng (Scope creep) | Cao | Thấp | Không hoàn thành sản phẩm trước tuần bảo vệ | Đóng băng phạm vi Core MVP (RAG Q&A + Citation); các tính năng Quiz/Analytics chỉ kích hoạt khi Core RAG đã vượt qua benchmark. |

---

## 8. TIÊU CHUẨN HOÀN THÀNH (DEFINITION OF DONE - DoD)

Một User Story chỉ được đánh dấu là **Done** khi thỏa mãn toàn bộ các điều kiện sau:
1. **Source Code**: Đã hoàn thiện mã nguồn, tuân thủ Clean Code và quy ước định dạng (PEP8 cho Python, ESLint/Prettier cho TypeScript).
2. **Review & Version Control**: Tạo Pull Request trên GitHub, được ít nhất 1 thành viên review và phê duyệt; không có merge conflict.
3. **Acceptance Criteria (AC)**: Đã thỏa mãn 100% các tiêu chí chấp nhận được định nghĩa trong Product Backlog.
4. **Testing**: Đã viết Unit Test / Integration Test tương ứng; tỉ lệ pass test đạt 100%.
5. **RAG Specific**: Nếu thuộc module RAG, câu trả lời bắt buộc phải kèm nguồn trích dẫn hợp lệ và vượt qua bài test kiểm tra ảo giác.
6. **Documentation**: Đã cập nhật Swagger API Docs (FastAPI docs) và ghi chú kỹ thuật liên quan.

---

## 9. QUY TRÌNH PHỐI HỢP VÀ BÁO CÁO (COMMUNICATION PLAN)

* **Daily Standup**: 15 phút mỗi ngày (hoặc online qua Discord/Zalo) trả lời 3 câu hỏi: Hôm qua làm gì? Hôm nay làm gì? Có gặp khó khăn/blocker gì không?
* **Sprint Planning & Review**: 2 tuần một lần vào đầu và cuối mỗi Sprint.
* **Họp báo cáo với Mentor (TS. Hong Soon Goo)**: Báo cáo định kỳ hàng tuần/2 tuần kèm theo số liệu thực nghiệm, nhật ký tiến độ Scrum và bản demo chạy thực tế.
