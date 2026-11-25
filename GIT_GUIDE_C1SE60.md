# HƯỚNG DẪN QUY TRÌNH LÀM VIỆC GIT & GITHUB (NHÓM C1SE.60)
> **Dự án Capstone 1 (CMU-SE 450) – SmartStudy AI**

---

## 1. NGUYÊN TẮC BẤT DI BẤT DỊCH
1. **KHÔNG BAO GIỜ commit trực tiếp vào nhánh `main`**.
2. **Luôn `git pull` nhánh `develop` trước khi bắt đầu code** tính năng mới.
3. **Mỗi tính năng/task làm trên 1 nhánh riêng (`feature/...`)**, sau khi xong thì tạo Pull Request (PR) để Leader review và merge.
4. **Không commit file `.env`, file `node_modules`, hay thư mục `venv`** (đã cấu hình trong `.gitignore`).

---

## 2. QUY TRÌNH 5 BƯỚC HẰNG NGÀY CHO THÀNH VIÊN

### Bước 1: Lấy code mới nhất về máy
```bash
git checkout develop
git pull origin develop
```

### Bước 2: Tạo nhánh riêng theo task Jira của mình
Đặt tên nhánh theo quy ước: `feature/<vai-tro>-<ten-task>`
```bash
# Ví dụ bạn Nghĩa làm phần database
git checkout -b feature/backend-quiz-models

# Ví dụ bạn Trinh làm UI
git checkout -b feature/ui-quiz-timer

# Ví dụ bạn Nguyệt làm tích hợp API
git checkout -b feature/api-student-enroll

# Ví dụ bạn Thư làm test case
git checkout -b feature/qa-quiz-testcases
```

### Bước 3: Code và Commit đúng chuẩn
```bash
git add .
git commit -m "feat(quiz): add adaptive quiz timer and auto-submit handler"
```
* `feat:` Tính năng mới
* `fix:` Sửa lỗi
* `test:` Thêm bài test
* `docs:` Viết tài liệu/báo cáo

### Bước 4: Đẩy nhánh lên GitHub
```bash
git push -u origin feature/<ten-nhanh-cua-ban>
```

### Bước 5: Tạo Pull Request (PR) trên GitHub
1. Vào trang GitHub: https://github.com/LThanhTam/C1SE.60-SmartStudy
2. Bấm nút xanh **"Compare & pull request"**.
3. Chọn nhánh đích gộp vào là **`develop`** (không chọn `main`).
4. Điền mã task Jira và tích chọn các mục kiểm thử trong form PR template.
5. Chờ hệ thống tự động chạy kiểm thử CI xanh lá (`✓ All checks have passed`) và Leader duyệt merge!
