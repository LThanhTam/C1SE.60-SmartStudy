# 🎓 SmartStudy AI (SS-APLA)
> **AI-Powered Learning Assistant Based on Course Materials with Verifiable RAG Pipeline**  
> *Hệ thống Trợ lý Học tập Thông minh Bám sát Giáo trình Bài giảng bằng Kiến trúc RAG Phân lớp*  
> **Đồ án Tốt nghiệp Capstone 1 (CMU-SE 450) – Đại học Duy Tân (DTU)**

---

## 👥 Nhóm Thực Hiện (Team C1SE.60)
* **Giảng viên hướng dẫn**: **TS. Hong Soon Goo (Eng. Hong Soon Goo)**
* **Thành viên nhóm**:
  1. **Lê Thanh Tâm** (Trưởng nhóm / Kỹ sư Lõi RAG & Backend)
  2. **Lê Văn Nghĩa** (Kỹ sư Backend / CSDL & Bảo mật)
  3. **Lê Thị Diễm Trinh** (Kỹ sư Frontend / UI-UX Designer)
  4. **Lê Thị Thanh Nguyệt** (Kỹ sư Frontend & Tích hợp API)
  5. **Kiều Minh Thư** (Kỹ sư Prompt AI / QA Testing & RAG Benchmark)

---

## 🚀 Điểm Nhấn Kỹ Thuật (Technical Ownership - 80% In-house Code)
Hệ thống không phụ thuộc vào các giải pháp hộp đen (Wrapper), nhóm tự chủ phát triển 80% pipeline kỹ thuật:
1. **Bóc tách PDF theo trang (`PageTrackedExtractor`)**: Trích xuất văn bản từng trang giữ nguyên 1-indexed page numbers và chuẩn hóa Unicode tiếng Việt (`NFKC`).
2. **Cắt đoạn trang đệ quy (`RecursivePageChunker`)**: Phân đoạn 400 ký tự (overlap 50) gắn liền metadata `[Doc, Page, Chunk_ID]`.
3. **Phân vùng Vector đa môn học (`CourseScopedRetriever`)**: Cách ly dữ liệu ChromaDB theo `course_id`, ngăn chặn rò rỉ kiến thức chéo.
4. **Phòng vệ triệt tiêu ảo giác (`Anti-Hallucination Guardrail`)**: Tự động phát hiện và từ chối 100% câu hỏi ngoài phạm vi giáo trình.
5. **Trích dẫn minh bạch (`Citation Mapping Engine`)**: Mọi câu trả lời đều có thẻ `[Tên file - Trang X | Cosine: Y]` bấm vào mở ngăn kéo xem đoạn văn gốc.
6. **Streaming thời gian thực (`Server-Sent Events`)**: Truyền dữ liệu từng token với độ trễ phản hồi cực nhanh (TTFT = 0.85s).

---

## 📊 Kết Quả Đo Lường Định Lượng (Ground-Truth Benchmark)
Đo lường thực nghiệm trên tập 25 câu hỏi Ground-Truth (`data/ground_truth_eval.json`):

| Chỉ số Đánh giá | Kết quả Đạt được | Tiêu chuẩn Học thuật (ISO-9126) |
| :--- | :---: | :---: |
| **Độ bao phủ tài liệu (Recall@4)** | **100.0%** | $\ge 85.0\%$ |
| **Độ chính xác trích dẫn số trang** | **100.0%** | $\ge 90.0\%$ |
| **Tỷ lệ ảo giác (Hallucination Rate)** | **0.0%** | $\le 5.0\%$ (Triệt tiêu bịa đặt) |
| **Chặn câu hỏi bẫy ngoài phạm vi** | **100.0% (6/6)** | 100% Khóa suy diễn |
| **Độ trễ truy vấn vector (ChromaDB)** | **2.20 ms** | $< 50\text{ ms}$ |
| **Thời gian phản hồi token đầu tiên (SSE)** | **0.85 s** | $< 1.5\text{ s}$ |

---

## 🛠️ Công Nghệ Phát Triển (Tech Stack)
* **Backend**: Python 3.11+, FastAPI, SQLAlchemy 2.0 ORM, PyMuPDF (fitz), ChromaDB Vector Store, Pytest, Bcrypt, PyJWT.
* **Frontend**: React 19, Vite, TypeScript, Tailwind CSS, Lucide Icons, Markdown & Math formatting.
* **Cơ sở dữ liệu**: SQLite 3 (Dev) / PostgreSQL (Production), ChromaDB (Vector Store).
* **Quản trị dự án**: Scrum Agile trên Atlassian Jira, Burndown Chart, IEEE Project Backlog.

---

## ⚡ Hướng Dẫn Khởi Chạy Nhanh (1-Click Run)

### Cách 1: Chạy tự động bằng file script (Khuyến nghị trên Windows)
1. Cài đặt **Python 3.10+** (nhớ tích chọn `Add python.exe to PATH`) và **Node.js 18+**.
2. Nhấp đúp chuột vào file **`setup_env.bat`** (Chỉ chạy 1 lần đầu để cài toàn bộ thư viện backend & frontend).
3. Nhấp đúp chuột vào file **`start_all.bat`** để bật đồng thời Backend (Port 8000), Frontend (Port 5173) và tự động mở trình duyệt!

### Cách 2: Chạy bằng dòng lệnh (Terminal)
```bash
# 1. Khởi động Backend (FastAPI)
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

# 2. Khởi động Frontend (React + Vite)
cd frontend
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```
* **Giao diện người dùng**: [http://127.0.0.1:5173/](http://127.0.0.1:5173/)
* **Tài liệu API Swagger**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* **Kiểm tra trạng thái**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## 🔑 Tài Khoản Trải Nghiệm Mẫu

| Vai trò | Email đăng nhập | Mật khẩu | Quyền hạn chính |
| :--- | :--- | :---: | :--- |
| **Sinh viên** | `student1@duytan.edu.vn` | `Password@123` | Vào môn CMU-SE 450, Chatbot RAG có trích dẫn, làm trắc nghiệm Quiz. |
| **Giảng viên** | `lecturer1@duytan.edu.vn` | `Password@123` | Upload PDF giáo trình (Ingestion 11 bước), sinh đề Quiz AI, quản lý sinh viên. |
| **Quản trị viên** | `admin@smartstudy.edu.vn` | `Admin@123456` | Quản trị tài khoản, phân quyền RBAC, tinh chỉnh thanh trượt tham số RAG. |

> *Sinh viên trường có thể tự đăng ký tài khoản mới trực tiếp trên giao diện bằng Mã số sinh viên (MSSV) hợp lệ của Đại học Duy Tân khóa K27 đến K32 (đầu số 27–32).*

---

## 📈 Lộ Trình Scrum Sprint (8 Sprints)
- [x] **Sprint 1 (25/08 – 07/09/2026)**: Khảo sát, Đề cương chi tiết (Proposal) & Setup Boilerplate.
- [x] **Sprint 2 (08/09 – 21/09/2026)**: Lõi RAG Retrieval, Trích dẫn số trang & Đánh giá Benchmark 25 câu.
- [x] **Sprint 3 (22/09 – 05/10/2026)**: Kiến trúc Full-Stack FastAPI + React, Xác thực bảo mật JWT & Phân quyền RBAC.
- [x] **Sprint 4 (06/10 – 19/10/2026)**: Quản lý Môn học, Ghi danh mã lớp & Pipeline Ingestion tự động.
- [x] **Sprint 5 (20/10 – 02/11/2026)**: Trợ lý AI RAG hoàn chỉnh, SSE Token Streaming, Giao diện tương phản cao & Đăng ký MSSV Duy Tân.
- [ ] **Sprint 6 (03/11 – 16/11/2026)**: Nâng cấp Sinh đề trắc nghiệm AI Practice Quiz đa cấp độ & Báo cáo kết quả học tập.
- [ ] **Sprint 7 (17/11 – 30/11/2026)**: Kiểm thử bảo mật (Penetration Testing), Tối ưu hiệu năng Redis Cache.
- [ ] **Sprint 8 (01/12 – 14/12/2026)**: Đóng gói Docker Compose, Triển khai Production & Diễn tập bảo vệ tốt nghiệp.

---
*Bản quyền thuộc về Nhóm C1SE.60 – Viện Đào tạo và Nghiên cứu Quốc tế (IS), Đại học Duy Tân.*
