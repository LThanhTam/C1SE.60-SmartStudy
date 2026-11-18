# 📦 GÓI MÃ NGUỒN VÀ CẨM NANG ĐẨY CODE LÊN GITHUB
> **Dự án**: SmartStudy AI (SS-APLA) – Đồ án Tốt nghiệp Capstone 1 (CMU-SE 450)  
> **Thành viên phụ trách**: **Lê Thị Diễm Trinh**  
> **Vai trò chuyên môn**: **Frontend / UI-UX & Design System Engineer**  
> **Email đóng góp**: `trinh.le@duytan.edu.vn`  
> **Nhánh GitHub cá nhân**: `origin/feature/frontend-ui-trinh`  

---

## 🎯 DANH MỤC CÔNG VIỆC PHỤ TRÁCH (TASKS BÀN GIAO)
- [x] **PB01: Thiết kế UI/UX & Design System (Tailwind CSS, Icons, Responsive layout)**
- [x] **PB01: Lập trình Giao diện Đăng ký, Đăng nhập & Validation form**
- [x] **PB03: Thiết kế UI Course Dashboard (Thẻ môn học, Modal tạo môn, Bộ lọc)**
- [x] **PB05: Lập trình Giao diện Quản lý Tài liệu & Hiển thị tiến độ Ingestion**
- [x] **PB10: Thiết kế UI Giao diện Chatbot học tập (Sidebar lịch sử, Khung chat)**
- [x] **PB10: Lập trình Thẻ Citation Badge tương tác: Click mở Side Drawer xem trích đoạn PDF**
- [x] **UI/UX: Chuẩn hóa giao diện tương phản cao Dark Cyber-Academic đạt chuẩn WCAG AAA**

---

## 📂 DANH MỤC TẬP TIN MÃ NGUỒN TRONG GÓI NÀY
- `SmartStudy/frontend/src/components/DashboardView.tsx`
- `SmartStudy/frontend/src/components/CourseDetailModal.tsx`
- `SmartStudy/frontend/src/components/HeroLandingPortal.tsx`
- `SmartStudy/frontend/src/components/LoginForm.tsx`
- `SmartStudy/frontend/src/components/RegisterForm.tsx`
- `SmartStudy/frontend/src/index.css`
- `SmartStudy/frontend/src/workspace-dark.css`
- `SmartStudy/frontend/src/hero-landing.css`
- `SmartStudy/frontend/public/assets/hero-bg.mp4`
- `SmartStudy/frontend/public/assets/hero-poster.png`
- `SmartStudy/frontend/index.html`
- `SmartStudy/frontend/package.json`
- `SmartStudy/frontend/vite.config.ts`

---

## 🚀 HƯỚNG DẪN ĐẨY CODE LÊN GITHUB (2 CÁCH THỰC HIỆN)

### CÁCH 1: CHẠY FILE TỰ ĐỘNG BẰNG 1-CLICK (KHUYẾN NGHỊ TRÊN WINDOWS)
1. Giải nén file zip này vào máy tính của bạn.
2. Nhấp đúp chuột vào file:
   👉 **`HUONG_DAN_UP_CODE.bat`**
3. Cửa sổ dòng lệnh sẽ tự động:
   - Cài đặt đúng `user.name = "Lê Thị Diễm Trinh"` và `user.email = "trinh.le@duytan.edu.vn"` để GitHub ghi nhận đóng góp xanh ô vào hồ sơ của bạn.
   - Tạo và chuyển sang nhánh riêng `feature/frontend-ui-trinh`.
   - Tự động Commit toàn bộ mã nguồn của bạn.
   - Đẩy (Push) nhánh của bạn lên GitHub Repository của nhóm: `https://github.com/LThanhTam/C1SE.60-SmartStudy.git`.

---

### CÁCH 2: GÕ DÒNG LỆNH THỦ CÔNG (TRONG TERMINAL HOẶC VS CODE)
Nếu bạn muốn tự tay gõ lệnh từng bước trong thư mục dự án:

```bash
# 1. Cấu hình tên và email để GitHub nhận diện đúng tài khoản của bạn
git config user.name "Lê Thị Diễm Trinh"
git config user.email "trinh.le@duytan.edu.vn"

# 2. Tạo và chuyển sang nhánh riêng của bạn
git checkout -b feature/frontend-ui-trinh

# 3. Thêm các file của bạn vào danh sách commit
git add .

# 4. Commit với thông điệp chuẩn Conventional Commits
git commit -m "feat(ui): design dark cyber-academic UI, course dashboard cards, and interactive citation drawer"

# 5. Đẩy nhánh của bạn lên GitHub
git push -u origin feature/frontend-ui-trinh
```

---

## 🏆 BƯỚC CUỐI CÙNG: TẠO PULL REQUEST (PR) ĐỂ GỘP CODE
1. Mở trình duyệt vào trang GitHub nhóm:  
   👉 **https://github.com/LThanhTam/C1SE.60-SmartStudy**
2. Bạn sẽ thấy thanh thông báo màu vàng hiện lên:  
   `"feature/frontend-ui-trinh had recent pushes less than a minute ago"`
3. Bấm vào nút xanh: **"Compare & pull request"**.
4. Chọn nhánh gộp vào là **`develop`** (không chọn `main`).
5. Điền thông tin mô tả theo form mẫu và bấm **"Create pull request"**.
6. Leader Lê Thanh Tâm sẽ review và duyệt merge vào nhánh chung của nhóm!
