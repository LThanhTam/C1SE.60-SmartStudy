# HƯỚNG DẪN CÀI ĐẶT VÀ KHỞI CHẠY HỆ THỐNG SMARTSTUDY AI (SS-APLA)
> **Đồ án Capstone 1 (CMU-SE 450) – Nhóm C1SE.60 – Đại học Duy Tân**  
> *Đề tài: AI-Powered Learning Assistant Based on Course Materials*

---

## 1. YÊU CẦU MÔI TRƯỜNG CÀI ĐẶT (PREREQUISITES)

Trước khi chạy dự án, máy tính của thành viên cần cài đặt sẵn 2 phần mềm sau:

1. **Python 3.10 trở lên** (Khuyến nghị 3.11 hoặc 3.12):
   - Tải tại: [https://www.python.org/downloads/](https://www.python.org/downloads/)
   - ⚠️ **LƯU Ý RẤT QUAN TRỌNG KHI CÀI ĐẶT:** Khi mở file cài Python, bắt buộc phải tích chọn vào ô:  
     ☑️ **`Add python.exe to PATH`** (nằm ở góc dưới cùng của màn hình cài đặt).

2. **Node.js 18 trở lên** (Bao gồm npm):
   - Tải bản LTS tại: [https://nodejs.org/](https://nodejs.org/)
   - Cài đặt theo mặc định (Next -> Next -> Finish).

---

## 2. KHỞI CHẠY SIÊU NHANH BẰNG 1-CLICK (KHUYẾN NGHỊ CHO NHÓM)

Dự án đã được tích hợp sẵn các file script tự động hóa hoàn toàn (.bat):

### 🔹 Bước 1: Cài đặt thư viện tự động (Chỉ làm 1 lần đầu tiên)
- Trong thư mục chính của dự án, nhấp đúp chuột vào file:
  📁 **`setup_env.bat`**
- File này sẽ tự động:
  - Kiểm tra Python và Node.js trên máy bạn.
  - Tự tạo môi trường ảo Python `venv/` riêng biệt cho dự án.
  - Cài đặt đầy đủ các thư viện Backend trong `backend/requirements.txt` (FastAPI, PyMuPDF, ChromaDB, SQLAlchemy, Pytest...).
  - Chạy `npm install` để cài toàn bộ thư viện Frontend (React, Tailwind, Lucide Icons...).

### 🔹 Bước 2: Khởi chạy toàn bộ hệ thống
- Sau khi `setup_env.bat` chạy xong, nhấp đúp chuột vào file:
  🚀 **`start_all.bat`**
- Hệ thống sẽ tự động mở 2 cửa sổ:
  1. Cửa sổ **Backend FastAPI**: chạy tại `http://127.0.0.1:8000`
  2. Cửa sổ **Frontend React Vite**: chạy tại `http://127.0.0.1:5173`
  3. Tự động mở trình duyệt web đưa bạn vào thẳng trang chủ ứng dụng!

---

## 3. KHỞI CHẠY THỦ CÔNG BẰNG DÒNG LỆNH (TERMINAL / CMD)

Nếu bạn muốn chạy riêng từng phần qua Visual Studio Code hoặc Terminal:

### 🖥️ Khởi động Backend (FastAPI):
```bash
# 1. Đi vào thư mục backend
cd backend

# 2. Tạo và kích hoạt môi trường ảo (nếu chưa có)
python -m venv venv
venv\Scripts\activate

# 3. Cài đặt thư viện
pip install -r requirements.txt

# 4. Chạy server uvicorn
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
* API Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
* Kiểm tra trạng thái: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

### 💻 Khởi động Frontend (React + Vite):
```bash
# 1. Đi vào thư mục frontend
cd frontend

# 2. Cài đặt thư viện (nếu chưa có node_modules)
npm install

# 3. Chạy giao diện dev server
npm run dev -- --host 127.0.0.1 --port 5173
```
* Giao diện người dùng: [http://127.0.0.1:5173/](http://127.0.0.1:5173/)

---

## 4. TÀI KHOẢN ĐĂNG NHẬP MẪU ĐỂ TEST & DEMO

Hệ thống đã nạp sẵn cơ sở dữ liệu `smartstudy.db` với đầy đủ môn học, tài liệu PDF và 3 tài khoản mẫu:

| Vai trò (Role) | Email đăng nhập | Mật khẩu | Quyền hạn & Tính năng chính |
| :--- | :--- | :---: | :--- |
| **Sinh viên (Student)** | `student1@duytan.edu.vn` | `Password@123` | Vào môn học `CMU-SE 450`, Chatbot RAG có trích dẫn số trang, làm bài trắc nghiệm Quiz. |
| **Giảng viên (Lecturer)** | `lecturer1@duytan.edu.vn` | `Password@123` | Tạo môn học mới, upload tài liệu PDF giáo trình, tạo đề Quiz tự động. |
| **Quản trị viên (Admin)** | `admin@smartstudy.edu.vn` | `Admin@123456` | Quản trị người dùng (kích hoạt/khóa tài khoản, phân quyền Role). |

---

## 5. KỊCH BẢN TRẢI NGHIỆM CÁC TÍNH NĂNG CHÍNH (DEMO SCENARIOS)

### 🎯 Kịch bản 1: Trải nghiệm Chatbot RAG & Trích dẫn nguồn (Trọng tâm Sprint 5)
1. Đăng nhập với tài khoản **Sinh viên** (`student1@duytan.edu.vn` / `Password@123`).
2. Tại trang Dashboard, chọn môn học **`CMU-SE 450: Capstone Project 1 - Kỹ thuật phần mềm`**.
3. Bấm vào nút màu xanh tím: **"Trợ lý AI Môn học"**.
4. Khung chat hiện ra, bạn có thể bấm vào các gợi ý có sẵn hoặc gõ câu hỏi:
   - *"Product Owner và Scrum Master có vai trò gì trong Scrum?"*
   - *"Yêu cầu chức năng và phi chức năng khác nhau như thế nào?"*
5. **Quan sát kết quả**:
   - Câu trả lời được stream từng chữ theo thời gian thực (Server-Sent Events).
   - Cuối câu trả lời xuất hiện **Citation Badge**: `[Software_Engineering_Requirements_CMU.pdf - Trang 2]`.
   - **Click vào Citation Badge**: Một thanh trượt bên phải (Side Drawer) sẽ mở ra hiển thị nguyên văn đoạn trích xuất bài giảng gốc kèm độ tương đồng Cosine.
   - Thử nghiệm câu hỏi ngoài phạm vi (chống ảo giác): Hỏi *"Thủ đô của nước Pháp là gì?"* $\rightarrow$ Hệ thống từ chối trả lời: *"Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này."*

### 🎯 Kịch bản 2: Ôn tập trắc nghiệm thông minh (Practice Quiz)
1. Trong môn học `CMU-SE 450`, bấm vào nút: **"Ôn tập Trắc nghiệm (Quiz)"**.
2. Chọn bài Quiz có sẵn gồm 5 câu hỏi trắc nghiệm kiến thức môn học.
3. Làm bài và bấm **"Nộp bài & Chấm điểm"**.
4. Hệ thống chấm điểm ngay lập tức, hiển thị câu đúng/sai và giải thích chi tiết nguồn gốc đáp án tại trang bài giảng nào.

### 🎯 Kịch bản 3: Giảng viên Upload tài liệu PDF bài giảng
1. Đăng nhập tài khoản **Giảng viên** (`lecturer1@duytan.edu.vn` / `Password@123`).
2. Vào môn học $\rightarrow$ chọn mục **"Tài liệu bài giảng"** $\rightarrow$ bấm **"Tải lên PDF"**.
3. Chọn một file PDF bài giảng bất kỳ trên máy bạn.
4. Hệ thống sẽ tự động bóc tách text từng trang (PyMuPDF), cắt đoạn (Chunking) và sinh vector ChromaDB.

---

## 6. CHẠY BỘ KIỂM THỬ TỰ ĐỘNG (AUTOMATED TEST SUITE)

Để chứng minh chất lượng phần mềm đạt chuẩn CMU trước Mentor, bạn có thể chạy bộ 28 bài test tự động:
```bash
cd backend
pytest tests/
```
**Kết quả cam kết**: `28 passed in ~10s (100% SUCCESS)` bao gồm kiểm thử RBAC bảo mật, Ingestion PDF, RAG Retrieval, Citation Mapping, Anti-Hallucination và kiểm thử tải đồng thời.

---

## 7. XỬ LÝ CÁC VẤN ĐỀ THƯỜNG GẶP (TROUBLESHOOTING)

1. **Lỗi `'python' is not recognized as an internal or external command`**:
   - Nguyên nhân: Bạn chưa tích chọn "Add Python to PATH" khi cài Python.
   - Cách khắc phục: Gỡ Python ra cài lại và nhớ tích chọn ô `Add python.exe to PATH`.

2. **Lỗi `'npm' is not recognized`**:
   - Nguyên nhân: Máy tính chưa cài Node.js.
   - Cách khắc phục: Vào [https://nodejs.org/](https://nodejs.org/) tải bản LTS và cài đặt.

3. **Lỗi cổng 8000 hoặc 5173 đã bị ứng dụng khác chiếm dụng (Port in use)**:
   - Cách khắc phục: Tắt các ứng dụng chạy ngầm đang chiếm cổng hoặc khởi động lại máy tính.

---
*Nếu gặp bất kỳ khó khăn nào trong quá trình chạy, hãy liên hệ ngay với Team Leader Lê Thanh Tâm để được hỗ trợ kỹ thuật trực tiếp!*
