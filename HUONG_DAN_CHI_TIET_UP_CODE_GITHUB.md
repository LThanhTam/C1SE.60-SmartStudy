# 📘 CẨM NANG HƯỚNG DẪN CHI TIẾT TỪNG BƯỚC ĐẨY CODE LÊN GITHUB
> **Dự án**: SmartStudy AI (SS-APLA) – Đồ án Tốt nghiệp Capstone 1 (CMU-SE 450)  
> **Nhóm thực hiện**: **C1SE.60** – Viện Đào tạo & Nghiên cứu Quốc tế (IS), Đại học Duy Tân  
> **Giảng viên hướng dẫn**: **TS. Hong Soon Goo (Eng. Hong Soon Goo)**  
> **Kho lưu trữ GitHub nhóm**: [https://github.com/LThanhTam/C1SE.60-SmartStudy](https://github.com/LThanhTam/C1SE.60-SmartStudy)

---

## 🎯 MỤC ĐÍCH CỦA TÀI LIỆU NÀY
Tài liệu này hướng dẫn chi tiết từng thao tác từ A đến Z để **tất cả 5 thành viên trong nhóm** đều tự tay đẩy phần mã nguồn mình phụ trách lên GitHub.  
👉 **Lợi ích lớn nhất**: Trên trang GitHub của nhóm, mục **Contributors Graph**, danh sách **Branches** và **Pull Requests** sẽ hiển thị đầy đủ tên, ảnh đại diện và số dòng code đóng góp của từng người. Đây là minh chứng học thuật quan trọng nhất để Mentor TS. Hong Soon Goo đánh giá điểm quá trình và chấm bảo vệ đồ án CMU-SE.

---

## 📋 BẢNG TRA CỨU THÔNG TIN CỦA TỪNG THÀNH VIÊN

Trước khi thực hiện, mỗi bạn hãy xem đúng dòng thông tin của mình dưới đây:

| Họ và Tên | Vai trò chuyên môn | File ZIP nhận từ Leader | Tên nhánh GitHub riêng | Email đăng ký Git |
| :--- | :--- | :---: | :---: | :---: |
| **Lê Văn Nghĩa** | Backend / Database & Security | `Le_Van_Nghia_Backend_DB.zip` | `feature/backend-database-nghia` | `nghia.le@duytan.edu.vn` *(hoặc email GitHub của bạn)* |
| **Lê Thị Diễm Trinh** | Frontend / UI-UX Design | `Le_Thi_Diem_Trinh_Frontend_UI.zip` | `feature/frontend-ui-trinh` | `trinh.le@duytan.edu.vn` *(hoặc email GitHub của bạn)* |
| **Lê Thị Thanh Nguyệt** | Frontend & API Integration | `Le_Thi_Thanh_Nguyet_Frontend_API.zip` | `feature/frontend-api-nguyet` | `nguyet.le@duytan.edu.vn` *(hoặc email GitHub của bạn)* |
| **Kiều Minh Thư** | QA Testing, AI Prompt & Eval | `Kieu_Minh_Thu_QA_Benchmark.zip` | `feature/qa-benchmark-thu` | `thu.kieu@duytan.edu.vn` *(hoặc email GitHub của bạn)* |
| **Lê Thanh Tâm** | Leader / RAG Core & Architecture | `Le_Thanh_Tam_RAG_Core_Leader.zip` | `feature/rag-core-tam` | `lethanhtam2k5@gmail.com` |

---

## 👑 PHẦN 1: DÀNH CHO NHÓM TRƯỞNG (LÊ THANH TÂM)

Trước khi các thành viên đẩy code, Nhóm trưởng cần thực hiện 2 việc sau (chỉ mất 2 phút):

### Bước 1.1: Mời 4 thành viên vào Repository làm Collaborator
1. Mở trình duyệt vào link cài đặt thành viên của kho:  
   👉 **https://github.com/LThanhTam/C1SE.60-SmartStudy/settings/access**
2. Bấm nút màu xanh: **"Add people"**.
3. Nhập username GitHub hoặc email GitHub của 4 bạn:
   - Lê Văn Nghĩa
   - Lê Thị Diễm Trinh
   - Lê Thị Thanh Nguyệt
   - Kiều Minh Thư
4. Chọn quyền **Write** (hoặc mặc định) và bấm **"Add ... to this repository"**.

### Bước 1.2: Gửi file ZIP mã nguồn cho từng bạn
* Trong thư mục: `D:\Mon_Hoc_O_Truong\Capstone 1\Member_Code_Packages\`
* Gửi file zip tương ứng cho từng bạn qua Zalo/Drive kèm theo file hướng dẫn này.

### Bước 1.3: Duyệt Pull Request (Merge code) khi thành viên gửi lên
1. Khi có bạn tạo Pull Request, Leader vào tab **"Pull requests"**:  
   👉 https://github.com/LThanhTam/C1SE.60-SmartStudy/pulls
2. Xem hệ thống GitHub Actions tự động kiểm tra code (chạy test backend và build frontend).
3. Bấm vào PR của bạn đó $\rightarrow$ Bấm nút xanh **"Merge pull request"** $\rightarrow$ Bấm **"Confirm merge"** để gộp code vào nhánh `develop`.

---

## 💻 PHẦN 2: DÀNH CHO CÁC THÀNH VIÊN (NGHĨA, TRINH, NGUYỆT, THƯ)

Mỗi bạn làm theo đúng trình tự các bước sau đây trên máy tính cá nhân của mình:

### BƯỚC 1: CHẤP NHẬN LỜI MỜI THAM GIA KHO GITHUB (RẤT QUAN TRỌNG)
1. Mở hòm thư Email cá nhân (email dùng để đăng ký tài khoản GitHub).
2. Tìm thư có tiêu đề:  
   *`@LThanhTam invited you to collaborate on LThanhTam/C1SE.60-SmartStudy`*
3. Bấm vào nút màu xanh: **"View invitation"** $\rightarrow$ Bấm tiếp **"Accept invitation"**.
4. *(Hoặc đăng nhập vào GitHub, mở trực tiếp link: https://github.com/LThanhTam/C1SE.60-SmartStudy và bấm nút chấp nhận lời mời ở đầu trang).*

---

### BƯỚC 2: KIỂM TRA MÁY TÍNH ĐÃ CÀI ĐẶT GIT CHƯA
1. Nhấn phím `Windows + R`, gõ `cmd` rồi nhấn `Enter`.
2. Gõ lệnh:
   ```bash
   git --version
   ```
3. **Kết quả**:
   * Nếu hiện: `git version 2.x.x...` $\rightarrow$ Máy đã có Git, chuyển sang Bước 3.
   * Nếu báo lỗi: *`'git' is not recognized...`* $\rightarrow$ Máy chưa cài Git:
     - Tải Git tại: [https://git-scm.com/downloads](https://git-scm.com/downloads)
     - Cài đặt theo mặc định (bấm Next $\rightarrow$ Next $\rightarrow$ Finish).

---

### BƯỚC 3: GIẢI NÉN FILE MÃ NGUỒN CỦA MÌNH
1. Tải file ZIP do Leader gửi (ví dụ bạn Nghĩa tải `Le_Van_Nghia_Backend_DB.zip`).
2. Nhấp chuột phải vào file ZIP $\rightarrow$ chọn **Extract All...** (hoặc Extract Here).
3. Sau khi giải nén, bạn sẽ thấy thư mục **`SmartStudy`**, bên trong chứa:
   * Các file mã nguồn thuộc phần bạn phụ trách.
   * File tự động: **`HUONG_DAN_UP_CODE.bat`**
   * File hướng dẫn: **`HUONG_DAN_UP_CODE.md`**

---

### BƯỚC 4: ĐẨY CODE LÊN GITHUB (CHỌN 1 TRONG 2 CÁCH)

#### 🟢 CÁCH 1: DÙNG FILE TỰ ĐỘNG 1-CLICK (KHUYẾN NGHỊ - CỰC NHANH)
1. Vào thư mục `SmartStudy` vừa giải nén.
2. Nhấp đúp chuột vào file:
   👉 **`HUONG_DAN_UP_CODE.bat`**
3. Cửa sổ màu đen sẽ tự động chạy 5 bước:
   - Tự động cấu hình tên và email của bạn vào Git.
   - Kết nối đến Repository `https://github.com/LThanhTam/C1SE.60-SmartStudy.git`.
   - Tạo nhánh cá nhân của bạn (ví dụ: `feature/backend-database-nghia`).
   - Tự động Commit toàn bộ file của bạn.
   - Đẩy (Push) nhánh của bạn lên GitHub.
4. Khi màn hình hiện dòng chữ:  
   `===================================================================`  
   `  THANH CONG! Ma nguon cua ban da duoc day len GitHub!`  
   `===================================================================`  
   $\rightarrow$ Bạn đã hoàn thành việc đẩy code! Hãy chuyển sang **Bước 5**.

---

#### 🔵 CÁCH 2: GÕ DÒNG LỆNH THỦ CÔNG (TRONG TERMINAL HOẶC VS CODE)
Nếu bạn muốn tự tay gõ lệnh, hãy mở Terminal (CMD hoặc Git Bash) ngay tại thư mục `SmartStudy` và chạy các lệnh tương ứng với bạn:

##### 1. Dành cho bạn Lê Văn Nghĩa:
```bash
git init
git remote add origin https://github.com/LThanhTam/C1SE.60-SmartStudy.git
git config user.name "Lê Văn Nghĩa"
git config user.email "nghia.le@duytan.edu.vn"
git checkout -b feature/backend-database-nghia
git add .
git commit -m "feat(backend): implement relational database schema, JWT RBAC security, and course/admin endpoints"
git push -u origin feature/backend-database-nghia
```

##### 2. Dành cho bạn Lê Thị Diễm Trinh:
```bash
git init
git remote add origin https://github.com/LThanhTam/C1SE.60-SmartStudy.git
git config user.name "Lê Thị Diễm Trinh"
git config user.email "trinh.le@duytan.edu.vn"
git checkout -b feature/frontend-ui-trinh
git add .
git commit -m "feat(ui): design dark cyber-academic UI, course dashboard cards, and interactive citation drawer"
git push -u origin feature/frontend-ui-trinh
```

##### 3. Dành cho bạn Lê Thị Thanh Nguyệt:
```bash
git init
git remote add origin https://github.com/LThanhTam/C1SE.60-SmartStudy.git
git config user.name "Lê Thị Thanh Nguyệt"
git config user.email "nguyet.le@duytan.edu.vn"
git checkout -b feature/frontend-api-nguyet
git add .
git commit -m "feat(frontend): integrate REST/SSE streaming clients, auth state management, and unified Vietnamese UI"
git push -u origin feature/frontend-api-nguyet
```

##### 4. Dành cho bạn Kiều Minh Thư:
```bash
git init
git remote add origin https://github.com/LThanhTam/C1SE.60-SmartStudy.git
git config user.name "Kiều Minh Thư"
git config user.email "thu.kieu@duytan.edu.vn"
git checkout -b feature/qa-benchmark-thu
git add .
git commit -m "test(qa): implement 28 automated pytest test suite, 25 ground-truth benchmark, and markdown math formatting"
git push -u origin feature/qa-benchmark-thu
```

---

### BƯỚC 5: TẠO PULL REQUEST (PR) TRÊN GITHUB ĐỂ HOÀN TẤT
Sau khi push thành công, bạn làm bước cuối cùng này để được tính điểm đóng góp:

1. Mở trình duyệt và truy cập vào link GitHub nhóm:  
   👉 **https://github.com/LThanhTam/C1SE.60-SmartStudy**
2. Bạn sẽ thấy một thanh thông báo màu vàng hiện lên ở đầu trang:  
   *`"feature/... had recent pushes less than a minute ago"`*
3. Bấm vào nút màu xanh lá cây: **"Compare & pull request"**.
4. **CHÚ Ý QUAN TRỌNG KHI CHỌN NHÁNH**:
   * Ô bên trái (`base`): Chọn nhánh **`develop`** *(Không chọn `main`)*.
   * Ô bên phải (`compare`): Nhánh của bạn (ví dụ: `feature/backend-database-nghia`).
5. Điền tiêu đề và mô tả công việc của bạn theo mẫu hiển thị sẵn.
6. Bấm nút màu xanh: **"Create pull request"**.
7. Báo lại cho Leader Lê Thanh Tâm để duyệt merge!

---

## 🛠️ XỬ LÝ CÁC SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

### ❓ Sự cố 1: Khi bấm Push bị hỏi Username / Password hoặc báo lỗi `Support for password authentication was removed`
* **Nguyên nhân**: GitHub từ năm 2021 không cho phép dùng mật khẩu tài khoản thông thường để push code qua terminal, mà bắt buộc dùng **Personal Access Token (PAT)**.
* **Cách khắc phục nhanh trong 1 phút**:
  1. Đăng nhập GitHub trên web, bấm vào ảnh đại diện góc trên cùng bên phải $\rightarrow$ chọn **Settings**.
  2. Kéo xuống dưới cùng thanh bên trái $\rightarrow$ chọn **Developer Settings** (hoặc vào thẳng link: [https://github.com/settings/tokens](https://github.com/settings/tokens)).
  3. Chọn **Personal access tokens** $\rightarrow$ chọn **Tokens (classic)**.
  4. Bấm nút **Generate new token (classic)**.
  5. Đặt tên (ví dụ: `Capstone1`), chọn Expiration là `90 days`, và tích chọn vào ô vuông:  
     ☑️ **`repo`** *(Full control of private repositories)*.
  6. Kéo xuống cuối trang bấm **Generate token**.
  7. Copy chuỗi token vừa hiện ra (dạng `ghp_xxxxxxxxxxxx...`).
  8. Khi Terminal hỏi:
     - `Username`: Nhập tên đăng nhập GitHub của bạn.
     - `Password`: Dán chuỗi token vừa copy ở trên vào (lưu ý: khi dán mật khẩu trên terminal thì con trỏ sẽ không nhúc nhích, bạn cứ dán rồi nhấn `Enter`).

---

### ❓ Sự cố 2: Báo lỗi `Permission to LThanhTam/C1SE.60-SmartStudy.git denied to user...`
* **Nguyên nhân**: Bạn chưa được Leader thêm vào kho hoặc bạn chưa bấm chấp nhận lời mời (Accept Invitation).
* **Cách khắc phục**:
  1. Kiểm tra hòm thư email tìm thư mời của GitHub hoặc mở link:  
     https://github.com/LThanhTam/C1SE.60-SmartStudy
  2. Bấm nút **"Accept invitation"**.
  3. Sau đó chạy lại file `.bat` hoặc gõ lại lệnh push.

---

### ❓ Sự cố 3: Báo lỗi `fatal: remote origin already exists`
* **Cách khắc phục**: Gõ lệnh sau để cập nhật lại URL:
  ```bash
  git remote set-url origin https://github.com/LThanhTam/C1SE.60-SmartStudy.git
  ```

---

## 📊 KẾT QUẢ ĐẠT ĐƯỢC SAU KHI TẤT CẢ THÀNH VIÊN HOÀN THÀNH
Khi 4 bạn đẩy code và tạo PR xong:
1. Leader bấm duyệt merge vào nhánh `develop`.
2. Truy cập vào mục thống kê đóng góp:  
   👉 **https://github.com/LThanhTam/C1SE.60-SmartStudy/graphs/contributors**  
   Sẽ thấy đầy đủ đồ thị đóng góp của cả **5 thành viên**:
   - Lê Thanh Tâm (Leader / RAG Core)
   - Lê Văn Nghĩa (Backend / DB)
   - Lê Thị Diễm Trinh (Frontend UI)
   - Lê Thị Thanh Nguyệt (Frontend API)
   - Kiều Minh Thư (QA Benchmark)
3. Điểm số đánh giá quá trình và độ hoàn thành đồ án Capstone 1 của nhóm C1SE.60 trước Mentor TS. Hong Soon Goo sẽ đạt điểm tối đa!
