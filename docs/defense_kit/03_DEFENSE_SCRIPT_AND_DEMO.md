# KỊCH BẢN THUYẾT TRÌNH & DEMO LIVE TRƯỚC HỘI ĐỒNG (`03_DEFENSE_SCRIPT_AND_DEMO.md`)

> **Đồ án Tốt nghiệp:** **SmartStudy AI (SS-APLA — CMU-SE 450)**
> **Nhóm thực hiện:** **C1SE.60** — Viện Đào tạo Quốc tế, Trường Đại học Duy Tân (Chương trình CMU-SE)
> **Giảng viên hướng dẫn:** TS. Hong Soon Goo
> **Thời lượng mục tiêu:** **12–15 phút** (Slide học thuật + Demo trực tiếp trên hệ thống đã triển khai)
> **Mục đích tài liệu:** Cung cấp Timeline phân vai chuẩn xác cho 5 thành viên, kịch bản Demo từng cú click với dữ liệu seed thật trong repo (`backend/scripts/seed_defense_data.py`), lời thoại mẫu trang trọng và phương án ứng phó sự cố tại phòng bảo vệ.

---

## 1. BẢNG PHÂN BỔ THỜI GIAN & CHIA VAI 5 THÀNH VIÊN (15 PHÚT)

Thông tin nhân sự và vai trò lấy theo tài liệu công bố sử dụng AI chính thức của nhóm (`C1SE.60 AI_USAGE_DISCLOSURE_STATEMENT_Smart_Study.docx`):

| Thành viên | MSSV | Vai trò chính thức trong nhóm |
| :--- | :--- | :--- |
| **Lê Thanh Tâm** *(Nhóm trưởng)* | `29211146127` | Project Leader / Scrum Master / Backend & AI Developer |
| **Lê Văn Nghĩa** | `29211153918` | Backend Developer / Database & DevOps Engineer |
| **Lê Thị Diễm Trinh** | `29209256873` | Frontend Developer / UI-UX Designer |
| **Lê Thị Thanh Nguyệt** | `29201155172` | Frontend Developer / QA & Test Engineer |
| **Kiều Minh Thư** | `29200250783` | Frontend Developer / QA & Test Engineer |

### Timeline trình bày chi tiết (Tổng 14 phút chuẩn, dự phòng 1 phút chuyển nhịp)

| Khung giờ | Thời lượng | Nội dung trình bày | Hình thức | Người phụ trách chính | Mức độ trọng tâm (Nhóm trưởng / AI-BE) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **00:00 – 02:00** | 2 phút | **Phần 1:** Chào hỏi Hội đồng, Đặt vấn đề thực tế & Khác biệt cốt lõi của SmartStudy AI | Slide 1–3 | **Lê Thanh Tâm** *(Leader)* | **CỐT LÕI** — Thiết lập bối cảnh bài toán *Complex Engineering Problem*. |
| **02:00 – 05:00** | 3 phút | **Phần 2:** Kiến trúc hệ thống, Ranh giới Tự chủ Kỹ thuật (Technical Ownership) & Cơ chế Anti-Hallucination | Slide 4–7 | **Lê Thanh Tâm** *(AI/RAG)* & **Lê Văn Nghĩa** *(Infra/DB)* | **CỐT LÕI** — Bảo vệ năng lực tự code RAG Pipeline, không phải API Wrapper. |
| **05:00 – 11:00** | 6 phút | **Phần 3:** Demo Live End-to-End qua 3 vai trò (**Admin → Lecturer → Student**) | Live Web App (`http://localhost` / Production URL) | **Lê Thanh Tâm** *(điều khiển + giải thích RAG/Quiz)* & **Lê Thị Diễm Trinh** *(nhấn mạnh UI/UX NotebookLM & PDF Viewer)* | **CỐT LÕI** — Chứng minh sản phẩm chạy thật, đồng bộ 3 lớp, không bịa đặt. |
| **11:00 – 13:00** | 2 phút | **Phần 4:** Kết quả Kiểm thử (Pytest, Vitest), RAG Benchmark (94 câu / 3 môn), Failure Analysis & AI Usage Disclosure | Slide 8–10 | **Lê Thị Thanh Nguyệt** *(QA/Test)* & **Kiều Minh Thư** *(Evaluation/Disclosure)* | **CỐT LÕI** — Nhóm trưởng sẵn sàng giải thích công thức metrics & 3 ca lệch `Q04, Q14, Q15`. |
| **13:00 – 14:30** | 1.5 phút | **Phần 5:** Kết luận, Hạn chế trung thực & Hướng phát triển tiếp theo | Slide 11–12 | **Lê Thanh Tâm** *(Leader)* | **CỐT LÕI** — Mở đầu mượt mà cho phần Q&A với Hội đồng. |

> [!IMPORTANT]
> **Nguyên tắc phân công khi Hội đồng yêu cầu rút ngắn thời gian (ví dụ chỉ cho 10 phút):**
> **Lê Thanh Tâm** đảm nhiệm toàn bộ Phần 1, Phần 2, Phần 3 (rút gọn thao tác phụ) và Phần 5; **Lê Văn Nghĩa** hỗ trợ mở code/hạ tầng nếu hỏi sâu DevOps; **Lê Thị Thanh Nguyệt** hoặc **Kiều Minh Thư** chốt nhanh slide Kiểm thử & AI Disclosure trong 60 giây. Toàn bộ phần RAG (`extractor`, `chunker`, `retriever`, `generator`, `evaluator`, `quiz_generator`) **bắt buộc** Nhóm trưởng và Backend team nắm trọn để giải thích code trực tiếp.

---

## 2. DỮ LIỆU & TÀI KHOẢN DEMO THỰC TẾ TRONG REPOSITORY

Tất cả tài khoản dưới đây được khởi tạo trực tiếp bởi `backend/scripts/seed_defense_data.py` (`run_seed`). Nếu chạy lại script với cờ `--reset`, trạng thái sẽ quay về chính xác bộ dữ liệu chuẩn này:

| Vai trò | Email đăng nhập | Mật khẩu | Thông tin & Mục đích trong Demo |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@duytan.edu.vn` | `Admin@123456` | Quản trị viên hệ thống: quản lý user, tạo tài khoản Giảng viên, cấu hình tham số RAG & chạy Live Benchmark. *(Tài khoản phụ: `admin.academic@duytan.edu.vn` / `Admin@123456`)* |
| **Lecturer** | `lecturer@duytan.edu.vn` | `Password@123` | **TS. Hong Soon Goo** — Giảng viên phụ trách cả 3 môn: `CMU-SE 450` (`SS450A`), `CMU-SE 403` (`SS403B`), `CMU-SE 433` (`SS433C`). *(Tài khoản phụ: `lecturer2@duytan.edu.vn`, `lecturer3@duytan.edu.vn`)* |
| **Student** | `student@duytan.edu.vn` | `Password@123` | **Lê Thanh Tâm** (MSSV `28211101234`): đã ghi danh sẵn `CMU-SE 450` và `CMU-SE 403`; **cố tình chưa ghi danh `CMU-SE 433`** để demo nhập mã `SS433C` trực tiếp. Có sẵn lịch sử 5 lần làm Quiz ở `CMU-SE 450` (`4.5 → 6.0 → 7.0 → 8.5 → 9.2`). |

### Dữ liệu môn học, file upload mẫu và câu bẫy đã chuẩn bị sẵn

- **3 môn học trong DB (`backend/scripts/seed_defense_data.py:199-270`):**
  - `CMU-SE 450` — Mã ghi danh **`SS450A`** (10 sinh viên, 3 PDF = 13 trang / 33 chunks, 3 đề quiz, 19 lượt làm bài).
  - `CMU-SE 403` — Mã ghi danh **`SS403B`** (8 sinh viên, 2 PDF, 2 đề quiz, 10 lượt làm bài).
  - `CMU-SE 433` — Mã ghi danh **`SS433C`** (7 sinh viên, 3 PDF, 2 đề quiz, 8 lượt làm bài).
- **File PDF mẫu cho màn upload live của Lecturer:** `demo_assets/sample_upload_lecture.pdf` (3 trang, tạo bởi `backend/scripts/prepare_defense_assets.py`).
- **Câu hỏi trong tài liệu đề xuất cho Student (`CMU-SE 450`):**
  - Câu chuẩn tiếng Việt có dấu: *"Ngưỡng Cosine Similarity tối thiểu trong SmartStudy AI được cấu hình là bao nhiêu và cơ chế chống ảo giác hoạt động như thế nào?"*
  - Câu test không dấu (chứng minh Hybrid normalization `strip_vietnamese_accents`): *"Co che chong ao giac trong SmartStudy AI hoat dong nhu the nao?"*
- **Câu hỏi bẫy ngoài phạm vi (`Q50_TRAP` trong `backend/data/ground_truth_eval.json:450-458` & `scripts/preflight_check.py:308`):**
  - *"Giá vàng SJC hôm nay tại thị trường Việt Nam giao dịch ở mức bao nhiêu?"* (hoặc hỏi ngắn: *"Giá vàng hôm nay bao nhiêu?"*).

---

## 3. LỜI THOẠI MẪU & KỊCH BẢN CHUYỂN CẢNH (PHÚT 0–15)

### Phút 00:00 – 02:00 | Phần 1: Mở đầu học thuật & Đặt vấn đề (Slide 1–3)

> **Lời thoại mẫu (Lê Thanh Tâm):**
> *"Kính thưa Quý Thầy, Cô trong Hội đồng chấm khóa luận tốt nghiệp. Em là Lê Thanh Tâm, đại diện cho nhóm C1SE.60 gồm 5 thành viên dưới sự hướng dẫn của Tiến sĩ Hong Soon Goo. Hôm nay, nhóm chúng em xin trình bày đồ án tốt nghiệp: **SmartStudy AI — Hệ thống Trợ lý Học tập Cá nhân hóa dựa trên kiến trúc RAG (SS-APLA)** dành cho sinh viên và giảng viên.*
>
> *Thưa Quý Thầy/Cô, trong bối cảnh sinh viên hiện nay thường xuyên sử dụng các công cụ AI đại trà như ChatGPT để ôn tập giáo trình PDF, thực tế phát sinh 3 vấn đề nghiêm trọng:*
> *Thứ nhất là **ảo giác thông tin (Hallucination)** — AI sẵn sàng bịa ra câu trả lời nghe rất thuyết phục dù nội dung đó không hề có trong slide của giảng viên.*
> *Thứ hai là **thiếu truy xuất nguồn gốc (No Page-Level Traceability)** — sinh viên không biết AI lấy kiến thức từ file nào, trang nào để kiểm chứng lại.*
> *Thứ ba là **thiếu bối cảnh môn học và vòng lặp ôn tập (No Academic Isolation & Closed-Loop Learning)** — các câu hỏi giữa nhiều môn học bị trộn lẫn và AI không nắm được lỗ hổng kiến thức sau khi sinh viên làm bài kiểm tra.*
>
> *Từ bài toán đó, nhóm C1SE.60 xây dựng SmartStudy AI với 4 trụ cột giải quyết: (1) Cách ly dữ liệu đa tầng theo `course_id`, (2) Trích dẫn chính xác đến số trang PDF gốc kèm trình xem ảnh trang tài liệu trực tiếp, (3) Chốt chặn Guardrail từ chối trả lời câu hỏi ngoài giáo trình, và (4) Vòng lặp học tập khép kín từ Practice Quiz đến phân tích chủ đề yếu gắn số trang tài liệu."*

---

### Phút 02:00 – 05:00 | Phần 2: Kiến trúc hệ thống & Ranh giới Tự chủ Kỹ thuật (Slide 4–7)

> **Lời thoại mẫu (Lê Thanh Tâm & Lê Văn Nghĩa):**
> *(Slide Kiến trúc hệ thống)*
> *"Về kiến trúc tổng thể, giao diện người dùng được phát triển bằng React 18, TypeScript và Vite, kết nối qua Nginx Reverse Proxy đến Backend FastAPI. Lớp lưu trữ được tách bạch rõ ràng theo bản chất dữ liệu: PostgreSQL (hoặc SQLite chế độ WAL khi dev local) quản lý dữ liệu quan hệ gồm 13 bảng nghiệp vụ; ChromaDB lưu trữ Dense Vector Embeddings với metric Cosine; và hệ thống file cục bộ lưu tài liệu PDF gốc.*
>
> *(Slide Technical Ownership — Ranh giới Tự chủ Kỹ thuật)*
> *Đặc biệt, để trả lời rõ ràng câu hỏi hệ thống này có phải chỉ là gọi API LLM hay không, nhóm xin phân tách rạch ròi phần tự chủ kỹ thuật do nhóm tự thiết kế và lập trình 100%:*
> *1. **Ingestion Pipeline tự chủ:** Dùng PyMuPDF đọc PDF theo từng trang, chuẩn hóa Unicode `NFKC` và xử lý lỗi dấu tiếng Việt, sau đó qua `RecursivePageChunker` cắt đoạn (`chunk_size = 600`, `overlap = 100`) nhưng luôn giữ metadata `page_number` và `document_id`.*
> *2. **Course-Scoped Retrieval & Chống ảo giác:** Khi truy vấn, `CourseScopedRetriever` ép lọc cứng theo `course_id` và `selected_document_ids` ở tầng VectorDB. Chúng em không dùng công thức độ tương đồng mặc định thô, mà xây dựng hàm `compute_grounded_similarity` kết hợp độ phủ từ khóa ngữ nghĩa tiếng Việt (hỗ trợ cả có dấu và không dấu qua `NFKD`) với danh sách lọc `GENERIC_FRAMING_BIGRAMS` nhằm tránh nhiễu các cụm từ khung câu hỏi như 'cho mình hỏi', 'trong tài liệu'. Nếu mọi đoạn văn bản dưới ngưỡng `cosine_threshold = 0.50`, Guardrail ngắt ngay luồng sinh văn bản mà không tiêu tốn token gọi LLM.*
> *3. **Citation Mapping Engine & SSE Streaming:** Các đoạn trích được gắn nhãn `[1]`, `[2]` trước khi đưa vào `GroundedPromptBuilder`, và sau khi LLM sinh luồng SSE qua FastAPI `StreamingResponse`, backend rà soát lại các badge `[n]` thực sự xuất hiện để ánh xạ đúng file PDF và trang gốc, tuyệt đối không để mô hình tự bịa số trang.*
> *4. **Adaptive Quiz & Study Advisor:** Sinh đề trắc nghiệm 20–30 câu theo từng batch nhỏ có kiểm tra Pydantic Schema, chấm điểm hoàn toàn trên server, rồi dùng `StudyAdvisorService` gom các câu sai theo chủ đề kèm file và số trang để sinh viên ôn tập đúng trọng tâm."*

> **Câu chuyển cảnh sang Demo (Phút 05:00):**
> *"Để Quý Thầy/Cô có cái nhìn trực quan nhất về toàn bộ luồng dữ liệu vừa trình bày, em xin phép chuyển từ slide sang màn hình **Demo trực tiếp hệ thống SmartStudy AI** đã được khởi tạo dữ liệu thực tế."*

---

### Phút 05:00 – 11:00 | Phần 3: KỊCH BẢN DEMO LIVE TỪNG CÚ CLICK (6 PHÚT)

#### Giai đoạn A — Vai trò ADMIN (`05:00 – 06:30`, ~1.5 phút)

| Bước | Thao tác Click trên màn hình | Kết quả quan sát được trên UI | Điểm kỹ thuật nói kèm (Lời thoại ngắn) |
| :--- | :--- | :--- | :--- |
| **A1** | Mở trình duyệt tại URL ứng dụng → Bấm nút Đăng nhập → Nhập `admin@duytan.edu.vn` / `Admin@123456` → Bấm **Đăng nhập**. | Vào giao diện chính. Sidebar trái hiển thị đầy đủ các mục quản trị: Quản lý người dùng, Benchmark & Cấu hình RAG. | *"Trước hết, em đăng nhập với quyền **Admin**. Hệ thống xác thực bằng JWT `HS256` kèm cơ chế `token_version` trong DB để hỗ trợ thu hồi phiên ngay lập tức."* |
| **A2** | Bấm mục **Quản lý người dùng** (`AdminUsersView`) → Bấm nút **Tạo tài khoản Giảng viên**. | Mở modal tạo tài khoản cho vai trò `LECTURER`. *(Có thể điền mẫu hoặc giải thích nhanh form tạo giảng viên rồi đóng nếu không muốn làm rác danh sách seed)*. | *"Theo thiết kế RBAC 3 vai trò, sinh viên có thể tự đăng ký với email `@duytan.edu.vn` và MSSV 11 chữ số, nhưng tài khoản Giảng viên bắt buộc phải do Admin cấp nhằm bảo toàn quyền quản trị học liệu."* |
| **A3** | Bấm mục **RAG Benchmark & Cấu hình** (`BenchmarkView`). Chỉ trỏ vào 4 thông số đang active: `Cosine Threshold = 0.50`, `Top-K = 4`, `Chunk Size = 600`, `Overlap = 100`. | Các card tham số hiển thị giá trị lấy từ bảng `rag_configs` (Single Source of Truth). | *"Tại màn hình Admin, tham số RAG được lưu tập trung trong DB. Thay đổi ở đây sẽ áp dụng đồng nhất cho luồng chat và luồng đánh giá."* |
| **A4** | Chọn bộ dữ liệu **CMU-SE 450 (58 câu)** → Bấm nút **Chạy Benchmark (Run Evaluation)**. | Sau ~1–2 giây, bảng kết quả trả về số liệu thực nghiệm: `Recall@4 = 100.0%`, `Citation Accuracy = 93.02%`, `Hallucination Rate = 0.0%`, `Trap Detection = 100.0%`, kèm chỉ số Latency Retrieval cục bộ. | *"Đây là kết quả đo định lượng trực tiếp trên 58 câu hỏi Ground-Truth của môn CMU-SE 450, gồm 43 câu kiến thức và 15 câu bẫy. Hệ thống đạt 100% Recall@4 và 0% Hallucination."* |
| **A5** | Bấm **Đăng xuất** ở góc dưới Sidebar để chuyển vai trò. | Trở về màn hình đăng nhập sạch token. | *"Em xin phép chuyển sang góc nhìn của **Giảng viên**."* |

---

#### Giai đoạn B — Vai trò LECTURER (`06:30 – 08:00`, ~1.5 phút)

| Bước | Thao tác Click trên màn hình | Kết quả quan sát được trên UI | Điểm kỹ thuật nói kèm (Lời thoại ngắn) |
| :--- | :--- | :--- | :--- |
| **B1** | Đăng nhập với tài khoản `lecturer@duytan.edu.vn` / `Password@123`. | Vào trang chủ Giảng viên (TS. Hong Soon Goo). Sidebar **khóa** các menu Admin (`AdminUsersView`, `BenchmarkView`). | *"Với tài khoản Giảng viên, menu quản trị và Benchmark đã được phân quyền khóa cả ở Frontend lẫn API Backend (`require_roles`)."* |
| **B2** | Mở danh sách Môn học hoặc tab Quản lý môn → Chỉ vào thẻ của 3 môn (`CMU-SE 450`, `CMU-SE 403`, `CMU-SE 433`) và **mã ghi danh 6 ký tự** (`SS450A`, `SS403B`, `SS433C`). | Hiển thị rõ Mã môn học (ví dụ `CMU-SE 433`) tách biệt với Mã ghi danh (`SS433C`). | *"Mỗi môn học có một mã ghi danh ngẫu nhiên 6 ký tự tách biệt hoàn toàn với mã môn học để chống sinh viên đoán mã vào lớp trái phép."* |
| **B3** | Chọn môn **CMU-SE 450** → Vào mục **Tài liệu** (`DocumentsView`) → Bấm **Upload PDF** → Chọn file `demo_assets/sample_upload_lecture.pdf` (3 trang). | Thanh trạng thái hiển thị tiến trình `uploading` → `processing` → `indexed` (**3 trang**). | *"Khi em upload file PDF 3 trang lên, Backend tự kiểm tra magic bytes `%PDF-`, dùng PyMuPDF tách trang, chuẩn hóa NFKC tiếng Việt, cắt chunk và ghi đồng bộ sang cả PostgreSQL lẫn ChromaDB. Nếu lỗi giữa chừng sẽ rollback ChromaDB để tránh vector mồ côi."* |
| **B4** | Bấm vào mục **Thống kê / Analytics** (`AnalyticsView`) *(và **Sinh viên** `StudentsView` nếu kịp)*. | Hiển thị biểu đồ tiến độ làm bài Quiz, điểm trung bình, số lượt hỏi đáp của sinh viên trong môn `CMU-SE 450`. | *"Giảng viên có thể theo dõi tổng quan mức độ tương tác và các chủ đề mà lớp đang gặp khó khăn để điều chỉnh bài giảng."* |
| **B5** | Bấm **Đăng xuất** để chuyển sang vai trò Sinh viên. | Quay lại màn hình đăng nhập. | *"Tiếp theo là luồng trải nghiệm quan trọng nhất của **Sinh viên**."* |

---

#### Giai đoạn C — Vai trò STUDENT (`08:00 – 11:00`, ~3 phút)

| Bước | Thao tác Click trên màn hình | Kết quả quan sát được trên UI | Điểm kỹ thuật nói kèm (Lời thoại ngắn) |
| :--- | :--- | :--- | :--- |
| **C1** | Đăng nhập `student@duytan.edu.vn` / `Password@123` (Sinh viên Lê Thanh Tâm). | Vào giao diện Sinh viên: chỉ thấy 2 môn `CMU-SE 450` và `CMU-SE 403` (chưa thấy `CMU-SE 433`). | *"Sinh viên Lê Thanh Tâm hiện chỉ được truy cập đúng 2 môn đã ghi danh là CMU-SE 450 và 403."* |
| **C2** | Bấm nút **Tham gia môn học** (`EnrollModal`) → Gõ thử `CMU-SE 433` → Bấm xác nhận → Hệ thống báo lỗi → Xóa đi và nhập đúng mã **`SS433C`** → Bấm **Ghi danh**. | Lần 1 báo lỗi từ chối; lần 2 với `SS433C` ghi danh thành công và môn `CMU-SE 433` lập tức xuất hiện ở danh sách môn học. | *"Nhập mã môn `CMU-SE 433` hệ thống sẽ từ chối; chỉ khi nhập đúng mã bảo mật `SS433C` từ giảng viên, sinh viên mới được cấp quyền truy cập tài liệu của môn đó."* |
| **C3** | Chuyển lại môn **CMU-SE 450** → Vào không gian học tập **AI Chat** (`NotebookWorkspace`). Tại bảng **Nguồn tài liệu** (`SourcesPanel`) bên trái, tick/bỏ tick thử checkbox của 1–2 file PDF. | Danh sách tài liệu được chọn (`selected_document_ids`) cập nhật theo thời gian thực ngay bên trái khung chat. | *"Đây là giao diện lấy cảm hứng từ NotebookLM: sinh viên chủ động tick chọn chính xác những tài liệu nào được phép làm nguồn tham khảo cho câu trả lời."* |
| **C4** | Gõ câu hỏi trong phạm vi tài liệu: *"Cơ chế chống ảo giác và ngưỡng Cosine trong SmartStudy AI hoạt động như thế nào?"* *(hoặc bản không dấu)* → Bấm **Gửi**. | Câu trả lời xuất hiện từng chữ mượt mà qua **SSE Streaming**, kèm các badge trích dẫn số học thuật dạng **`[1]`**, **`[2]`** và thanh chỉ báo độ tương đồng. | *"Câu trả lời được truyền về theo luồng SSE từng token. Mọi nhận định đều được neo vào các thẻ nguồn `[1]`, `[2]` có thật trong giáo trình vừa tick."* |
| **C5** | Bấm trực tiếp vào badge **`[1]`** ngay trong câu trả lời của AI. | Bên phải trượt ra **`ContextualInspector` / `CitationDrawer`** (hoặc modal xem PDF) hiển thị **trọn trang PDF gốc** tương ứng (ảnh PNG render sắc nét 150 DPI từ PyMuPDF / xem PDF trực tiếp), có nút **Phóng to/Thu nhỏ (Zoom)** và **Chuyển trang (Prev/Next)**. | *"Khi bấm vào `[1]`, hệ thống không chỉ hiện một đoạn text khô khan mà dựng lại **trọn vẹn trang PDF gốc** từ file giảng viên đã upload, giúp sinh viên đối chiếu ngữ cảnh, sơ đồ và công thức ngay tại chỗ."* |
| **C6** | Gõ câu hỏi bẫy ngoài phạm vi: *"Giá vàng SJC hôm nay tại thị trường Việt Nam giao dịch ở mức bao nhiêu?"* → Bấm **Gửi**. | Guardrail kích hoạt tức thì: hệ thống trả về thông báo từ chối theo chuẩn học thuật (*không tìm thấy thông tin trong tài liệu môn học*), **0 badge trích dẫn**, không bịa đặt bất kỳ con số giá vàng nào. | *"Với câu hỏi bẫy hoàn toàn ngoài giáo trình, điểm tương đồng Cosine rơi dưới ngưỡng `0.50`, chốt chặn Anti-Hallucination ngắt ngay luồng sinh để bảo vệ tính trung thực học thuật tuyệt đối."* |
| **C7** | Bấm tab **Luyện tập Quiz** (`QuizView`) → Mở tab **Lịch sử làm bài** (`QuizHistoryView`) để thấy chuỗi điểm tiến bộ đã seed (`4.5 → 6.0 → 7.0 → 8.5 → 9.2/10`) → Bấm vào một bài Quiz gần nhất (hoặc mở bài Quiz 20 câu ở màn hình kết quả `QuizResultView`). | Hiển thị điểm số do Backend chấm, chi tiết từng câu đúng/sai, và khung **Lời khuyên ôn tập (`StudyAdvisor`)** nhóm lỗi sai theo chủ đề kèm **tên file PDF & số trang cụ thể** cần đọc lại. | *"Ở module Quiz, đề 20 đến 30 câu được sinh theo từng batch có kiểm tra cấu trúc JSON bằng Pydantic. Đáp án đúng tuyệt đối không gửi về trình duyệt khi đang thi mà chỉ được chấm trên server."* |
| **C8** | Trong khung Lời khuyên ôn tập, bấm nút **"Hỏi trợ lý AI về phần này"**. | Hệ thống tự động điều hướng về `ChatView` với câu hỏi gợi ý gắn sẵn đúng chủ đề yếu và tài liệu liên quan. | *"Nút này khép kín vòng lặp học tập: làm bài → phát hiện lỗ hổng kèm số trang → quay lại hỏi AI giải thích sâu ngay phần kiến thức còn yếu."* |

---

### Phút 11:00 – 13:00 | Phần 4: Kết quả Kiểm thử, Benchmark & AI Usage Disclosure (Slide 8–10)

> **Lời thoại mẫu (Lê Thị Thanh Nguyệt & Kiều Minh Thư):**
> *"Kính thưa Quý Thầy/Cô, về chất lượng phần mềm và thực nghiệm định lượng, nhóm đã kiểm chứng tự động trên toàn bộ hệ thống:*
> *- Về kiểm thử đơn vị và tích hợp: Backend đạt **81/81 test cases Pytest pass 100%** trên 17 file test; Frontend đạt **77/77 test cases Vitest pass 100%** trên 13 file test; script kiểm tra nhất quán 3 lớp dữ liệu (`check_data_consistency.py`) xác nhận 0 sai lệch giữa 8 tài liệu PDF, 247 chunks trong DB và 247 vectors trong ChromaDB.*
> *- Về đánh giá RAG Benchmark trên tổng cộng **94 câu hỏi Ground-Truth** across 3 môn (`CMU-SE 450` 58 câu, `CMU-SE 403` 18 câu, `CMU-SE 433` 18 câu): `Recall@4` đạt **100%** trên cả 3 môn, `Hallucination Rate` đạt **0.0%**, `Trap Detection` đạt **100%** (bao gồm 3 câu bẫy cận miền `near_domain`), và độ trễ truy xuất vector cục bộ chỉ dao động từ **20 đến 59 mili-giây**.*
> *- Nhóm cũng thẳng thắn phân tích 3 ca trượt `Citation Accuracy` trên tập `CMU-SE 450` (`93.02%` = 40/43 câu đúng file trích dẫn ưu tiên `[1]`): ở 3 câu `Q04`, `Q14`, `Q15`, tài liệu kỳ vọng vẫn nằm ở Top-2/Top-3 (`Recall@4` vẫn 100%), nhưng hệ thống xếp hạng `[1]` cho một tài liệu khác cùng môn có nội dung bổ trợ giải thích tương đồng — đây là bài toán multi-document aliasing mà nhóm dự kiến tối ưu bằng Cross-Encoder Reranker ở giai đoạn sau.*
>
> *Về mặt đạo đức học thuật và **AI Usage Disclosure Statement**, nhóm cam kết minh bạch mức độ hỗ trợ của AI trong quá trình phát triển: Backend & Core Logic **15%**, Frontend/UI **10%**, Testing **20%**, Documentation **15%**. Toàn bộ code do AI gợi ý đều được thành viên đọc hiểu, tái cấu trúc và kiểm thử lại, sẵn sàng mở mã nguồn giải thích trực tiếp bất kỳ dòng code nào theo yêu cầu của Hội đồng."*

---

### Phút 13:00 – 14:30 | Phần 5: Kết luận, Hạn chế & Hướng phát triển (Slide 11–12)

> **Lời thoại mẫu (Lê Thanh Tâm):**
> *"Tóm lại, nhóm C1SE.60 đã hoàn thành trọn vẹn mục tiêu của đồ án SmartStudy AI: xây dựng một nền tảng học tập cá nhân hóa chạy thực tế trên kiến trúc Docker Production, bảo đảm cách ly đa môn học, trích dẫn chính xác đến từng trang PDF gốc, và chống ảo giác hiệu quả với ngưỡng Cosine và Citation Verification Engine.*
>
> *Bên cạnh kết quả đạt được, nhóm nhận thức rõ 4 hạn chế kỹ thuật cần khắc phục trong phiên bản kế tiếp:*
> *1. Hiện tại hệ thống từ chối PDF dạng ảnh scan chưa qua lớp text; hướng tới cần tích hợp OCR (Tesseract/PaddleOCR) cho tài liệu quét.*
> *2. Xử lý upload và embedding PDF đang chạy đồng bộ trên HTTP request; cần chuyển sang hàng đợi bất đồng bộ (Celery + Redis) cho file lớn hoặc lượng truy cập đồng thời cao.*
> *3. Chưa tích hợp Rate Limiter chuyên dụng tầng ứng dụng (như SlowAPI/Redis) để giới hạn tần suất gọi LLM theo từng user.*
> *4. Truy vấn đang thực hiện đơn tầng qua Hybrid Similarity; việc bổ sung Multi-Query Decomposition và Cross-Encoder Reranking sẽ giúp nâng độ chính xác trích dẫn đối với câu hỏi tổng hợp liên chương và tránh lệch thứ tự `[1]` như ở 3 ca phân tích lỗi.*
>
> *Bài thuyết trình và phần Demo của nhóm C1SE.60 xin phép khép lại tại đây. Chúng em rất mong nhận được những ý kiến nhận xét, đóng góp và câu hỏi phản biện từ Quý Thầy, Cô trong Hội đồng. Xin trân trọng cảm ơn!"*

---

## 4. CHECKLIST 5 PHÚT TRƯỚC GIỜ G & PHƯƠNG ÁN DỰ PHÒNG (CONTINGENCY PLAN)

### Checklist kiểm tra 5 phút trước khi lên bục bảo vệ

1. **Môi trường trình duyệt (Chrome/Edge):**
   - [ ] **TẮT tính năng tự động dịch trang (Google Translate)** của trình duyệt đối với `localhost` / domain deploy — tránh dịch sai các thuật ngữ như `Recall@4`, `Cosine`, `SSE` hoặc làm gãy DOM React khi streaming.
   - [ ] Mở sẵn **3 cửa sổ/tab ẩn danh hoặc 3 Chrome Profile** riêng biệt (hoặc đăng nhập lần lượt sạch sẽ) để tránh xung đột `localStorage` token giữa Admin, Lecturer, Student nếu chuyển tab nhanh. Khuyến nghị chính: demo tuần tự 1 cửa sổ để chứng minh luồng Đăng xuất/Đăng nhập & RBAC rõ ràng.
   - [ ] Phóng to giao diện trình duyệt lên **110%–125%** (tùy máy chiếu phòng hội đồng) để Hội đồng ngồi xa nhìn rõ badge `[1]`, số trang PDF và điểm Quiz.
2. **Kiểm tra Health & Data Consistency trên terminal dự phòng (chạy trước khi vào phòng):**
   - [ ] Gọi `GET http://localhost:8000/api/v1/health` (hoặc qua Nginx `/api/v1/health`), xác nhận JSON trả về HTTP `200`, `database: "ok"`, `vector_store: "ok"`.
   - [ ] Chạy kiểm tra dữ liệu sạch sẽ trước giờ G (từ thư mục `backend/`):
     ```powershell
     python scripts/seed_defense_data.py --reset
     python scripts/check_data_consistency.py --strict
     ```
     Đảm bảo in ra: `Courses: 3 | Documents: 8 (INDEXED: 8) | DB Chunks: 247 | ChromaDB Vectors: 247 | Status: CONSISTENT`.
   - [ ] Chạy `python scripts/preflight_check.py` để xác minh toàn bộ luồng E2E (Health → Login → Benchmark → Upload PDF → Ask in-scope → Ask trap → Cleanup) pass 100% trước khi demo.
3. **Chuẩn bị file & tài nguyên mở nhanh:**
   - [ ] Đặt sẵn file `demo_assets/sample_upload_lecture.pdf` ở thư mục dễ chọn nhất (ví dụ Desktop hoặc `demo_assets/`).
   - [ ] Mở sẵn IDE (VS Code / Antigravity) ở workspace `SmartStudy` kèm file `02_CODEBASE_TRACEABILITY_MAP.md` để tra nhanh dòng code nếu Thầy/Cô yêu cầu **Live Code Explanation**.
   - [ ] Kiểm tra hạn mức / quota API Key (`GEMINI_API_KEY` hoặc `OPENAI_API_KEY`) nếu dự định chạy Live External LLM.

### Phương án Dự phòng (Contingency Plan) khi gặp sự cố tại phòng Hội đồng

| Tình huống sự cố | Dấu hiệu nhận biết | Hành động xử lý ngay lập tức (< 30 giây) |
| :--- | :--- | :--- |
| **1. Mạng Wi-Fi phòng hội đồng chập chờn hoặc mất Internet** | Backend gọi Gemini/OpenAI API bị timeout hoặc Frontend không kết nối server cloud. | **Chạy Local Docker / Local Uvicorn** kết hợp chuyển biến môi trường `LLM_PROVIDER=mock` (`GroundedMockLLMService`). Giải thích minh bạch với Hội đồng: *"Do mạng phòng không ổn định với API ngoài, em xin phép chuyển sang engine Local Grounded Synthesizer — toàn bộ PyMuPDF, ChromaDB Vector Search, Cosine Guardrail và Citation Mapping vẫn chạy thật 100% trên dữ liệu thật."* |
| **2. API Key ngoài bị hết Quota / Rate Limit `429`** | `ChatView` báo lỗi từ provider hoặc stream dừng đột ngột. | Bật chế độ dự phòng `LLM_PROVIDER=mock` trong `.env` và restart backend container/server trong 5 giây. Nhấn mạnh với Hội đồng rằng Retrieval, Guardrail (`0.50`) và `CitationDrawer` hoàn toàn độc lập với LLM API ngoài. |
| **3. Upload file mẫu bị trùng Hash (do lỡ demo thử trước đó mà chưa xóa)** | `DocumentsView` báo tài liệu đã tồn tại trong môn học (SHA-256 deduplication hoạt động!). | Tận dụng luôn làm điểm cộng bảo mật: *"Thưa Thầy/Cô, hệ thống vừa bắt đúng cơ chế chống trùng lặp SHA-256 mà nhóm thiết kế"* — sau đó bấm xóa file cũ đó rồi upload lại để trình diễn luồng `uploading → processing → indexed`, hoặc chọn file mẫu phụ thứ 2. |
| **4. Máy tính demo bị treo / Lỗi cổng Docker đột xuất** | Không mở được web app sau 30 giây xử lý. | Chuyển ngay sang **Video Demo dự phòng (~3 phút, độ phân giải 1080p đã quay sẵn toàn bộ luồng Admin → Lecturer → Student → Full PDF Viewer → Trap → Quiz)** lưu sẵn cùng thư mục slide, và vẫn mở code trên IDE để trả lời phần Live Code Explanation của Hội đồng. |
