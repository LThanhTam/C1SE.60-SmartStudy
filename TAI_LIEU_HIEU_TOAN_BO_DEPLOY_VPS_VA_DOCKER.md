# Tài Liệu Hiểu Toàn Bộ Quá Trình Deploy Lên VPS và Docker

> **Mục tiêu tài liệu:** Giúp bạn hiểu **từ gốc đến ngọn** toàn bộ kiến thức và quy trình đưa một ứng dụng Web/AI từ máy cá nhân (`localhost`) lên môi trường Production thật trên **VPS** bằng **Docker, Docker Compose, Nginx và HTTPS (SSL)**.  
> **Liên hệ thực tế:** Mọi khái niệm đều được minh họa trực tiếp bằng cấu hình thật của dự án **SmartStudy AI** (`smartstudydtu.online`).

---

## Mục Lục

1. [Bức tranh tổng thể: Chuyện gì xảy ra khi người dùng mở Web?](#1-bức-tranh-tổng-thể-chuyện-gì-xảy-ra-khi-người-dùng-mở-web)
2. [Hiểu đúng về VPS (Virtual Private Server)](#2-hiểu-đúng-về-vps-virtual-private-server)
3. [Hiểu sâu về Docker: Image, Container, Dockerfile, Volume & Network](#3-hiểu-sâu-về-docker-image-container-dockerfile-volume--network)
4. [Docker Compose: Nhạc trưởng điều phối nhiều Container](#4-docker-compose-nhạc-trưởng-điều-phối-nhiều-container)
5. [Domain, DNS, Nginx Reverse Proxy & Chứng chỉ SSL (HTTPS)](#5-domain-dns-nginx-reverse-proxy--chứng-chỉ-ssl-https)
6. [Quy trình Deploy chuẩn từ A → Z (Step-by-Step)](#6-quy-trình-deploy-chuẩn-từ-a--z-step-by-step)
7. [Quy trình Cập nhật Code mới (CI/CD & Update trên VPS)](#7-quy-trình-cập-nhật-code-mới-cicd--update-trên-vps)
8. [Vận hành thực tế (Day-2 Operations), Backup & Xử lý lỗi kinh điển](#8-vận-hành-thực-tế-day-2-operations-backup--xử-lý-lỗi-kinh-điển)
9. [Bộ câu hỏi thường gặp khi Bảo vệ Đồ án / Phỏng vấn](#9-bộ-câu-hỏi-thường-gặp-khi-bảo-vệ-đồ-án--phỏng-vấn)

---

## 1. Bức tranh tổng thể: Chuyện gì xảy ra khi người dùng mở Web?

Khi bạn gõ `https://smartstudydtu.online` trên trình duyệt, một yêu cầu (request) sẽ đi qua chuỗi các thành phần sau trước khi trả về giao diện hoặc câu trả lời AI:

```mermaid
flowchart TD
    User["👤 Người dùng (Trình duyệt)"] -->|"1. Tra cứu tên miền"| DNS["🌐 DNS (smartstudydtu.online → IP VPS)"]
    User -->|"2. Gửi HTTPS (Port 443)"| Firewall["🛡️ Firewall VPS (UFW: mở 22, 80, 443)"]
    Firewall -->|"3. Docker Port Mapping (443:443)"| Nginx["🚦 Container: smartstudy-frontend\n(Nginx 1.27 + React SPA)"]

    Nginx -->|"4a. File tĩnh (HTML/JS/CSS)"| User
    Nginx -->|"4b. Proxy /api/* (mạng nội bộ smartstudy_net)"| Backend["⚙️ Container: smartstudy-backend\n(FastAPI + Gunicorn/Uvicorn)"]

    Backend -->|"5a. Truy vấn SQL (postgres:5432)"| Postgres[("🗄️ Container: smartstudy-postgres\nPostgreSQL 16")]
    Backend -->|"5b. Tìm vector ngữ nghĩa (chromadb:8000)"| Chroma[("🧠 Container: smartstudy-chromadb\nChromaDB 1.5")]
    Backend -->|"5c. Đọc/ghi PDF (/app/uploads)"| Uploads[("📁 Volume: uploads_data")]
    Backend -->|"5d. Gọi API sinh câu trả lời"| LLM["☁️ Gemini / OpenAI API"]

    Postgres -.->|"Lưu bền vững"| VolPG[("💾 Volume: pg_data")]
    Chroma -.->|"Lưu bền vững"| VolChroma[("💾 Volume: chroma_data")]
```

### Ví dụ ẩn dụ để nhớ ngay lập tức
Nếu coi việc triển khai hệ thống giống như **mở một nhà hàng**:
- **VPS**: Mảnh đất / tòa nhà bạn thuê có địa chỉ cụ thể (IP Public) và điện nước (CPU, RAM, ổ cứng) hoạt động 24/7.
- **DNS**: Tấm biển chỉ đường / danh bạ giúp khách nhớ tên nhà hàng (`smartstudydtu.online`) thay vì phải nhớ tọa độ IP (`103.x.x.x`).
- **Docker Container**: Từng căn phòng độc lập đã được đóng gói sẵn nội thất (phòng Bếp = Backend, phòng Kho thực phẩm = PostgreSQL, phòng Thư viện = ChromaDB, quầy Lễ tân = Nginx/Frontend). Mang sang mảnh đất khác chỉ việc đặt xuống là chạy y hệt.
- **Docker Compose**: Bản thiết kế tổng thể quy định nhà hàng có mấy phòng, phòng nào mở cửa trước, đường hành lang nối giữa các phòng thế nào.
- **Nginx (Reverse Proxy)**: Nhân viên lễ tân đứng ngoài cửa duy nhất (cổng 80/443). Khách hỏi menu thì đưa ngay (React tĩnh), khách gọi món thì chuyển đơn vào bếp (FastAPI). Khách **không bao giờ** được tự ý đi thẳng vào kho thực phẩm (PostgreSQL).
- **Docker Volume**: Két sắt dữ liệu đặt ngoài các căn phòng. Dù bạn đập phòng xây lại (rebuild container), đồ trong két sắt (database, file PDF) vẫn còn nguyên.
- **SSL/HTTPS (Let's Encrypt)**: Kênh giao tiếp có mã hóa và dấu mộc xác thực, tránh bị nghe lén hoặc giả mạo trên đường truyền.

---

## 2. Hiểu đúng về VPS (Virtual Private Server)

### 2.1. VPS là gì?
**VPS** là một máy chủ ảo chạy hệ điều hành Linux (phổ biến nhất là **Ubuntu 22.04 / 24.04 LTS**), được chia từ một máy chủ vật lý lớn. Khác với máy laptop cá nhân:
- Có **IP Public cố định** (mọi người trên Internet đều truy cập được).
- Hoạt động **24/7** không tắt máy.
- Không có giao diện chuột/cửa sổ (GUI); bạn điều khiển hoàn toàn qua dòng lệnh bằng giao thức **SSH**.

### 2.2. Kết nối và làm chủ VPS cơ bản
Từ máy Windows (PowerShell/Terminal), bạn kết nối vào VPS bằng lệnh:
```bash
ssh root@<IP_VPS>
# Hoặc dùng user thường có quyền sudo (an toàn hơn):
ssh ubuntu@<IP_VPS>
```

### 2.3. Tường lửa (Firewall - UFW) trên VPS
Nguyên tắc vàng bảo mật server là **chỉ mở đúng những cổng cần thiết**:
- **Port 22 (SSH)**: Để bạn điều khiển server từ xa.
- **Port 80 (HTTP)**: Để trình duyệt truy cập ban đầu, chuyển hướng sang HTTPS và cho Certbot xác thực tên miền.
- **Port 443 (HTTPS)**: Cổng chính phục vụ người dùng có mã hóa SSL.
- **Tất cả các cổng khác (5432 PostgreSQL, 8000 FastAPI/ChromaDB...)**: **KHÔNG mở ra Internet**.

```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

### 2.4. Tài nguyên VPS & Quản lý RAM
VPS thường có RAM giới hạn (ví dụ 4GB RAM). Nếu một dịch vụ AI/Database bị rò rỉ bộ nhớ, Linux sẽ kích hoạt **OOM Killer** (Out-Of-Memory Killer) và giết ngẫu nhiên tiến trình làm sập web.  
Trong dự án SmartStudy (`docker-compose.prod.yml`), mỗi container đều được đặt trần bộ nhớ (`mem_limit`) rất khoa học:
| Container | Giới hạn RAM (`mem_limit`) | Vai trò |
| :--- | :--- | :--- |
| `smartstudy-postgres` | `512m` | Cơ sở dữ liệu quan hệ (13 bảng) |
| `smartstudy-chromadb` | `896m` | Cơ sở dữ liệu Vector (lưu embedding) |
| `smartstudy-backend` | `1280m` | FastAPI + PyMuPDF + xử lý RAG |
| `smartstudy-frontend` | `192m` | Nginx phục vụ file tĩnh & Reverse Proxy |
| **Tổng tối đa** | **~2.88 GB** | Chạy mượt mà trên VPS 4GB RAM (còn dư cho OS) |

---

## 3. Hiểu sâu về Docker: Image, Container, Dockerfile, Volume & Network

### 3.1. Tại sao phải dùng Docker?
Trước khi có Docker, khi deploy lên VPS bạn phải cài tay Python 3.12, Node.js 22, PostgreSQL 16, ChromaDB, Nginx... lên thẳng hệ điều hành VPS. Rất dễ gặp câu nói kinh điển: *"Ở máy em chạy được mà lên server bị lỗi!"* do lệch phiên bản thư viện hoặc xung đột môi trường.

**Docker giải quyết triệt để vấn đề này** bằng cách đóng gói **Code + Runtime (Python/Node) + Thư viện hệ thống** vào một khối cô lập gọi là **Container**.

### 3.2. Phân biệt 3 khái niệm cốt lõi
1. **Dockerfile**: Tập tin văn bản chứa "công thức nấu ăn" (từng bước cài đặt để tạo ra Image).
2. **Docker Image**: "Khuôn đúc" hay "bản chụp bất biến" được build ra từ Dockerfile (ví dụ: `postgres:16-alpine` hoặc image `smartstudy-backend`).
3. **Docker Container**: "Thực thể đang chạy" được tạo ra từ Image (giống mối quan hệ giữa `Class` và `Object` trong lập trình hướng đối tượng).

---

### 3.3. Giải phẫu `backend/Dockerfile` trong dự án SmartStudy
Hãy đọc từng kỹ thuật chuẩn Production được dùng trong `SmartStudy/backend/Dockerfile`:

```dockerfile
FROM python:3.12-slim                  # 1. Base image nhẹ (~130MB thay vì ~1GB)

ENV PYTHONDONTWRITEBYTECODE=1 \        # 2. Không tạo file .pyc rác, đẩy log ra màn hình ngay
    PYTHONUNBUFFERED=1

WORKDIR /app                           # 3. Đặt thư mục làm việc bên trong container

# 4. Cài thư viện OS tối thiểu (curl cho healthcheck, libpq5 cho PostgreSQL)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl libpq5 && rm -rf /var/lib/apt/lists/*

# 5. TẬN DỤNG LAYER CACHE: Copy requirements.txt và cài thư viện TRƯỚC khi copy code
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 6. BẢO MẬT NON-ROOT: Tạo user thường 'appuser', không chạy app bằng quyền root
RUN groupadd -r app && useradd -r -g app -d /app -s /sbin/nologin appuser

COPY app ./app
COPY scripts ./scripts
COPY docker-entrypoint.sh /app/docker-entrypoint.sh

# 7. Xóa ký tự xuống dòng Windows (\r), cấp quyền chạy và phân quyền cho appuser
RUN sed -i 's/\r$//' /app/docker-entrypoint.sh && \
    chmod +x /app/docker-entrypoint.sh && \
    mkdir -p /app/data/chroma_db /app/uploads && \
    chown -R appuser:app /app

USER appuser                           # 8. Chuyển sang chạy bằng appuser
EXPOSE 8000                            # 9. Khai báo cổng nội bộ container lắng nghe

# 10. Tự kiểm tra sức khỏe mỗi 15 giây
HEALTHCHECK --interval=15s --timeout=5s --start-period=25s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

ENTRYPOINT ["/app/docker-entrypoint.sh"]
```

**Tại sao bước 5 (Layer Caching) lại cực kỳ quan trọng?**  
Docker build từng dòng thành các lớp (layer) và lưu cache. Nếu bạn sửa code trong `app/`, Docker thấy `requirements.txt` không đổi nên **bỏ qua bước `pip install`**, giúp build lại chỉ mất vài giây thay vì vài phút!

**Vai trò của `docker-entrypoint.sh`:**  
Thay vì chạy thẳng server, script khởi động này làm 4 việc theo đúng thứ tự mỗi khi container bật lên:
1. Kiểm tra bảo mật biến môi trường (`validate_runtime_security()` — chặn khởi động nếu `SECRET_KEY` yếu).
2. Khởi tạo bảng Database & cấu hình RAG mặc định (`python -m app.initial_data`).
3. Nếu `AUTO_SEED_ON_EMPTY=true` và DB chưa có môn học nào thì tự nạp dữ liệu mẫu.
4. Khởi chạy **Gunicorn** với `UvicornWorker` (`exec gunicorn app.main:app -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --timeout 300`). Dùng `exec` để Gunicorn giữ PID 1, nhận tín hiệu tắt nhẹ nhàng (`SIGTERM`) từ Docker.

---

### 3.4. Giải phẫu Multi-Stage Build trong `frontend/Dockerfile`
Đây là kỹ thuật rất hay được hỏi khi bảo vệ đồ án / phỏng vấn:

```dockerfile
# === GIAI ĐOẠN 1 (Builder): Dùng Node.js 22 để biên dịch React + TypeScript ===
FROM node:22-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci                             # Cài đúng phiên bản trong package-lock.json
COPY . .
ARG VITE_API_URL=/api/v1               # Truyền biến lúc build (React chạy trên trình duyệt)
ENV VITE_API_URL=${VITE_API_URL}
RUN npm run build                      # Xuất ra thư mục /app/dist (HTML, CSS, JS thuần)

# === GIAI ĐOẠN 2 (Production): Chỉ lấy Nginx siêu nhẹ để phục vụ file tĩnh ===
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**Lợi ích của Multi-Stage Build:**
- Node.js và thư mục `node_modules` nặng hàng trăm MB chỉ cần lúc **build**.
- Giai đoạn 2 **chỉ copy thư mục `dist/`** sang `nginx:1.27-alpine`, bỏ lại toàn bộ Node.js và mã nguồn gốc TypeScript.
- Kết quả: Image cực nhẹ (~45MB), khởi động trong 1 giây, và không lộ mã nguồn/công cụ thừa trong container production.

---

### 3.5. Docker Volume (Lưu trữ dữ liệu bền vững)
Container có tính **tạm thời (ephemeral)**: nếu container bị xóa hoặc tạo lại, mọi file ghi bên trong filesystem của container sẽ **biến mất**.

Để dữ liệu sống sót qua mọi lần restart/rebuild, Docker dùng 2 cơ chế gắn dữ liệu:
1. **Named Volumes** (Docker tự quản lý trên ổ cứng VPS tại `/var/lib/docker/volumes/`):
   - `pg_data:/var/lib/postgresql/data` → Lưu toàn bộ bảng Database PostgreSQL.
   - `chroma_data:/data` → Lưu toàn bộ vector index của ChromaDB.
   - `uploads_data:/app/uploads` → Lưu các file PDF giảng viên đã tải lên.
2. **Bind Mounts** (Gắn trực tiếp một file/thư mục trên VPS vào container):
   - `./deploy/nginx/default.conf:/etc/nginx/conf.d/default.conf:ro` → Gắn cấu hình Nginx ở chế độ **chỉ đọc (`:ro`)**. Nhờ đó khi đổi sang HTTPS, chỉ cần đổi cấu hình mà không cần build lại image!
   - `/etc/letsencrypt:/etc/letsencrypt:ro` → Chia sẻ chứng chỉ SSL từ VPS vào cho Nginx đọc.

---

### 3.6. Docker Network (Mạng nội bộ)
Trong `docker-compose.prod.yml`, cả 4 container cùng tham gia một mạng ảo riêng tên là `smartstudy_net` (`driver: bridge`).

**Điều kỳ diệu của Docker Internal DNS:**
- Bên trong `smartstudy_net`, các container gọi nhau bằng **tên service** thay vì địa chỉ IP hay `localhost`:
  - Backend kết nối PostgreSQL qua host `postgres`, port `5432`.
  - Backend kết nối ChromaDB qua host `chromadb`, port `8000`.
  - Nginx đẩy API qua `http://backend:8000/api/`.
- **Lưu ý dễ nhầm nhất cho người mới:** Bên trong container `backend`, `localhost` là **chính container backend đó**, KHÔNG phải VPS và cũng KHÔNG phải container `postgres`!
- **Tính bảo mật:** Chỉ duy nhất container `frontend` (Nginx) có mục `ports: ["80:80", "443:443"]` để tiếp xúc với Internet. `postgres`, `chromadb`, `backend` **không mở port ra ngoài**, nên hacker từ Internet không thể quét hay kết nối trực tiếp vào Database.

---

## 4. Docker Compose: Nhạc trưởng điều phối nhiều Container

Thay vì phải gõ 4 lệnh `docker run ...` dài hàng chục dòng với đủ loại biến môi trường và mạng, **Docker Compose** gom toàn bộ kiến trúc vào 1 file duy nhất: `docker-compose.prod.yml`.

Các cơ chế quan trọng trong `SmartStudy/docker-compose.prod.yml`:

1. **Thứ tự khởi động chuẩn (`depends_on` + `healthcheck`):**
   ```yaml
   backend:
     depends_on:
       postgres:
         condition: service_healthy
       chromadb:
         condition: service_healthy
   ```
   Nếu chỉ ghi `depends_on: [postgres]`, Docker chỉ đợi container bật lên chứ chưa chắc PostgreSQL đã sẵn sàng nhận kết nối → Backend dễ bị crash. Nhờ có `healthcheck` (`pg_isready`, `/api/v2/heartbeat`, `/api/v1/health`) kết hợp `condition: service_healthy`, hệ thống bật lên tuần tự chắc chắn:
   `postgres` & `chromadb` (healthy) → `backend` (healthy) → `frontend/nginx` (running).

2. **Tự động phục hồi (`restart: unless-stopped`):**
   Nếu container bị lỗi đột ngột hoặc VPS bị khởi động lại sau bảo trì, Docker sẽ tự động bật lại toàn bộ hệ thống mà bạn không cần SSH vào gõ tay.

3. **Chống đầy ổ cứng bằng Log Rotation (`x-logging`):**
   ```yaml
   x-logging: &default-logging
     driver: "json-file"
     options:
       max-size: "10m"
       max-file: "3"
   ```
   Mỗi container chỉ giữ tối đa 3 file log, mỗi file 10MB (tổng 30MB). Nếu không có dòng này, log chạy vài tháng có thể làm đầy 100% ổ cứng VPS và làm sập Database.

4. **Quản lý bí mật bằng `.env.production`:**
   - File `.env.production` chứa `SECRET_KEY`, `POSTGRES_PASSWORD`, `GEMINI_API_KEY`...
   - **Tuyệt đối không đẩy `.env.production` lên GitHub** (chỉ đẩy `.env.production.example` làm mẫu).
   - Cú pháp `${SECRET_KEY:?Set SECRET_KEY...}` trong `docker-compose.prod.yml` ép Docker Compose dừng ngay lập tức nếu quên điền `SECRET_KEY`.

---

## 5. Domain, DNS, Nginx Reverse Proxy & Chứng chỉ SSL (HTTPS)

### 5.1. Trỏ tên miền (DNS) về VPS
Sau khi mua tên miền (ví dụ `smartstudydtu.online`), bạn vào trang quản lý DNS của nhà cung cấp tên miền (Namecheap, Cloudflare, MatBao...) và tạo 2 bản ghi **A Record**:

| Type | Name / Host | Value / Target | TTL |
| :--- | :--- | :--- | :--- |
| `A` | `@` (tên miền gốc) | `<IP_PUBLIC_CUA_VPS>` | Auto / 300 |
| `A` | `www` | `<IP_PUBLIC_CUA_VPS>` | Auto / 300 |

Kiểm tra DNS đã trỏ thành công chưa bằng lệnh:
```bash
nslookup smartstudydtu.online
```
Nếu trả về đúng IP của VPS là thành công.

---

### 5.2. Nginx Reverse Proxy làm những việc gì?
Trong `SmartStudy/deploy/nginx/default.conf` và `https.conf`, Nginx đóng 5 vai trò cực kỳ quan trọng:

1. **Phục vụ React SPA & chống lỗi 404 khi nhấn F5:**
   ```nginx
   location / {
       try_files $uri $uri/ /index.html;
   }
   ```
   React Router xử lý đường dẫn ở trình duyệt (ví dụ `/courses/1/chat`). Nếu người dùng bấm F5, trình duyệt hỏi Nginx file `/courses/1/chat` (không tồn tại trên ổ đĩa). Dòng `try_files` bảo Nginx trả về `index.html` để React tiếp quản lại route.

2. **Chuyển tiếp API (Reverse Proxy) sang Backend:**
   ```nginx
   location /api/ {
       proxy_pass http://backend:8000/api/;
       ...
   }
   ```
   Vì Frontend và API dùng chung 1 tên miền `https://smartstudydtu.online` (Frontend ở `/`, API ở `/api/`), trình duyệt coi là **cùng nguồn (Same-Origin)** → giảm hẳn lỗi CORS và che giấu hoàn toàn cổng 8000 của Backend.

3. **Tắt bộ đệm cho AI Streaming (SSE) & Upload file lớn:**
   ```nginx
   client_max_body_size 30M;     # Cho phép upload PDF tối đa 30MB (mặc định Nginx chỉ 1MB!)
   proxy_buffering off;          # QUAN TRỌNG: Đẩy từng token chữ từ AI về trình duyệt ngay lập tức
   proxy_read_timeout 300s;      # Cho phép tác vụ tạo Quiz/lập chỉ mục PDF chạy lâu tới 5 phút
   ```

4. **Tối ưu tốc độ:** Bật nén `gzip` và cache 30 ngày (`expires 30d; immutable`) cho thư mục `/assets/` (các file JS/CSS đã có mã hash của Vite).

5. **Tăng cường bảo mật (Security Headers):**
   - `X-Content-Type-Options: nosniff`
   - `X-Frame-Options: SAMEORIGIN` (chống Clickjacking nhưng vẫn cho phép nhúng iframe xem PDF cùng tên miền)
   - `Strict-Transport-Security` (HSTS — ép trình duyệt luôn dùng HTTPS).

---

### 5.3. Cách hoạt động của HTTPS & Chứng chỉ SSL miễn phí (Let's Encrypt / Certbot)
Để có ổ khóa HTTPS xanh trên trình duyệt, server cần chứng chỉ số (`fullchain.pem` và `privkey.pem`) do tổ chức uy tín (CA) cấp — phổ biến và miễn phí là **Let's Encrypt** thông qua công cụ **Certbot**.

**Cơ chế xác thực (HTTP-01 Challenge):**
1. Bạn chạy Certbot xin chứng chỉ cho `smartstudydtu.online`.
2. Let's Encrypt bảo Certbot: *"Hãy đặt một file mật mã vào thư mục `/.well-known/acme-challenge/` trên server của bạn"*.
3. Máy chủ Let's Encrypt từ Internet gọi HTTP vào `http://smartstudydtu.online/.well-known/acme-challenge/<file>`.
4. Nginx trong SmartStudy đã cấu hình sẵn:
   ```nginx
   location /.well-known/acme-challenge/ {
       root /var/www/certbot;
   }
   ```
   Nên Nginx trả đúng file đó mà **không cần tắt web** (Zero-downtime).
5. Let's Encrypt xác nhận bạn đúng là chủ tên miền và cấp chứng chỉ lưu tại `/etc/letsencrypt/live/smartstudydtu.online/` trên VPS (có hạn 90 ngày, Certbot tự động gia hạn).

**Chuyển từ HTTP sang HTTPS trong SmartStudy:**
- Lúc mới dựng (chưa có chứng chỉ): Dùng `NGINX_CONF=default.conf` (chạy HTTP cổng 80).
- Sau khi Certbot cấp xong chứng chỉ: Đổi `NGINX_CONF=https.conf` trong `.env.production` và chạy lại container `frontend`. Lúc này:
  - Mọi truy cập HTTP cổng 80 tự động chuyển hướng `301` sang `https://...`.
  - Riêng `/health` vẫn giữ trên HTTP cổng 80 để `HEALTHCHECK` nội bộ của Docker (`http://127.0.0.1/health`) luôn xanh.
  - Cổng 443 chạy `TLSv1.2` / `TLSv1.3` với `HTTP/2`.

---

## 6. Quy trình Deploy chuẩn từ A → Z (Step-by-Step)

Dưới đây là trình tự đầy đủ 7 bước để đưa dự án lên một VPS Ubuntu mới tinh:

### Bước 1: Chuẩn bị VPS & Cài Docker
SSH vào VPS và cài đặt Docker Engine + Docker Compose Plugin v2:
```bash
sudo apt-get update && sudo apt-get install -y ca-certificates curl gnupg git ufw

# Cài đặt Docker chính thức
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt-get update && sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo usermod -aG docker "$USER" && newgrp docker

# Kiểm tra cài đặt thành công
docker --version
docker compose version
```

### Bước 2: Mở tường lửa (UFW)
```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### Bước 3: Clone mã nguồn từ GitHub
```bash
git clone <URL_GITHUB_REPO> SmartStudy
cd SmartStudy
```

### Bước 4: Tạo và điền cấu hình Production (`.env.production`)
```bash
cp .env.production.example .env.production
openssl rand -hex 32   # Copy chuỗi 64 ký tự này dán vào SECRET_KEY
nano .env.production
```
Các biến tối thiểu cần kiểm tra kỹ:
- `SECRET_KEY`: chuỗi 64 ký tự ngẫu nhiên.
- `POSTGRES_PASSWORD`: mật khẩu mạnh (không chứa ký tự đặc biệt dễ làm lỗi URL như `@`, `/`, `#`).
- `BACKEND_CORS_ORIGINS`: `https://smartstudydtu.online,https://www.smartstudydtu.online`
- `LLM_PROVIDER` & `GEMINI_API_KEY` (hoặc `OPENAI_API_KEY`).
- `NGINX_CONF=default.conf` (tạm dùng HTTP trước khi xin SSL).

### Bước 5: Build Image và Khởi chạy toàn bộ hệ thống
```bash
docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
```
Giải thích từng cờ:
- `-f docker-compose.prod.yml`: chọn file compose cho môi trường production.
- `--env-file .env.production`: nạp biến môi trường từ file production.
- `up`: tạo mạng, volume và khởi chạy các container.
- `-d` (detached): chạy ngầm ở background (tắt cửa sổ SSH web vẫn chạy).
- `--build`: bắt buộc build lại image từ Dockerfile.

Kiểm tra tất cả container đã lên trạng thái `healthy` / `Up`:
```bash
docker compose -f docker-compose.prod.yml ps
curl -s http://localhost/api/v1/health
```

### Bước 6: Khởi tạo dữ liệu & Kiểm định tự động
```bash
# Nạp dữ liệu chuẩn (nếu cần)
docker compose -f docker-compose.prod.yml exec backend python scripts/seed_defense_data.py --reset

# Kiểm tra đồng bộ 3 lớp (PostgreSQL <-> ChromaDB <-> uploads)
docker compose -f docker-compose.prod.yml exec backend python scripts/check_data_consistency.py --strict

# Chạy Pre-flight check kiểm tra toàn luồng
python3 scripts/preflight_check.py --base-url http://localhost
```

### Bước 7: Cấp chứng chỉ SSL và Bật HTTPS
Đảm bảo tên miền `smartstudydtu.online` đã trỏ A Record về IP VPS, sau đó:
```bash
sudo apt-get install -y certbot

# Xin chứng chỉ bằng webroot (không cần tắt Nginx)
sudo certbot certonly --webroot \
  -w ./deploy/certbot/www \
  -d smartstudydtu.online -d www.smartstudydtu.online
```
Sau khi Certbot báo thành công:
1. Mở `.env.production` và đổi `NGINX_CONF=https.conf`.
2. Áp dụng cấu hình mới cho Nginx:
   ```bash
   docker compose -f docker-compose.prod.yml --env-file .env.production up -d frontend
   ```
3. Mở trình duyệt truy cập `https://smartstudydtu.online` → Kiểm tra ổ khóa HTTPS và thử đăng nhập!

---

## 7. Quy trình Cập nhật Code mới (CI/CD & Update trên VPS)

Khi nhóm phát triển sửa tính năng mới ở máy cá nhân, quy trình chuẩn sẽ diễn ra như sau:

```mermaid
flowchart LR
    Dev["💻 Máy Dev\nSửa code & git push"] --> GH["🐙 GitHub\nChạy CI (.github/workflows/ci.yml)"]
    GH -->|"Pytest + Lint + Build xanh ✅"| VPS["🖥️ SSH vào VPS\ngit pull origin main"]
    VPS --> Rebuild["🐳 Rebuild & Restart\ndocker compose up -d --build"]
    Rebuild --> Verify["✅ Kiểm tra Health & Logs"]
```

1. **Tự động kiểm thử (CI):** Khi đẩy code lên nhánh `main` hoặc tạo Pull Request, file `.github/workflows/ci.yml` tự động chạy:
   - `backend-test`: Cài Python 3.12 và chạy `pytest tests/ -v`.
   - `frontend-build`: Cài Node 24, chạy `npm run lint`, `npm test`, và `npm run build`.
   - Nếu có lỗi, GitHub báo đỏ ngay trước khi code được đưa lên VPS.
2. **Cập nhật lên VPS:**
   ```bash
   cd ~/SmartStudy
   git pull origin main

   # Chỉ rebuild & khởi động lại service có thay đổi (dữ liệu trong Volume vẫn còn nguyên!)
   docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
   ```
   > **Mẹo:** Nếu chỉ sửa Backend, bạn có thể chạy riêng `... up -d --build backend` để không ảnh hưởng tới các container khác.

---

## 8. Vận hành thực tế (Day-2 Operations), Backup & Xử lý lỗi kinh điển

### 8.1. Bảng lệnh Docker "sinh tồn" trên VPS

| Mục đích | Câu lệnh |
| :--- | :--- |
| Xem trạng thái các container | `docker compose -f docker-compose.prod.yml ps` |
| Xem log realtime (100 dòng cuối) | `docker compose -f docker-compose.prod.yml logs -f --tail=100 backend` |
| Xem mức tiêu thụ RAM / CPU trực tiếp | `docker stats` |
| Chui vào shell bên trong container backend | `docker compose -f docker-compose.prod.yml exec backend sh` |
| Khởi động lại 1 service (khi đổi `.env`) | `docker compose -f docker-compose.prod.yml --env-file .env.production up -d --force-recreate backend` |
| Dừng hệ thống (giữ nguyên dữ liệu) | `docker compose -f docker-compose.prod.yml down` |
| Dọn dẹp image cũ/rác giải phóng ổ cứng | `docker image prune -f` |
| Kiểm tra dung lượng ổ cứng VPS | `df -h` |

> **CẢNH BÁO QUAN TRỌNG:** Tuyệt đối **KHÔNG** chạy lệnh `docker compose down -v` trên VPS Production trừ khi bạn cố tình muốn **XÓA SẠCH** toàn bộ Database và file PDF (cờ `-v` sẽ xóa hết các Named Volumes!).

---

### 8.2. Sao lưu tự động (Backup 3 lớp)
Vì SmartStudy lưu dữ liệu ở 3 nơi (`pg_data`, `chroma_data`, `uploads_data`), bản backup phải chụp đồng bộ cả 3 để tránh lệch dữ liệu. Dự án có sẵn script `scripts/backup.sh` chạy định kỳ mỗi 2:00 sáng bằng `cron`:
```bash
chmod +x scripts/backup.sh
./scripts/backup.sh   # Chạy thử 1 lần

# Thêm lịch chạy tự động (crontab -e):
0 2 * * * cd /path/to/SmartStudy && ./scripts/backup.sh >> /var/log/smartstudy_backup.log 2>&1
```

---

### 8.3. Bảng xử lý 8 lỗi kinh điển hay gặp nhất

| Triệu chứng / Lỗi | Nguyên nhân phổ biến | Cách khắc phục |
| :--- | :--- | :--- |
| **`Bind for 0.0.0.0:80 failed: port is already allocated`** | Trên VPS đang có Apache hoặc Nginx cài sẵn trên host chiếm cổng 80. | Tắt dịch vụ trên host: `sudo systemctl stop nginx apache2 && sudo systemctl disable nginx apache2`. |
| **`502 Bad Gateway` từ Nginx** | Container `backend` chưa khởi động xong, đang bị crash, hoặc sai tên host trong `proxy_pass`. | Xem log backend: `docker compose -f docker-compose.prod.yml logs --tail=100 backend` để tìm nguyên nhân crash. |
| **`413 Request Entity Too Large`** | File PDF tải lên vượt quá giới hạn mặc định của Nginx (1MB). | Kiểm tra dòng `client_max_body_size 30M;` trong `deploy/nginx/default.conf` và `https.conf`. |
| **Chat AI không gõ từng chữ (SSE bị khựng rồi hiện 1 cục)** | Nginx hoặc Cloudflare đang bật buffering cho response. | Đảm bảo trong `location /api/` có `proxy_buffering off; proxy_cache off;`. |
| **Container bị `Exited (137)`** | Bị hệ điều hành giết do hết RAM (**OOM Killed**). | Kiểm tra bằng `docker inspect <container> \| grep OOMKilled`, tăng `mem_limit` hoặc tạo thêm **Swap 2GB** cho VPS. |
| **Lỗi CORS trên trình duyệt** | Tên miền thật chưa được thêm vào biến `BACKEND_CORS_ORIGINS`. | Cập nhật `BACKEND_CORS_ORIGINS=https://smartstudydtu.online` trong `.env.production` và recreate container `backend`. |
| **Nhấn F5 ở trang con bị `404 Not Found`** | Thiếu cấu hình SPA fallback trong Nginx. | Kiểm tra `try_files $uri $uri/ /index.html;` trong block `location /`. |
| **Sửa `.env.production` nhưng container không nhận giá trị mới** | Chỉ dùng lệnh `docker compose restart` (lệnh `restart` không đọc lại file `.env`!). | Phải dùng `docker compose -f docker-compose.prod.yml --env-file .env.production up -d` để Docker nạp lại biến môi trường. |

---

## 9. Bộ câu hỏi thường gặp khi Bảo vệ Đồ án / Phỏng vấn

1. **Hỏi: Tại sao nhóm lại chọn triển khai bằng Docker trên VPS thay vì cài trực tiếp lên server?**  
   **Đáp:** Docker đảm bảo tính đồng nhất tuyệt đối giữa môi trường phát triển và Production (đóng gói sẵn Python 3.12, Node 22, PostgreSQL 16, ChromaDB, Nginx), tránh xung đột thư viện, dễ cô lập bảo mật (non-root, mạng nội bộ), giới hạn tài nguyên RAM từng thành phần và có thể dựng lại toàn bộ hệ thống trên một server mới chỉ với 1 lệnh `docker compose up -d`.

2. **Hỏi: Multi-stage build trong `frontend/Dockerfile` có tác dụng gì?**  
   **Đáp:** Giai đoạn 1 dùng Node.js để biên dịch React/TypeScript ra các file tĩnh HTML/CSS/JS (`dist/`). Giai đoạn 2 chỉ copy `dist/` sang image `nginx:1.27-alpine`, loại bỏ hoàn toàn Node.js và `node_modules`. Nhờ đó giảm dung lượng image từ gần 1GB xuống ~45MB, tăng tốc độ tải và giảm bề mặt tấn công bảo mật.

3. **Hỏi: Dữ liệu Database và file PDF lưu ở đâu? Nếu xóa container hoặc cập nhật code mới có bị mất dữ liệu không?**  
   **Đáp:** Không mất. Toàn bộ dữ liệu được tách khỏi vòng đời container và lưu vào 3 **Docker Named Volumes** (`pg_data`, `chroma_data`, `uploads_data`) trên ổ cứng VPS. Khi rebuild/update code bằng `up -d --build`, container mới tự động gắn lại đúng 3 volume này.

4. **Hỏi: Làm sao đảm bảo hacker từ Internet không thể kết nối trực tiếp vào PostgreSQL hay ChromaDB?**  
   **Đáp:** Nhóm áp dụng 2 lớp phòng thủ: (1) Tường lửa UFW trên VPS chỉ mở cổng 22, 80, 443; (2) Trong `docker-compose.prod.yml`, chỉ duy nhất container Nginx (`frontend`) khai báo `ports` ra ngoài. `postgres`, `chromadb` và `backend` chỉ giao tiếp qua mạng cầu nội bộ `smartstudy_net`.

5. **Hỏi: Tại sao cần đặt Nginx phía trước FastAPI (Reverse Proxy) thay vì cho người dùng gọi thẳng FastAPI?**  
   **Đáp:** Nginx xử lý cực nhanh các tác vụ ở lớp biên: phục vụ file tĩnh React, nén Gzip, cache tài nguyên, chấm dứt kết nối SSL/TLS (HTTPS), giới hạn dung lượng upload (`30M`), chuyển hướng HTTP→HTTPS, tắt buffering cho SSE Streaming, và gom Frontend + Backend về cùng một domain để tối ưu bảo mật và tránh lỗi CORS.

6. **Hỏi: Khi container `backend` khởi động nhanh hơn `postgres` thì sao?**  
   **Đáp:** Nhóm đã định nghĩa `healthcheck` cho cả `postgres` (`pg_isready`) và `chromadb` (`/api/v2/heartbeat`), kết hợp `depends_on: condition: service_healthy`. Docker Compose sẽ đợi Database sẵn sàng hoàn toàn rồi mới khởi chạy `backend`, và đợi `backend` khỏe mới khởi chạy `frontend`.
