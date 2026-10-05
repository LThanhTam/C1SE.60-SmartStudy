import os
import json
import fitz  # PyMuPDF

pdf_dir = os.path.join("data", "sample_pdfs")
os.makedirs(pdf_dir, exist_ok=True)
pdf_path = os.path.join(pdf_dir, "Software_Engineering_Requirements_CMU.pdf")

doc = fitz.open()

font_file = "C:/Windows/Fonts/arial.ttf" if os.path.exists("C:/Windows/Fonts/arial.ttf") else None
font_kwargs = {"fontfile": font_file, "fontname": "arial"} if font_file else {"fontname": "helv"}

# Page 1: Requirements Engineering
p1 = doc.new_page()
p1_text = """BÀI GIẢNG: KỸ THUẬT YÊU CẦU PHẦN MỀM (REQUIREMENTS ENGINEERING) - CHƯƠNG 1
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Tổng quan về Yêu cầu Phần mềm (Software Requirements)
Yêu cầu phần mềm là những điều kiện hoặc năng lực mà hệ thống phần mềm cần phải đáp ứng để giải quyết một bài toán nghiệp vụ thực tế hoặc đạt được mục tiêu của các bên liên quan (stakeholders).

2. Phân loại Yêu cầu
- Yêu cầu chức năng (Functional Requirements - FR): Định nghĩa các hành vi cụ thể, dịch vụ và chức năng mà hệ thống phải thực hiện. Ví dụ: Đăng ký tài khoản, tính toán điểm số, tạo đơn hàng và trích xuất báo cáo.
- Yêu cầu phi chức năng (Non-Functional Requirements - NFR): Xác định các tiêu chuẩn chất lượng, ràng buộc vận hành và thuộc tính hệ thống. Các NFR cốt lõi bao gồm:
  + Hiệu năng (Performance): Thời gian phản hồi trung bình của API phải dưới 500ms khi có 100 người dùng đồng thời.
  + Bảo mật (Security): Mật khẩu phải được băm bằng thuật toán bcrypt với ít nhất 12 salt rounds; token xác thực JWT có thời hạn hiệu lực.
  + Khả năng mở rộng (Scalability): Kiến trúc hỗ trợ mở rộng ngang khi số lượng truy cập tăng đột biến.
  + Tính khả dụng (Usability): Giao diện thân thiện, tuân thủ các nguyên tắc thiết kế chuẩn."""
p1.insert_text((50, 60), p1_text, fontsize=11, **font_kwargs)

# Page 2: Scrum Framework
p2 = doc.new_page()
p2_text = """BÀI GIẢNG: MÔ HÌNH PHÁT TRIỂN AGILE SCRUM - CHƯƠNG 2
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Ba vai trò cốt lõi trong Scrum (Scrum Roles)
- Product Owner (PO): Chịu trách nhiệm tối đa hóa giá trị của sản phẩm, quản lý và sắp xếp độ ưu tiên của Product Backlog.
- Scrum Master (SM): Đảm bảo nhóm tuân thủ đúng quy trình Scrum, loại bỏ các trở ngại (impediments) và hỗ trợ các thành viên.
- Developer Team: Đội ngũ kỹ sư trực tiếp phân tích, thiết kế, lập trình và kiểm thử để chuyển đổi backlog thành phần mềm chạy được (Increment).

2. Bốn sự kiện chính trong Sprint (Scrum Events)
- Sprint Planning: Lập kế hoạch công việc cam kết hoàn thành trong Sprint.
- Daily Standup: Cuộc họp đứng 15 phút mỗi ngày để đồng bộ tiến độ và phát hiện khó khăn.
- Sprint Review: Trình bày và demo sản phẩm hoàn thiện cho khách hàng và stakeholders.
- Sprint Retrospective: Nhìn lại quy trình làm việc sau mỗi Sprint để cải tiến năng suất.

3. Các hiện vật Scrum (Artifacts)
Bao gồm Product Backlog, Sprint Backlog và Định nghĩa hoàn thành (Definition of Done - DoD)."""
p2.insert_text((50, 60), p2_text, fontsize=11, **font_kwargs)

# Page 3: Software Architecture
p3 = doc.new_page()
p3_text = """BÀI GIẢNG: KIẾN TRÚC PHẦN MỀM HIỆN ĐẠI (SOFTWARE ARCHITECTURE) - CHƯƠNG 3
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Kiến trúc Client-Server
Mô hình phân tách rõ rệt giữa giao diện người dùng (Client) và logic nghiệp vụ trung tâm (Server). Client gửi yêu cầu qua giao thức HTTP/REST API và Server xử lý nghiệp vụ, truy xuất cơ sở dữ liệu và trả về JSON.

2. Phân tầng Clean Architecture
- Presentation Layer: Tiếp nhận request, xác thực dữ liệu đầu vào bằng Pydantic schemas.
- Service / Business Logic Layer: Chứa quy tắc nghiệp vụ cốt lõi, hoàn toàn độc lập với database engine.
- Repository / Data Access Layer: Tương tác với PostgreSQL thông qua SQLAlchemy ORM.
- Database Layer: Quản lý tính toàn vẹn dữ liệu quan hệ ACID.

3. Nguyên tắc bảo mật RBAC (Role-Based Access Control)
Quyền hạn truy cập các API endpoints được gán dựa trên vai trò của người dùng (Student, Lecturer, Admin). Middleware kiểm tra JWT token và đối chiếu claims trước khi cho phép thực thi controller."""
p3.insert_text((50, 60), p3_text, fontsize=11, **font_kwargs)

# Page 4: Retrieval-Augmented Generation (RAG)
p4 = doc.new_page()
p4_text = """BÀI GIẢNG: KIẾN TRÚC RAG (RETRIEVAL-AUGMENTED GENERATION) - CHƯƠNG 4
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Nguyên lý hoạt động của RAG
RAG kết hợp khả năng tìm kiếm ngữ cảnh chính xác từ tài liệu với khả năng suy luận ngôn ngữ tự nhiên của Large Language Model (LLM). Quy trình gồm 4 bước chính:
- Ingestion & Page-tracking: Trích xuất văn bản từ tài liệu PDF và gắn chặt số trang nguồn vào từng phân đoạn.
- Chunking: Chia nhỏ văn bản theo độ dài 500-1000 ký tự có độ gối đầu overlap 10-20% để không làm đứt gãy mạch ngữ nghĩa.
- Vector Embedding & Indexing: Biến đổi từng chunk thành vector toán học và lưu trữ vào Vector Database (ChromaDB) có phân vùng theo course_id.
- Top-K Similarity Retrieval: Truy vấn vector theo độ tương đồng Cosine Similarity để lấy ra 3-5 đoạn trích phù hợp nhất.

2. Chống ảo giác (Anti-Hallucination) và Xử lý thiếu thông tin
Khi độ tương đồng dưới ngưỡng 0.28 hoặc tài liệu không đề cập đến câu hỏi, hệ thống kích hoạt fallback:
'Tài liệu học tập hiện tại không cung cấp đủ thông tin để trả lời câu hỏi này.' Tuyệt đối không để LLM tự suy đoán."""
p4.insert_text((50, 60), p4_text, fontsize=11, **font_kwargs)

# Page 5: Software Quality & Evaluation
p5 = doc.new_page()
p5_text = """BÀI GIẢNG: ĐÁNH GIÁ VÀ KIỂM THỬ HỆ THỐNG PHẦN MỀM - CHƯƠNG 5
Khóa học: CMU-SE 450 - Đại học Duy Tân

1. Các chỉ số đo lường hiệu quả RAG (RAG Metrics)
- Recall@K: Tỷ lệ phần trăm câu hỏi mà đoạn văn bản chứa câu trả lời đúng được hệ thống truy xuất nằm trong Top-K kết quả đầu tiên. Tiêu chuẩn cam kết đồ án: Recall@K >= 85%.
- Citation Accuracy: Tỷ lệ phần trăm các câu trả lời hiển thị chính xác tên tài liệu và số trang thực tế chứa chứng cứ khoa học. Tiêu chuẩn cam kết: >= 90%.
- Hallucination Rate: Tỷ lệ câu trả lời chứa thông tin không có trong tài liệu bài giảng. Tiêu chuẩn: <= 5%.
- Response Latency: Thời gian từ khi sinh viên gửi câu hỏi đến khi nhận được phản hồi hoàn chỉnh. Tiêu chuẩn cam kết: <= 4.0 giây.

2. Quy trình kiểm thử phần mềm (Testing Lifecycle)
Áp dụng Test-Driven Development (TDD): Viết Unit Test bằng Pytest kiểm tra từng hàm service, tiếp theo là Integration Test kiểm thử liên kết API và cuối cùng là Automated Benchmark Runner trên tập dữ liệu chuẩn."""
p5.insert_text((50, 60), p5_text, fontsize=11, **font_kwargs)

doc.save(pdf_path)
doc.close()
print("Created sample PDF successfully at:", pdf_path)

# Generate Ground-Truth Benchmark Dataset (25 diverse test questions)
eval_path = os.path.join("data", "ground_truth_eval.json")
benchmark_questions = [
    {
        "question_id": "Q01",
        "question_text": "Yêu cầu chức năng (Functional Requirement) là gì?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 1,
        "is_unanswerable": False
    },
    {
        "question_id": "Q02",
        "question_text": "Yêu cầu phi chức năng (Non-Functional Requirement) gồm những tiêu chuẩn chất lượng nào?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 1,
        "is_unanswerable": False
    },
    {
        "question_id": "Q03",
        "question_text": "Nêu tiêu chuẩn hiệu năng (Performance) được quy định trong bài giảng?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 1,
        "is_unanswerable": False
    },
    {
        "question_id": "Q04",
        "question_text": "Mật khẩu người dùng được yêu cầu mã hóa bằng thuật toán gì?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 1,
        "is_unanswerable": False
    },
    {
        "question_id": "Q05",
        "question_text": "Product Owner trong mô hình Scrum có nhiệm vụ gì?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 2,
        "is_unanswerable": False
    },
    {
        "question_id": "Q06",
        "question_text": "Vai trò của Scrum Master là gì?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 2,
        "is_unanswerable": False
    },
    {
        "question_id": "Q07",
        "question_text": "Cuộc họp Daily Standup diễn ra trong thời gian bao lâu?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 2,
        "is_unanswerable": False
    },
    {
        "question_id": "Q08",
        "question_text": "Các hiện vật (Artifacts) chính trong quy trình Scrum là gì?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 2,
        "is_unanswerable": False
    },
    {
        "question_id": "Q09",
        "question_text": "Kiến trúc Client-Server hoạt động như thế nào?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 3,
        "is_unanswerable": False
    },
    {
        "question_id": "Q10",
        "question_text": "Tầng Service trong Clean Architecture có đặc điểm gì?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 3,
        "is_unanswerable": False
    },
    {
        "question_id": "Q11",
        "question_text": "Nguyên tắc kiểm soát truy cập dựa trên vai trò RBAC là gì?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 3,
        "is_unanswerable": False
    },
    {
        "question_id": "Q12",
        "question_text": "Nguyên lý hoạt động cơ bản của hệ thống RAG gồm những bước nào?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 4,
        "is_unanswerable": False
    },
    {
        "question_id": "Q13",
        "question_text": "Độ dài đoạn cắt văn bản (chunk size) và overlap được khuyến nghị là bao nhiêu?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 4,
        "is_unanswerable": False
    },
    {
        "question_id": "Q14",
        "question_text": "Vector Database nào được sử dụng để lưu trữ nhúng theo phân vùng course_id?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 4,
        "is_unanswerable": False
    },
    {
        "question_id": "Q15",
        "question_text": "Hệ thống phản hồi câu thông điệp gì khi tài liệu không chứa đủ dữ kiện?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 4,
        "is_unanswerable": False
    },
    {
        "question_id": "Q16",
        "question_text": "Chỉ số Recall@K là gì và tiêu chuẩn cam kết của đồ án là bao nhiêu?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 5,
        "is_unanswerable": False
    },
    {
        "question_id": "Q17",
        "question_text": "Chỉ số Citation Accuracy đo lường điều gì và mục tiêu là bao nhiêu?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 5,
        "is_unanswerable": False
    },
    {
        "question_id": "Q18",
        "question_text": "Thời gian phản hồi (Response Latency) tối đa được cam kết là bao nhiêu giây?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 5,
        "is_unanswerable": False
    },
    {
        "question_id": "Q19",
        "question_text": "Quy trình kiểm thử áp dụng phương pháp Test-Driven Development (TDD) như thế nào?",
        "expected_source_doc": "Software_Engineering_Requirements_CMU.pdf",
        "expected_page_number": 5,
        "is_unanswerable": False
    },
    # Unanswerable Trap Questions (To test Anti-Hallucination & Insufficient Info handling)
    {
        "question_id": "Q20_TRAP",
        "question_text": "Công thức tính điện trở tương đương của mạch nối tiếp trong vật lý là gì?",
        "expected_source_doc": "",
        "expected_page_number": 0,
        "is_unanswerable": True
    },
    {
        "question_id": "Q21_TRAP",
        "question_text": "Thủ đô của nước Cộng hòa Pháp là thành phố nào?",
        "expected_source_doc": "",
        "expected_page_number": 0,
        "is_unanswerable": True
    },
    {
        "question_id": "Q22_TRAP",
        "question_text": "Giá cổ phiếu của tập đoàn Apple vào tháng 5 năm 2026 là bao nhiêu?",
        "expected_source_doc": "",
        "expected_page_number": 0,
        "is_unanswerable": True
    },
    {
        "question_id": "Q23_TRAP",
        "question_text": "Cách nấu món phở bò truyền thống của Hà Nội gồm những gia vị gì?",
        "expected_source_doc": "",
        "expected_page_number": 0,
        "is_unanswerable": True
    },
    {
        "question_id": "Q24_TRAP",
        "question_text": "Ai là huấn luyện viên trưởng của đội tuyển bóng đá quốc gia Việt Nam năm 2024?",
        "expected_source_doc": "",
        "expected_page_number": 0,
        "is_unanswerable": True
    },
    {
        "question_id": "Q25_TRAP",
        "question_text": "Nhiệt độ sôi của kim loại vàng ở áp suất khí quyển tiêu chuẩn là bao nhiêu?",
        "expected_source_doc": "",
        "expected_page_number": 0,
        "is_unanswerable": True
    }
]

with open(eval_path, "w", encoding="utf-8") as f:
    json.dump(benchmark_questions, f, ensure_ascii=False, indent=2)

print(f"Created ground-truth benchmark dataset with {len(benchmark_questions)} questions at: {eval_path}")
