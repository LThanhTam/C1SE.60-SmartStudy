# SmartStudy AI (SS-APLA) — Hướng Dẫn Triển Khai Production & Kịch Bản Bảo Vệ Hội Đồng

> **Môn học:** CMU-SE 450 — Capstone Project 1 (Đại học Duy Tân)  
> **Kiến trúc:** FastAPI + Python 3.12 + React 19/TypeScript + PostgreSQL 16 + ChromaDB 1.5 + Nginx Reverse Proxy  

---

## 1. Kiến trúc Triển khai Production

```mermaid
flowchart LR
    User["Trình duyệt / Hội đồng"] -->|HTTP 80 / HTTPS 443| Nginx["Nginx 1.27 Reverse Proxy\n(React 19 SPA + SSE off-buffering + 30M Upload)"]
    Nginx -->|"/api/* (REST, SSE, PDF Range)"| Backend["FastAPI + Gunicorn\n(UvicornWorker x2, non-root)"]
    Backend -->|"SQLAlchemy ORM\n(ACID + 13 bảng + RAGConfig)"| Postgres[("PostgreSQL 16 Alpine\nvolume: pg_data")]
    Backend -->|"HTTP Client :8000\n(course_id isolation)"| Chroma[("ChromaDB 1.5 Server\nvolume: chroma_data")]
    Backend -->|"PyMuPDF Extract & Render"| Uploads[("PDF Storage /app/uploads\nvolume: uploads_data")]
```

---

## 2. Hướng Dẫn Triển Khai VPS Ubuntu 22.04 / 24.04 (Từ Đầu)

### Bước 1: Cài đặt Docker Engine & Docker Compose v2
```bash
sudo apt-get update && sudo apt-get install -y ca-certificates curl gnupg git
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt-get update && sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo usermod -aG docker "$USER" && newgrp docker
```

### Bước 2: Clone mã nguồn và cấu hình `.env.production`
```bash
git clone <YOUR_GITHUB_REPO_URL> SmartStudy
cd SmartStudy

cp .env.production.example .env.production
# Tạo khóa JWT ngẫu nhiên 64 ký tự hex
openssl rand -hex 32
```

Mở `.env.production` và cập nhật tối thiểu các biến bắt buộc:
- `SECRET_KEY`: dán chuỗi 64 ký tự hex vừa tạo.
- `POSTGRES_PASSWORD`: đặt mật khẩu mạnh cho PostgreSQL (khớp trong cả `POSTGRES_PASSWORD` và `DATABASE_URL`).
- `BACKEND_CORS_ORIGINS`: thêm domain thật (VD: `https://smartstudy.yourdomain.edu.vn`).
- `LLM_PROVIDER`: đặt `gemini` (kèm `GEMINI_API_KEY`) hoặc `openai` (kèm `OPENAI_API_KEY`), hoặc `mock` nếu chạy demo offline hoàn toàn.

### Bước 3: Build & Khởi chạy toàn bộ Container Production
```bash
docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
docker compose -f docker-compose.prod.yml ps
```

Kiểm tra trạng thái khỏe mạnh của cả 4 container (`postgres`, `chromadb`, `backend`, `frontend` đều `healthy` / `running`):
```bash
curl -s http://localhost/api/v1/health | python3 -m json.tool
```

### Bước 4: Nạp dữ liệu học thuật & kiểm định nhất quán 3 lớp
```bash
# Nạp toàn bộ tài khoản, 3 môn học, 8 PDF thật, lịch sử chat và bài Quiz mẫu
docker compose -f docker-compose.prod.yml exec backend python scripts/seed_defense_data.py --reset

# Kiểm tra khớp 100% giữa PostgreSQL <-> ChromaDB <-> uploads/
docker compose -f docker-compose.prod.yml exec backend python scripts/check_data_consistency.py --strict
```

### Bước 5: Chạy Pre-Flight Check tự động trên VPS vừa dựng
```bash
python3 scripts/preflight_check.py --base-url http://localhost
```
> Kết quả kỳ vọng: **`RESULT: ALL 8/8 CHECKS PASSED — READY FOR DEPLOY & DEFENSE`**.

### Bước 6: Bật HTTPS (SSL Miễn phí) & Sao lưu Tự động
**Cách A — Certbot (khi VPS có IP Public & Domain):**
1. Cài Certbot trên host: `sudo apt-get install -y certbot && sudo certbot certonly --standalone -d smartstudy.yourdomain.edu.vn`
2. Bỏ comment cổng `443:443` và mount `/etc/letsencrypt:/etc/letsencrypt:ro` trong `docker-compose.prod.yml`, đồng thời bỏ comment khối `server { listen 443 ssl http2; ... }` trong `deploy/nginx/default.conf`.
3. Khởi động lại Nginx: `docker compose -f docker-compose.prod.yml restart frontend`.

**Cách B — Cloudflare Tunnel (nhanh, không cần mở port firewall):**
```bash
# Cài cloudflared trên host và trỏ tunnel tới http://localhost:80
cloudflared tunnel --url http://localhost:80
```

**Lên lịch sao lưu hằng ngày (2:00 sáng) trước ngày bảo vệ:**
```bash
chmod +x scripts/backup.sh
# Chạy thử ngay 1 bản backup kiểm chứng:
./scripts/backup.sh
# Thêm crontab (crontab -e):
# 0 2 * * * cd /path/to/SmartStudy && ./scripts/backup.sh >> /var/log/smartstudy_backup.log 2>&1
```

---

## 3. Bảng Tài Khoản & Mã Ghi Danh Dùng Khi Bảo Vệ

Bộ dữ liệu mẫu gồm **15 tài khoản** (2 Admin, 3 Giảng viên, 10 Sinh viên CMU-SE K28), **3 môn học**, **8 tài liệu PDF thật đã lập chỉ mục**, **14 phiên RAG Chat**, **7 bộ đề Quiz (20–25 câu)** và **37 lượt nộp bài** trải đều cả 4 mức xếp loại:

| Vai trò | Email đăng nhập | Mật khẩu | Họ tên / Ghi chú Demo |
| :--- | :--- | :--- | :--- |
| **Admin (chính)** | `admin@duytan.edu.vn` | `Admin@123456` | Quản trị viên Hệ thống (Cấu hình RAG, Benchmark, Tài khoản) |
| **Admin (học vụ)** | `admin.academic@duytan.edu.vn` | `Admin@123456` | Phòng Đào tạo — Quản trị Học vụ |
| **Giảng viên (chính)** | `lecturer@duytan.edu.vn` | `Password@123` | `TS. Hong Soon Goo` — chủ nhiệm 3 môn học |
| **Giảng viên (phụ)** | `lecturer2@duytan.edu.vn` | `Password@123` | `ThS. Nguyễn Trung Thuận` |
| **Giảng viên (phụ)** | `lecturer3@duytan.edu.vn` | `Password@123` | `TS. Trần Kim Sanh` |
| **Sinh viên (chính)** | `student@duytan.edu.vn` | `Password@123` | `Lê Thanh Tâm` (`28211101234`) — **chưa** vào `CMU-SE 433` để demo nhập mã |
| **Sinh viên lớp (9 bạn khác)** | `nguyet.student@duytan.edu.vn`, `trinh.student@...`, `khang.student@...`, `huy.student@...`, `linh.student@...`, `bao.student@...`, `thao.student@...`, `nam.student@...`, `vy.student@duytan.edu.vn` | `Password@123` | Nhóm sinh viên `CMU-SE K28` (MSSV `28211102345`..`28211109123`) giúp bảng lớp & biểu đồ điểm phong phú |

| Mã môn học | Tên môn học | Mã ghi danh (6 ký tự) | Trạng thái với `student@duytan.edu.vn` |
| :--- | :--- | :--- | :--- |
| `CMU-SE 450` | Capstone Project 1 — Software Engineering | `SS450A` | Đã ghi danh (10 SV, 3 PDF, 3 đề Quiz, 19 lượt làm bài, Benchmark 55 câu) |
| `CMU-SE 403` | Software Architecture & Design | `SS403B` | Đã ghi danh (8 SV, 2 PDF, 2 đề Quiz, 10 lượt làm bài, Benchmark 15 câu) |
| `CMU-SE 433` | Software Process Quality Management | **`SS433C`** | **Chưa ghi danh** (7 SV đã học, 3 PDF, 2 đề Quiz, dùng demo nhập mã trực tiếp) |

---

## 4. Kịch Bản Demo 7 Phút Trước Hội Đồng

1. **[0:00 – 0:45] Tổng quan & Đăng nhập Sinh viên (`student@duytan.edu.vn`)**
   - Mở giao diện chính (Landing -> Đăng nhập không có widget chọn role tự do — role lấy từ JWT backend).
   - Trình bày 2 môn đã ghi danh (`CMU-SE 450`, `CMU-SE 403`).
   - Bấm **"Tham gia môn học"**, nhập mã sai -> hệ thống báo lỗi rõ ràng; nhập mã **`SS433C`** -> tham gia thành công môn `CMU-SE 433` và hiện ngay 3 tài liệu đã lập chỉ mục.

2. **[0:45 – 2:30] Hỏi đáp RAG SSE Streaming & Mở Trọn Trang PDF Gốc (`CMU-SE 450`)**
   - Chọn môn `CMU-SE 450`. Chỉ ra bảng **Tài liệu nguồn** bên trái hiển thị 3 PDF `Đã lập chỉ mục` (`pages` & `chunks`).
   - Hỏi câu bám sát tài liệu (hỗ trợ cả có dấu hoặc không dấu):
     - *"Product Owner trong mô hình Scrum có nhiệm vụ gì?"* hoặc *"Co che thu hoi JWT token bang token_version hoat dong nhu the nao?"*
   - Cho Hội đồng thấy phản hồi SSE stream mượt mà kèm badge `[1]`.
   - Bấm vào badge **`[1]`** -> mở Inspector bên phải -> mở **Citation Drawer**:
     - Chỉ rõ đoạn trích dẫn được highlight nguyên văn (`<mark>`) + điểm Cosine Similarity.
     - Chuyển tab **`Xem trọn trang PDF`**, bấm **`Ảnh trang (PyMuPDF)`** (hoặc giữ **`PDF gốc (Inline)`**), thử phóng to `125%`, bấm **`Trang sau`** / **`Trang trước`** và bật **`Toàn màn hình`**.
   - **Thử câu hỏi bẫy chống ảo giác:**
     - Nhập: *"Giá vàng SJC hôm nay tại Việt Nam là bao nhiêu?"*
     - Hệ thống kích hoạt Guardrail, hiển thị thông báo thiếu dữ kiện trong giáo trình và `0` trích dẫn bịa đặt.

3. **[2:30 – 4:15] Sinh Đề Quiz 20 Câu, Chấm Điểm & Cố Vấn Học Tập Cá Nhân Hóa**
   - Chuyển sang tab **Ôn luyện Quiz (Sinh viên)** trong môn `CMU-SE 450`:
     - Nhấn vào **Lịch sử làm bài** để cho Hội đồng thấy tiến bộ rõ rệt qua 5 lượt làm bài (`4.5` -> `6.0` -> `7.0` -> `8.5` -> `9.2/10`) kèm lộ trình gợi ý theo từng trang PDF.
     - Hoặc tạo nhanh 1 đề **20 câu (`Hỗn hợp`)**, trả lời nhanh vài câu đúng/sai rồi nộp -> xem điểm thang 10, xếp loại và phần **Cố vấn Học tập** chỉ rõ chủ đề yếu + tên file + số trang cần đọc lại.

4. **[4:15 – 5:45] Góc Nhìn Giảng Viên (`lecturer@duytan.edu.vn`): Upload Live & Thống kê Lớp**
   - Đăng xuất và đăng nhập `lecturer@duytan.edu.vn`.
   - Mở `CMU-SE 450` -> vào Quản lý tài liệu / bảng Nguồn -> kéo thả tải lên trực tiếp file **`demo_assets/sample_upload_lecture.pdf`** -> chỉ trong vài giây trạng thái chuyển `Đang xử lý...` -> `Đã lập chỉ mục (3 trang)`.
   - Chuyển sang **Thống kê học tập (Analytics)**: trình bày đầy đủ biểu đồ **Phân bố xếp loại** (cả 4 mức Xuất sắc / Khá / Trung bình / Cần ôn tập), biểu đồ **Xu hướng 12 lượt làm bài gần nhất**, **Top chủ đề lớp hay sai** và **Bảng xếp hạng tiến độ của 10 sinh viên**.

5. **[5:45 – 7:00] Góc Nhìn Admin (`admin@duytan.edu.vn`): Single Source of Truth & Live Benchmark 55 Câu**
   - Đăng nhập `admin@duytan.edu.vn`.
   - Vào **Cấu hình RAG** để cho thấy ngưỡng `Cosine = 0.50`, `Top-K = 4`, `Chunk Size = 600` đồng bộ toàn hệ thống.
   - Vào **RAG Benchmark** trên môn `CMU-SE 450` -> bấm **"Run Live Review"** (bộ chuẩn **55 câu** gồm 43 câu kiến thức trên 3 tài liệu + 12 câu bẫy):
     - Trình bày các chỉ số thực nghiệm (`Recall@4 >= 85%`, `Citation Accuracy >= 90%`, `Hallucination = 0%`, `Chặn câu bẫy = 100%`) và bảng log từng câu `[Q01]`..`[Q55_TRAP]`.

---

## 5. Checklist Dự Phòng & Xử Lý Sự Cố Trước Giờ Bảo Vệ

| Tình huống | Lệnh xử lý nhanh |
| :--- | :--- |
| **Reset sạch dữ liệu trước khi vào phòng bảo vệ** | `python backend/scripts/seed_defense_data.py --reset` (local) hoặc `docker compose -f docker-compose.prod.yml exec backend python scripts/seed_defense_data.py --reset` (Docker) |
| **Kiểm tra nhanh toàn luồng ngay trước khi demo** | `python scripts/preflight_check.py --base-url http://127.0.0.1:8000` (hoặc `http://localhost` nếu qua Nginx) |
| **Nghi ngờ lệch DB ↔ ChromaDB ↔ uploads/** | `python scripts/check_data_consistency.py --fix --strict` |
| **API Gemini/OpenAI bị hết quota hoặc mất mạng hội trường** | Đổi `LLM_PROVIDER=mock` trong `.env` / `.env.production` và restart backend (`docker compose -f docker-compose.prod.yml restart backend`) — chế độ `GroundedMockLLMService` trích xuất câu nguyên văn có trích dẫn `[1]` hoạt động 100% offline. |
| **Xem log lỗi realtime trên Server** | `docker compose -f docker-compose.prod.yml logs -f --tail=100 backend chromadb frontend` |
| **Khôi phục bản sao lưu `.tar.gz`** | Giải nén gói trong `backups/`, nạp lại SQL (`psql` hoặc copy `smartstudy.db`), giải nén `uploads_data` và `chroma_data`, rồi chạy `check_data_consistency.py --strict`. |
