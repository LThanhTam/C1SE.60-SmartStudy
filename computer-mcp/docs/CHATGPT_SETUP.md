# Hướng Dẫn Cấu Hình Custom MCP App Trên ChatGPT Web

Tài liệu này hướng dẫn chi tiết từng bước để kết nối **Computer MCP Server** chạy trên máy tính cá nhân của bạn với **ChatGPT Web** thông qua **Model Context Protocol (MCP)** dưới dạng **Custom MCP App**.

---

## 🏗️ Kiến Trúc Kết Nối

Có 2 phương thức kết nối an toàn từ ChatGPT Web về MCP Server trên máy bạn:

### 1. Phương Thức Local (Khuyên Dùng): Secure MCP Tunnel

```text
ChatGPT Web (Browser / OpenAI Server)
             │
             │ HTTPS MCP (Streamable HTTP / SSE)
             ▼
Secure MCP Tunnel (ngrok / Cloudflare Tunnel / Dev Tunnel)
             │
             │ Local HTTP (127.0.0.1:3080/mcp)
             ▼
Local Computer MCP Server (Windows)
```

### 2. Phương Thức Remote: HTTPS Remote Endpoint

```text
ChatGPT Web
     │ HTTPS Remote MCP
     ▼
VPS Remote MCP Server / Reverse Proxy (SSL)
     │
     ▼
Computer MCP Server
```

---

## 🚀 Bước 1: Khởi Động MCP Server Trên Máy Cá Nhân

1. Mở PowerShell trong thư mục project `computer-mcp`:
   ```powershell
   cd "d:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\computer-mcp"
   ```

2. Khởi động server bằng script:
   ```powershell
   .\scripts\start.ps1
   ```

3. Kiểm tra server đang chạy tại:
   - Status / Health Check: `http://127.0.0.1:3080/health`
   - MCP Endpoint: `http://127.0.0.1:3080/mcp`

---

## 🌐 Bước 2: Tạo Secure MCP Tunnel (Tạo HTTPS Endpoint Cho ChatGPT)

Do ChatGPT Web cần truy cập endpoint qua HTTPS bảo mật, hãy sử dụng một trong các công cụ Tunnel phổ biến sau:

### Cách A: Sử dụng ngrok (Khuyên dùng & Đơn giản nhất)

1. Tải và cài đặt `ngrok` (nếu chưa có): https://ngrok.com
2. Mở PowerShell và chạy lệnh tạo HTTPS tunnel trỏ về port 3080:
   ```powershell
   ngrok http 3080
   ```
3. Copy URL HTTPS được ngrok cấp (Ví dụ: `https://abcd-123-456.ngrok-free.app`).
4. Endpoint MCP công khai của bạn sẽ là:
   ```text
   https://abcd-123-456.ngrok-free.app/mcp
   ```

### Cách B: Sử dụng Cloudflare Tunnel (`cloudflared`)

```powershell
cloudflared tunnel --url http://127.0.0.1:3080
```
Lấy HTTPS URL do Cloudflare trả về và thêm `/mcp` ở cuối.

---

## ⚙️ Bước 3: Cấu Hình Custom MCP App Trên ChatGPT Web

1. **Truy cập ChatGPT Web**: Mở trình duyệt và truy cập [https://chatgpt.com](https://chatgpt.com).
2. **Vào Cài Đặt**:
   - Bấm vào **Avatar tài khoản** của bạn ở góc trên/dưới màn hình.
   - Chọn **Settings** (Cài đặt).
3. **Mở Quyền Developer / Apps**:
   - Chọn tab **Apps** hoặc **Advanced / Developer Settings**.
   - Bật tùy chọn **Developer Mode** hoặc **Enable Custom Apps** (nếu có).
4. **Tạo Custom App Mới**:
   - Bấm vào nút **Create Custom App** hoặc **Add MCP Server**.
5. **Nhập Thông Tin MCP Server**:
   - **App Name**: `My Computer MCP`
   - **Description**: `Local Windows Filesystem and System Execution MCP Server`
   - **MCP Server URL / Endpoint**: Nhập HTTPS URL từ ngrok/tunnel ở Bước 2.
     ```text
     https://abcd-123-456.ngrok-free.app/mcp
     ```
   - **Authentication**:
     - Nếu `.env` của bạn để `MCP_AUTH_MODE=none` (thử nghiệm qua tunnel cá nhân): Chọn **None**.
     - Nếu `.env` để `MCP_AUTH_MODE=bearer`: Chọn **Bearer Token** và nhập giá trị `BEARER_TOKEN` từ tệp `.env`.
6. **Scan & Kết Nối Tools**:
   - Bấm nút **Scan Tools** hoặc **Connect**.
   - ChatGPT sẽ tự động kết nối tới MCP Server và hiển thị danh sách **40+ Tools** (`get_roots`, `read_file`, `patch_file`, `exec_command`, `git_status`, v.v.).
7. **Lưu (Create / Save)**:
   - Bấm **Create** hoặc **Save App** để hoàn tất đăng ký Custom MCP App.

---

## 🧪 Bước 4: Kiểm Tra Và Thử Nghiệm

Mở một cuộc trò chuyện mới trên ChatGPT và chạy các câu lệnh kiểm thử:

### Test 1: Đọc Ổ Đĩa
> **User**: "Hãy liệt kê các ổ đĩa hiện có trên máy tính của tôi."  
> ➔ **ChatGPT** gọi tool `get_roots` và hiển thị `C:\`, `D:\`, `E:\` kèm dung lượng còn trống.

### Test 2: Đọc & Tìm Kiếm File
> **User**: "Liệt kê các tệp trong thư mục D:\Projects và tìm tất cả nơi sử dụng API_KEY."  
> ➔ **ChatGPT** gọi `list_directory` và `grep`.

### Test 3: Chỉnh Sửa Code Bằng Patch
> **User**: "Sửa hàm `foo` trong `D:\Projects\demo\app.py` để trả về 100."  
> ➔ **ChatGPT** đọc file bằng `read_file` và thực hiện thay đổi chính xác bằng `patch_file`.

### Test 4: Chạy Command & Git Status
> **User**: "Chạy git status trong D:\Projects\demo."  
> ➔ **ChatGPT** gọi `git_status` hoặc `exec_command(command="git status")`.

---

## 🔒 Lưu Ý Bảo Mật

- **Không bao giờ công khai URL tunnel không có auth** cho người khác.
- Đặt `MCP_AUTH_MODE=bearer` trong tệp `.env` khi sử dụng lâu dài trên tunnel public.
- Theo dõi nhật ký truy cập real-time trong tệp `logs/audit.jsonl`.
