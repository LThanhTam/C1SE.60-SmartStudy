import sys
import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

sys.path.append(r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\backend")
from doc_helpers import (
    style_document,
    add_custom_heading,
    add_body_p,
    add_styled_table,
    add_callout,
)


def add_common_header_vi(doc, sprint_num, sprint_title, date_range):
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(0)
    p_meta.paragraph_format.space_after = Pt(2)
    r1 = p_meta.add_run("BỘ GIÁO DỤC VÀ ĐÀO TẠO • ĐẠI HỌC DUY TÂN\n")
    r1.font.name = "Calibri"
    r1.font.size = Pt(10)
    r1.bold = True
    r1.font.color.rgb = RGBColor(100, 116, 139)
    r2 = p_meta.add_run("VIỆN ĐÀO TẠO VÀ NGHIÊN CỨU QUỐC TẾ (IS)\n")
    r2.font.name = "Calibri"
    r2.font.size = Pt(11)
    r2.bold = True
    r2.font.color.rgb = RGBColor(30, 58, 138)
    r3 = p_meta.add_run("CHƯƠNG TRÌNH TIÊN TIẾN CARNEGIE MELLON UNIVERSITY (CMU-SE)")
    r3.font.name = "Calibri"
    r3.font.size = Pt(10)
    r3.font.color.rgb = RGBColor(71, 85, 105)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(14)
    p_title.paragraph_format.space_after = Pt(4)
    rt = p_title.add_run(f"BÁO CÁO TỔNG KẾT HOÀN THÀNH SPRINT {sprint_num} (CMU-SE 450)\n")
    rt.font.name = "Calibri"
    rt.font.size = Pt(16)
    rt.bold = True
    rt.font.color.rgb = RGBColor(30, 58, 138)
    
    rt_sub = p_title.add_run(f"ĐỀ TÀI: SMARTSTUDY AI (SS-APLA)\nCHỦ ĐỀ: {sprint_title.upper()}")
    rt_sub.font.name = "Calibri"
    rt_sub.font.size = Pt(12)
    rt_sub.bold = True
    rt_sub.font.color.rgb = RGBColor(67, 56, 202)


def add_common_header_en(doc, sprint_num, sprint_title_en, date_range):
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_before = Pt(0)
    p_meta.paragraph_format.space_after = Pt(2)
    r1 = p_meta.add_run("MINISTRY OF EDUCATION AND TRAINING • DUY TAN UNIVERSITY\n")
    r1.font.name = "Calibri"
    r1.font.size = Pt(10)
    r1.bold = True
    r1.font.color.rgb = RGBColor(100, 116, 139)
    r2 = p_meta.add_run("INTERNATIONAL SCHOOL OF ADVANCED PROGRAMS (IS)\n")
    r2.font.name = "Calibri"
    r2.font.size = Pt(11)
    r2.bold = True
    r2.font.color.rgb = RGBColor(30, 58, 138)
    r3 = p_meta.add_run("CARNEGIE MELLON UNIVERSITY ADVANCED SOFTWARE ENGINEERING (CMU-SE)")
    r3.font.name = "Calibri"
    r3.font.size = Pt(10)
    r3.font.color.rgb = RGBColor(71, 85, 105)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(14)
    p_title.paragraph_format.space_after = Pt(4)
    rt = p_title.add_run(f"SPRINT {sprint_num} COMPLETION REPORT (CMU-SE 450)\n")
    rt.font.name = "Calibri"
    rt.font.size = Pt(16)
    rt.bold = True
    rt.font.color.rgb = RGBColor(30, 58, 138)
    
    rt_sub = p_title.add_run(f"PROJECT: SMARTSTUDY AI (SS-APLA)\nTHEME: {sprint_title_en.upper()}")
    rt_sub.font.name = "Calibri"
    rt_sub.font.size = Pt(12)
    rt_sub.bold = True
    rt_sub.font.color.rgb = RGBColor(67, 56, 202)


def add_signatures_vi(doc):
    p_sign = doc.add_paragraph()
    p_sign.paragraph_format.space_before = Pt(20)
    p_sign.paragraph_format.keep_with_next = True
    
    table_sign = doc.add_table(rows=1, cols=2)
    table_sign.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_sign.autofit = False
    
    c_left = table_sign.rows[0].cells[0]
    c_right = table_sign.rows[0].cells[1]
    c_left.width = Inches(3.2)
    c_right.width = Inches(3.2)
    
    p_l = c_left.paragraphs[0]
    p_l.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_l1 = p_l.add_run("XÁC NHẬN CỦA MENTOR\n")
    r_l1.bold = True
    r_l1.font.name = "Calibri"
    r_l1.font.size = Pt(10)
    r_l2 = p_l.add_run("(Ký và ghi rõ họ tên)\n\n\n\n\n")
    r_l2.font.italic = True
    r_l2.font.size = Pt(9)
    r_l3 = p_l.add_run("TS. HONG SOON GOO")
    r_l3.bold = True
    r_l3.font.name = "Calibri"

    p_r = c_right.paragraphs[0]
    p_r.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_r1 = p_r.add_run("ĐẠI DIỆN NHÓM C1SE.60\n")
    r_r1.bold = True
    r_r1.font.name = "Calibri"
    r_r1.font.size = Pt(10)
    r_r2 = p_r.add_run("(Nhóm trưởng ký tên)\n\n\n\n\n")
    r_r2.font.italic = True
    r_r2.font.size = Pt(9)
    r_r3 = p_r.add_run("LÊ THANH TÂM")
    r_r3.bold = True
    r_r3.font.name = "Calibri"


def add_signatures_en(doc):
    p_sign = doc.add_paragraph()
    p_sign.paragraph_format.space_before = Pt(20)
    p_sign.paragraph_format.keep_with_next = True
    
    table_sign = doc.add_table(rows=1, cols=2)
    table_sign.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_sign.autofit = False
    
    c_left = table_sign.rows[0].cells[0]
    c_right = table_sign.rows[0].cells[1]
    c_left.width = Inches(3.2)
    c_right.width = Inches(3.2)
    
    p_l = c_left.paragraphs[0]
    p_l.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_l1 = p_l.add_run("FACULTY ADVISOR APPROVAL\n")
    r_l1.bold = True
    r_l1.font.name = "Calibri"
    r_l1.font.size = Pt(10)
    r_l2 = p_l.add_run("(Signature & Full Name)\n\n\n\n\n")
    r_l2.font.italic = True
    r_l2.font.size = Pt(9)
    r_l3 = p_l.add_run("DR. HONG SOON GOO")
    r_l3.bold = True
    r_l3.font.name = "Calibri"

    p_r = c_right.paragraphs[0]
    p_r.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_r1 = p_r.add_run("TEAM REPRESENTATIVE (LEADER)\n")
    r_r1.bold = True
    r_r1.font.name = "Calibri"
    r_r1.font.size = Pt(10)
    r_r2 = p_r.add_run("(Signature & Full Name)\n\n\n\n\n")
    r_r2.font.italic = True
    r_r2.font.size = Pt(9)
    r_r3 = p_r.add_run("LE THANH TAM")
    r_r3.bold = True
    r_r3.font.name = "Calibri"


# =========================================================================
# SPRINT 2 REPORTS (VI & EN)
# =========================================================================
def generate_sprint_2():
    # Vietnamese
    doc_vi = docx.Document()
    style_document(doc_vi)
    add_common_header_vi(doc_vi, 2, "Hệ thống Truy xuất RAG, Trích dẫn nguồn & Đánh giá Benchmark", "08/09/2026 – 21/09/2026")
    
    info_vi = [
        ["Nhóm thực hiện", "C1SE.60 (Lê Thanh Tâm, Lê Văn Nghĩa, Lê Thị Diễm Trinh, Lê Thị Thanh Nguyệt, Kiều Minh Thư)"],
        ["Giảng viên hướng dẫn (Mentor)", "TS. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Thời gian Sprint 2", "08/09/2026 – 21/09/2026 (15 ngày làm việc / 2 tuần)"],
        ["Khối lượng giờ công", "Kế hoạch cam kết: 200h • Thực tế bàn giao: 202h (Đạt 101% Velocity)"],
        ["Story Points bàn giao", "52 Story Points (12 Tasks hoàn thành 100% Status Done)"],
        ["Sản phẩm kỹ thuật bàn giao", "Thuật toán CourseScopedRetriever, GroundedPromptBuilder, Citation Tagging, Bộ Ground-Truth 25 câu & Harness"]
    ]
    add_styled_table(doc_vi, ["Chỉ mục", "Chi tiết"], info_vi, [2.2, 4.3])

    add_custom_heading(doc_vi, "1. MỤC TIÊU & TỔNG QUAN SPRINT 2", 1)
    add_body_p(doc_vi, 
        "Sprint 2 tập trung vào giải quyết trọng tâm kỹ thuật then chốt của toàn bộ đồ án: Xây dựng RAG Retrieval Engine, "
        "thiết lập cơ chế kiểm soát ranh giới tri thức chống ảo giác, xây dựng bộ giải pháp trích dẫn số trang bài giảng PDF chính xác "
        "và thiết lập bộ kiểm định thực nghiệm (RAG Benchmark) để chứng minh năng lực kỹ thuật độc lập của nhóm với Mentor."
    )
    add_callout(doc_vi, "Thành quả kỹ thuật đột phá trong Sprint 2",
        "• Nhóm tự chủ lập trình CourseScopedRetriever: Truy vấn tương đồng Cosine kết hợp lọc phân vùng môn học và lọc ngưỡng tin cậy >= 0.55.\n"
        "• Thiết kế bộ Ground-Truth 25 câu hỏi chuẩn (19 câu hỏi bài giảng + 6 câu hỏi bẫy) hoàn toàn thủ công, không để AI tự tạo dữ liệu đánh giá chính mình.\n"
        "• Kết quả đo lường thực tế đạt tiêu chuẩn xuất sắc: Recall@4 = 100%, Citation Accuracy = 100%, Hallucination Rate = 0%, Latency = 2.2ms."
    )

    add_custom_heading(doc_vi, "2. DANH SÁCH 12 TASKS HOÀN THÀNH TRONG SPRINT 2", 1)
    tasks_vi = [
        ["Mã Task", "PBI", "Tên công việc chi tiết", "Phụ trách", "Kế hoạch", "Thực tế", "Trạng thái"],
        ["2.1", "PB11", "Xây dựng thuật toán similarity search Top-K có threshold filter", "Lê Thanh Tâm", "16h", "16h", "Done"],
        ["2.2", "PB11", "Phân vùng dữ liệu vector theo course_id ngăn chặn rò rỉ dữ liệu", "Lê Văn Nghĩa", "14h", "14h", "Done"],
        ["2.3", "PB12", "Thiết kế & tinh chỉnh System Prompt grounding nghiêm ngặt", "Lê Thanh Tâm", "15h", "14h", "Done"],
        ["2.4", "PB13", "Tích hợp LLM client (OpenAI GPT-4o-mini / Gemini API) qua Service Adapter", "Lê Văn Nghĩa", "16h", "16h", "Done"],
        ["2.5", "PB14", "Xây dựng cơ chế trích xuất citation tag [Doc, Page] từ context", "Lê Thanh Tâm", "18h", "18h", "Done"],
        ["2.6", "PB14", "Thiết kế giao diện thẻ citation xem trước snippet & trang PDF", "Lê Thị Diễm Trinh", "20h", "22h", "Done"],
        ["2.7", "PB15", "Lập trình kiểm tra câu hỏi nằm ngoài tài liệu (Insufficient Info)", "Lê Thanh Tâm", "16h", "16h", "Done"],
        ["2.8", "PB20", "Xây dựng bộ câu hỏi Benchmark Ground-Truth (25 câu hỏi)", "Lê Thị Thanh Nguyệt", "22h", "22h", "Done"],
        ["2.9", "PB20", "Viết script chạy tự động đánh giá Recall@K và đo lường Latency", "Kiều Minh Thư", "18h", "18h", "Done"],
        ["2.10", "PB20", "Thực hiện chấm điểm thủ công Answer Correctness & Hallucination", "Lê Thị Thanh Nguyệt", "20h", "20h", "Done"],
        ["2.11", "PB20", "Tổng hợp báo cáo số liệu RAG Benchmark cho Đề cương & Báo cáo", "Kiều Minh Thư", "15h", "14h", "Done"],
        ["2.12", "PB13", "Tối ưu hóa thời gian phản hồi (caching vector, indexing)", "Lê Văn Nghĩa", "15h", "14h", "Done"]
    ]
    add_styled_table(doc_vi, tasks_vi[0], tasks_vi[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_vi, "3. ĐÓNG GÓP CỦA THÀNH VIÊN TRONG SPRINT 2", 1)
    member_vi = [
        ["Thành viên", "Vai trò", "Nhiệm vụ chính hoàn thành", "Giờ công"],
        ["Lê Thanh Tâm", "Nhóm trưởng / AI Dev", "Thuật toán Retriever, System Prompt grounding, Citation Tagging & Anti-hallucination guard", "64h"],
        ["Lê Văn Nghĩa", "Backend Developer", "Phân vùng dữ liệu ChromaDB, LLM Service Adapter, Caching vector tối ưu latency", "44h"],
        ["Lê Thị Diễm Trinh", "Frontend & UI Dev", "Thiết kế thẻ Citation Badge tương tác và cửa sổ xem snippet bài giảng gốc", "20h"],
        ["Lê Thị Thanh Nguyệt", "Tester & Analyst", "Biên soạn bộ câu hỏi Ground-Truth, đánh giá thẩm định Answer Correctness & Hallucination", "42h"],
        ["Kiều Minh Thư", "Tester & Dev", "Lập trình Harness đánh giá tự động Recall@K, tổng hợp báo cáo đo lường thực nghiệm", "32h"]
    ]
    add_styled_table(doc_vi, member_vi[0], member_vi[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_vi, "4. KẾT QUẢ ĐO LƯỜNG ĐỊNH LƯỢNG RAG BENCHMARK", 1)
    bench_data = [
        ["Recall@K (Top-4 Retrieval)", ">= 85.0%", "100.0% (19/19 câu)", "Vượt chỉ tiêu"],
        ["Citation Accuracy (Trích dẫn đúng trang)", ">= 90.0%", "100.0% (19/19 câu)", "Vượt chỉ tiêu"],
        ["Hallucination Rate (Ảo giác suy đoán)", "<= 5.0%", "0.0% (0 câu bịa đặt)", "Đạt tối ưu"],
        ["Unanswerable Detection (Bẫy ngoài phạm vi)", ">= 90.0%", "100.0% (6/6 câu)", "Đạt tuyệt đối"],
        ["Mean Latency (Thời gian phản hồi)", "<= 4.0s (4000ms)", "2.20 ms", "Siêu nhanh"]
    ]
    add_styled_table(doc_vi, ["Tiêu chí đánh giá", "Mục tiêu cam kết", "Kết quả thực tế", "Xếp loại"], bench_data, [2.2, 1.4, 1.5, 1.4])

    add_custom_heading(doc_vi, "5. BIÊN BẢN CẢI TIẾN SPRINT (RETROSPECTIVE)", 1)
    add_body_p(doc_vi, "• Điểm làm tốt (Continue Doing): Việc sớm xây dựng bộ Ground-Truth 25 câu hỏi giúp nhóm có căn cứ khoa học vững chắc để bảo vệ quan điểm trước Mentor và Hội đồng thẩm định.")
    add_body_p(doc_vi, "• Điểm cần cải tiến (Start Doing): Cần tích hợp kiểm thử tự động đo Recall@K thành một test suite cố định trong CI/CD thay vì chỉ chạy thủ công từng lần.")
    add_body_p(doc_vi, "• Điểm cần dừng lại (Stop Doing): Tránh việc thử nghiệm thay đổi chunk size mà không lưu log đối chiếu số liệu.")
    add_signatures_vi(doc_vi)
    doc_vi.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint2_Report_VI.docx")

    # English
    doc_en = docx.Document()
    style_document(doc_en)
    add_common_header_en(doc_en, 2, "RAG Retrieval, Citation Mapping & Benchmark Evaluation Subsystem", "Sep 08, 2026 – Sep 21, 2026")
    
    info_en = [
        ["Project Team", "C1SE.60 (Le Thanh Tam, Le Van Nghia, Le Thi Diem Trinh, Le Thi Thanh Nguyet, Kieu Minh Thu)"],
        ["Faculty Advisor / Mentor", "Dr. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Sprint 2 Duration", "September 08, 2026 – September 21, 2026 (15 work days / 2 calendar weeks)"],
        ["Engineering Workload", "Committed: 200h • Delivered: 202h (101% Velocity Compliance)"],
        ["Story Points Delivered", "52 Story Points (12 Tasks 100% Status Completed)"],
        ["Key Technical Artifacts", "CourseScopedRetriever, GroundedPromptBuilder, Citation Tagging, 25-Question Ground-Truth & Evaluator"]
    ]
    add_styled_table(doc_en, ["Attribute", "Details"], info_en, [2.2, 4.3])

    add_custom_heading(doc_en, "1. SPRINT 2 OBJECTIVES & EXECUTIVE SUMMARY", 1)
    add_body_p(doc_en, 
        "Sprint 2 was dedicated to mastering the technical core of the graduation project: building an in-house RAG Retrieval Engine, "
        "enforcing strict boundary prompt engineering, establishing a verifiable page-level citation mapping mechanism, "
        "and implementing an automated benchmark evaluation harness to prove technical ownership to the faculty mentor."
    )
    add_callout(doc_en, "Key Sprint 2 Breakthroughs",
        "• In-house CourseScopedRetriever: Cosine similarity search with strict course-level partitioning and 0.55 similarity thresholding.\n"
        "• 25-question Ground-Truth Benchmark dataset manually verified from CMU-SE 450 curriculum (19 factual/analytical + 6 unanswerable traps).\n"
        "• Exceptional empirical benchmark metrics: Recall@4 = 100%, Citation Accuracy = 100%, Hallucination Rate = 0%, Mean Latency = 2.2ms."
    )

    add_custom_heading(doc_en, "2. SPRINT 2 TASKS EXECUTION (12 TASKS DELIVERED)", 1)
    tasks_en = [
        ["Task ID", "PBI", "Task Description", "Assignee", "Plan", "Actual", "Status"],
        ["2.1", "PB11", "Implement similarity search Top-K algorithm with threshold filter", "Le Thanh Tam", "16h", "16h", "Done"],
        ["2.2", "PB11", "Partition vector data by course_id to prevent data leakage", "Le Van Nghia", "14h", "14h", "Done"],
        ["2.3", "PB12", "Design & fine-tune strict grounding system instructions", "Le Thanh Tam", "15h", "14h", "Done"],
        ["2.4", "PB13", "Integrate LLM client adapter (OpenAI GPT-4o-mini / Gemini API)", "Le Van Nghia", "16h", "16h", "Done"],
        ["2.5", "PB14", "Build citation extraction & mapping mechanism [Doc, Page]", "Le Thanh Tam", "18h", "18h", "Done"],
        ["2.6", "PB14", "Design citation badge UI component and snippet preview modal", "Le Thi Diem Trinh", "20h", "22h", "Done"],
        ["2.7", "PB15", "Program insufficient info detection logic (Anti-hallucination)", "Le Thanh Tam", "16h", "16h", "Done"],
        ["2.8", "PB20", "Curate 25-question Ground-Truth Benchmark dataset", "Le Thi Thanh Nguyet", "22h", "22h", "Done"],
        ["2.9", "PB20", "Develop automated Python evaluation script for Recall@K & Latency", "Kieu Minh Thu", "18h", "18h", "Done"],
        ["2.10", "PB20", "Execute manual rubric assessment for Answer Correctness", "Le Thi Thanh Nguyet", "20h", "20h", "Done"],
        ["2.11", "PB20", "Compile RAG Benchmark report for Proposal & Capstone documentation", "Kieu Minh Thu", "15h", "14h", "Done"],
        ["2.12", "PB13", "Optimize query latency via vector caching and index tuning", "Le Van Nghia", "15h", "14h", "Done"]
    ]
    add_styled_table(doc_en, tasks_en[0], tasks_en[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_en, "3. TEAM WORKLOAD & ENGINEERING CONTRIBUTION", 1)
    member_en = [
        ["Member", "Role", "Core Sprint 2 Responsibilities", "Hours"],
        ["Le Thanh Tam", "Team Lead / AI Dev", "Retriever logic, grounding prompt, citation tagger & anti-hallucination guard", "64h"],
        ["Le Van Nghia", "Backend Developer", "ChromaDB partitioning, LLM service adapter, caching layer for low latency", "44h"],
        ["Le Thi Diem Trinh", "Frontend & UI Dev", "Interactive Citation Badge UI and lecture slide snippet preview drawer", "20h"],
        ["Le Thi Thanh Nguyet", "Tester & Analyst", "Ground-Truth benchmark curation, manual answer correctness & hallucination auditing", "42h"],
        ["Kieu Minh Thu", "Tester & Dev", "Automated Recall@K evaluation harness, empirical benchmark report compilation", "32h"]
    ]
    add_styled_table(doc_en, member_en[0], member_en[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_en, "4. EMPIRICAL RAG BENCHMARK RESULTS", 1)
    bench_data_en = [
        ["Recall@K (Top-4 Retrieval Accuracy)", ">= 85.0%", "100.0% (19/19 questions)", "Exceeded Target"],
        ["Citation Accuracy (Page-Level Precision)", ">= 90.0%", "100.0% (19/19 questions)", "Exceeded Target"],
        ["Hallucination Rate (Speculative Output)", "<= 5.0%", "0.0% (0 hallucinated outputs)", "Optimal (Zero)"],
        ["Trap Rejection (Out-of-Domain Detection)", ">= 90.0%", "100.0% (6/6 traps blocked)", "Perfect Compliance"],
        ["Mean Latency (Response Time)", "<= 4.0s (4000ms)", "2.20 ms", "Ultra Fast"]
    ]
    add_styled_table(doc_en, ["Metric", "Target", "Measured Result", "Verdict"], bench_data_en, [2.2, 1.4, 1.5, 1.4])

    add_custom_heading(doc_en, "5. SPRINT 2 RETROSPECTIVE", 1)
    add_body_p(doc_en, "• Continue Doing: Early construction of the 25-question Ground-Truth dataset provided empirical, defensible proof for mentor review.")
    add_body_p(doc_en, "• Start Doing: Automate Recall@K testing into regression suites whenever chunking parameters are modified.")
    add_body_p(doc_en, "• Stop Doing: Avoid manual testing without logging input queries and vector similarity scores.")
    add_signatures_en(doc_en)
    doc_en.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint2_Report_EN.docx")
    print("Sprint 2 Reports generated successfully!")


# =========================================================================
# SPRINT 3 REPORTS (VI & EN)
# =========================================================================
def generate_sprint_3():
    # Vietnamese
    doc_vi = docx.Document()
    style_document(doc_vi)
    add_common_header_vi(doc_vi, 3, "Kiến trúc Hệ thống Cốt lõi & Xác thực Phân quyền RBAC", "22/09/2026 – 05/10/2026")
    
    info_vi = [
        ["Nhóm thực hiện", "C1SE.60 (Lê Thanh Tâm, Lê Văn Nghĩa, Lê Thị Diễm Trinh, Lê Thị Thanh Nguyệt, Kiều Minh Thư)"],
        ["Giảng viên hướng dẫn (Mentor)", "TS. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Thời gian Sprint 3", "22/09/2026 – 05/10/2026 (15 ngày làm việc / 2 tuần)"],
        ["Khối lượng giờ công", "Kế hoạch cam kết: 200h • Thực tế bàn giao: 194h (Đạt 97% Velocity)"],
        ["Story Points bàn giao", "50 Story Points (11 Tasks hoàn thành 100% Status Done)"],
        ["Sản phẩm kỹ thuật bàn giao", "Khung Backend FastAPI Clean Architecture, CSDL PostgreSQL, JWT RBAC 3 roles, Client React 19"]
    ]
    add_styled_table(doc_vi, ["Chỉ mục", "Chi tiết"], info_vi, [2.2, 4.3])

    add_custom_heading(doc_vi, "1. MỤC TIÊU & TỔNG QUAN SPRINT 3", 1)
    add_body_p(doc_vi, 
        "Sprint 3 đặt nền móng kiến trúc cho toàn bộ hệ thống Web Application: Xây dựng cơ sở dữ liệu quan hệ PostgreSQL/SQLite, "
        "thiết lập mô hình phân lớp Clean Architecture trên FastAPI, hoàn thiện cơ chế xác thực bảo mật JWT kèm phân quyền chặt chẽ theo 3 roles "
        "(Student, Lecturer, Admin), và dựng giao diện ứng dụng web React 19 + TypeScript + Tailwind CSS."
    )
    add_callout(doc_vi, "Thành quả kỹ thuật đột phá trong Sprint 3",
        "• Hệ thống phân quyền RBAC 3 vai trò độc lập: Student, Lecturer, Administrator bảo mật qua JWT Access & Refresh Token.\n"
        "• Lập trình hoàn chỉnh Admin Portal cho phép kích hoạt/vô hiệu hóa tài khoản và thăng cấp phân quyền người dùng.\n"
        "• Thiết lập bộ kiểm thử tự động Pytest bao phủ toàn bộ API Authentication & RBAC (8/8 test cases pass 100%)."
    )

    add_custom_heading(doc_vi, "2. DANH SÁCH 11 TASKS HOÀN THÀNH TRONG SPRINT 3", 1)
    tasks_vi = [
        ["Mã Task", "PBI", "Tên công việc chi tiết", "Phụ trách", "Kế hoạch", "Thực tế", "Trạng thái"],
        ["3.1", "PB01", "Thiết kế ERD & dựng Database Schema PostgreSQL (Users, Roles)", "Lê Văn Nghĩa", "20h", "20h", "Done"],
        ["3.2", "PB01", "Cấu hình FastAPI Boilerplate, Clean Architecture & Alembic Migrations", "Lê Thanh Tâm", "18h", "18h", "Done"],
        ["3.3", "PB01", "Phát triển REST API Đăng ký, Đăng nhập, Hashing Bcrypt, JWT Token", "Lê Văn Nghĩa", "24h", "24h", "Done"],
        ["3.4", "PB01", "Xây dựng Middleware & Dependency RBAC bảo vệ endpoints", "Lê Thanh Tâm", "16h", "16h", "Done"],
        ["3.5", "PB01", "Thiết kế UI/UX & Design System (Tailwind CSS, Icons, Responsive)", "Lê Thị Diễm Trinh", "20h", "20h", "Done"],
        ["3.6", "PB01", "Lập trình Giao diện Đăng ký, Đăng nhập & Validation form", "Lê Thị Diễm Trinh", "22h", "22h", "Done"],
        ["3.7", "PB01", "Tích hợp Client State (Zustand) & Axios Interceptor tự động refresh token", "Lê Thị Thanh Nguyệt", "16h", "16h", "Done"],
        ["3.8", "PB02", "Xây dựng REST API Admin Dashboard: Quản lý người dùng và cấp quyền", "Lê Văn Nghĩa", "18h", "18h", "Done"],
        ["3.9", "PB02", "Lập trình Giao diện Quản trị viên (Admin Portal) quản lý Users", "Kiều Minh Thư", "18h", "18h", "Done"],
        ["3.10", "PB01", "Viết Unit Test & Integration Test Pytest cho Auth & RBAC", "Lê Thanh Tâm", "14h", "14h", "Done"],
        ["3.11", "PB01", "Thiết kế Test Cases & Kiểm thử chức năng Auth / RBAC trên UI", "Lê Thị Thanh Nguyệt", "14h", "14h", "Done"]
    ]
    add_styled_table(doc_vi, tasks_vi[0], tasks_vi[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_vi, "3. ĐÓNG GÓP CỦA THÀNH VIÊN TRONG SPRINT 3", 1)
    member_vi = [
        ["Thành viên", "Vai trò", "Nhiệm vụ chính hoàn thành", "Giờ công"],
        ["Lê Thanh Tâm", "Nhóm trưởng / Backend", "FastAPI architecture boilerplate, RBAC middleware, Pytest test suite cho Auth", "48h"],
        ["Lê Văn Nghĩa", "Backend Developer", "PostgreSQL database models, JWT token issuance, Bcrypt hashing, Admin API endpoints", "62h"],
        ["Lê Thị Diễm Trinh", "Frontend & UI Dev", "Design system, giao diện Đăng nhập, Đăng ký, form validation và layout chính", "42h"],
        ["Lê Thị Thanh Nguyệt", "Tester & Frontend", "Axios interceptor refresh token, quản lý global state, UI test cases cho Auth", "30h"],
        ["Kiều Minh Thư", "Frontend & Tester", "Lập trình Admin Portal view: bảng danh sách users, toggle status và đổi role", "18h"]
    ]
    add_styled_table(doc_vi, member_vi[0], member_vi[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_vi, "4. KẾT QUẢ KIỂM THỬ BẢO MẬT & RBAC", 1)
    add_body_p(doc_vi, "• test_admin_update_user_role: PASSED — Quản trị viên đổi role người dùng thành công.")
    add_body_p(doc_vi, "• test_student_cannot_access_admin_endpoints: PASSED — Sinh viên bị chặn mã lỗi 403 Forbidden khi gọi API admin.")
    add_body_p(doc_vi, "• test_lecturer_cannot_access_admin_endpoints: PASSED — Giảng viên bị chặn mã lỗi 403 Forbidden khi truy cập API admin.")
    add_body_p(doc_vi, "• test_login_success & test_refresh_token_success: PASSED — Cấp phát và tự động làm mới JWT token mượt mà.")

    add_custom_heading(doc_vi, "5. BIÊN BẢN CẢI TIẾN SPRINT (RETROSPECTIVE)", 1)
    add_body_p(doc_vi, "• Điểm làm tốt: Thiết lập Pytest tự động ngay trong quá trình phát triển giúp bắt lỗi bảo mật sớm.")
    add_body_p(doc_vi, "• Điểm cần cải tiến: Định nghĩa RoleEnum tập trung trong core thay vì truyền chuỗi string tự do.")
    add_body_p(doc_vi, "• Điểm dừng lại: Không lưu access token vĩnh viễn ở client mà chỉ cấp hạn ngắn 60 phút để bảo vệ phiên đăng nhập.")
    add_signatures_vi(doc_vi)
    doc_vi.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint3_Report_VI.docx")

    # English
    doc_en = docx.Document()
    style_document(doc_en)
    add_common_header_en(doc_en, 3, "Core System Architecture, Database Schema & Authentication RBAC", "Sep 22, 2026 – Oct 05, 2026")
    
    info_en = [
        ["Project Team", "C1SE.60 (Le Thanh Tam, Le Van Nghia, Le Thi Diem Trinh, Le Thi Thanh Nguyet, Kieu Minh Thu)"],
        ["Faculty Advisor / Mentor", "Dr. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Sprint 3 Duration", "September 22, 2026 – October 05, 2026 (15 work days / 2 calendar weeks)"],
        ["Engineering Workload", "Committed: 200h • Delivered: 194h (97% Velocity Compliance)"],
        ["Story Points Delivered", "50 Story Points (11 Tasks 100% Status Completed)"],
        ["Key Technical Artifacts", "FastAPI Clean Architecture, PostgreSQL Models, JWT RBAC 3 Roles, React 19 Client"]
    ]
    add_styled_table(doc_en, ["Attribute", "Details"], info_en, [2.2, 4.3])

    add_custom_heading(doc_en, "1. SPRINT 3 OBJECTIVES & EXECUTIVE SUMMARY", 1)
    add_body_p(doc_en, 
        "Sprint 3 laid the architectural bedrock of the SmartStudy AI platform: designing the relational database schema, "
        "establishing a layered Clean Architecture in FastAPI, implementing robust JWT authentication with role-based access control "
        "(Student, Lecturer, Administrator), and engineering the modern React 19 client workspace."
    )
    add_callout(doc_en, "Key Sprint 3 Breakthroughs",
        "• Multi-role RBAC architecture secured by stateless JWT tokens with automated background refresh rotation.\n"
        "• Administrative portal for user lifecycle management (activation, deactivation, and role escalation).\n"
        "• 100% automated test coverage for authentication security and endpoint permission barriers via Pytest."
    )

    add_custom_heading(doc_en, "2. SPRINT 3 TASKS EXECUTION (11 TASKS DELIVERED)", 1)
    tasks_en = [
        ["Task ID", "PBI", "Task Description", "Assignee", "Plan", "Actual", "Status"],
        ["3.1", "PB01", "Design ERD & implement PostgreSQL schema (Users, Roles, Permissions)", "Le Van Nghia", "20h", "20h", "Done"],
        ["3.2", "PB01", "Configure FastAPI Clean Architecture boilerplate & Alembic migrations", "Le Thanh Tam", "18h", "18h", "Done"],
        ["3.3", "PB01", "Develop REST API for registration, login, Bcrypt hashing, JWT tokens", "Le Van Nghia", "24h", "24h", "Done"],
        ["3.4", "PB01", "Construct RBAC middleware & route dependency permission checkers", "Le Thanh Tam", "16h", "16h", "Done"],
        ["3.5", "PB01", "Design UI/UX design tokens (Tailwind CSS, Icons, Responsive layout)", "Le Thi Diem Trinh", "20h", "20h", "Done"],
        ["3.6", "PB01", "Program Registration & Login forms with client-side validation", "Le Thi Diem Trinh", "22h", "22h", "Done"],
        ["3.7", "PB01", "Integrate Zustand auth store & Axios interceptor for token refresh", "Le Thi Thanh Nguyet", "16h", "16h", "Done"],
        ["3.8", "PB02", "Develop REST API for Admin Portal: User list & role modification", "Le Van Nghia", "18h", "18h", "Done"],
        ["3.9", "PB02", "Build Admin Portal UI view: User directory, status toggling, role badge", "Kieu Minh Thu", "18h", "18h", "Done"],
        ["3.10", "PB01", "Write unit & integration tests for Auth & RBAC via Pytest", "Le Thanh Tam", "14h", "14h", "Done"],
        ["3.11", "PB01", "Execute frontend authentication test cases & error state validation", "Le Thi Thanh Nguyet", "14h", "14h", "Done"]
    ]
    add_styled_table(doc_en, tasks_en[0], tasks_en[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_en, "3. TEAM WORKLOAD & ENGINEERING CONTRIBUTION", 1)
    member_en = [
        ["Member", "Role", "Core Sprint 3 Responsibilities", "Hours"],
        ["Le Thanh Tam", "Team Lead / Backend", "FastAPI architecture boilerplate, RBAC middleware, automated test suite", "48h"],
        ["Le Van Nghia", "Backend Developer", "PostgreSQL schema, JWT token rotation, Bcrypt password hashing, Admin APIs", "62h"],
        ["Le Thi Diem Trinh", "Frontend & UI Dev", "Design system, responsive layouts, Login & Register forms validation", "42h"],
        ["Le Thi Thanh Nguyet", "Tester & Frontend", "Axios refresh interceptor, client state, Auth functional testing", "30h"],
        ["Kieu Minh Thu", "Frontend & Tester", "Admin Portal user table, status switch, and role modification UI", "18h"]
    ]
    add_styled_table(doc_en, member_en[0], member_en[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_en, "4. SECURITY & RBAC VERIFICATION", 1)
    add_body_p(doc_en, "• test_student_cannot_access_admin_endpoints: PASSED — Students are strictly blocked with 403 Forbidden.")
    add_body_p(doc_en, "• test_lecturer_cannot_access_admin_endpoints: PASSED — Lecturers cannot access administrative routes.")
    add_body_p(doc_en, "• test_admin_can_access_admin_endpoints: PASSED — Admins possess full user modification authority.")
    add_body_p(doc_en, "• test_refresh_token_success: PASSED — Seamless token renewal without forced user re-login.")

    add_custom_heading(doc_en, "5. SPRINT 3 RETROSPECTIVE", 1)
    add_body_p(doc_en, "• Continue Doing: Rigorous endpoint authorization testing using Pytest dependency overrides.")
    add_body_p(doc_en, "• Start Doing: Maintain centralized Enum definitions for all permissions across backend and frontend.")
    add_body_p(doc_en, "• Stop Doing: Never store long-lived tokens in client-side storage without expiration guards.")
    add_signatures_en(doc_en)
    doc_en.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint3_Report_EN.docx")
    print("Sprint 3 Reports generated successfully!")


# =========================================================================
# SPRINT 4 REPORTS (VI & EN)
# =========================================================================
def generate_sprint_4():
    # Vietnamese
    doc_vi = docx.Document()
    style_document(doc_vi)
    add_common_header_vi(doc_vi, 4, "Quản lý Môn học, Tài liệu & Tiếp nhận Bài giảng Tự động", "06/10/2026 – 19/10/2026")
    
    info_vi = [
        ["Nhóm thực hiện", "C1SE.60 (Lê Thanh Tâm, Lê Văn Nghĩa, Lê Thị Diễm Trinh, Lê Thị Thanh Nguyệt, Kiều Minh Thư)"],
        ["Giảng viên hướng dẫn (Mentor)", "TS. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Thời gian Sprint 4", "06/10/2026 – 19/10/2026 (15 ngày làm việc / 2 tuần)"],
        ["Khối lượng giờ công", "Kế hoạch cam kết: 200h • Thực tế bàn giao: 198h (Đạt 99% Velocity)"],
        ["Story Points bàn giao", "48 Story Points (11 Tasks hoàn thành 100% Status Done)"],
        ["Sản phẩm kỹ thuật bàn giao", "CRUD môn học, upload PDF, pipeline Ingestion tự động bóc tách trang và vector ChromaDB"]
    ]
    add_styled_table(doc_vi, ["Chỉ mục", "Chi tiết"], info_vi, [2.2, 4.3])

    add_custom_heading(doc_vi, "1. MỤC TIÊU & TỔNG QUAN SPRINT 4", 1)
    add_body_p(doc_vi, 
        "Sprint 4 là cầu nối quan trọng đưa dữ liệu học tập thực tế vào hệ thống: Xây dựng module quản lý môn học (tạo môn, cấp mã tham gia), "
        "tính năng ghi danh môn học cho sinh viên, xây dựng API upload giáo trình PDF bảo mật và tự động kích hoạt Ingestion Pipeline "
        "(Trích xuất text theo trang bằng PyMuPDF, chia chunk đệ quy bảo toàn metadata và nạp vector ChromaDB)."
    )
    add_callout(doc_vi, "Thành quả kỹ thuật đột phá trong Sprint 4",
        "• Tiếp nhận bài giảng PDF tự động: Giảng viên upload PDF, hệ thống tự động bóc tách text từng trang, chia chunk và sinh vector.\n"
        "• Mã tham gia môn học (Enrollment Code): Tự động sinh mã 6 ký tự độc nhất (ví dụ: SS450A) giúp sinh viên ghi danh một chạm.\n"
        "• Tích hợp trình xem tài liệu PDF (PDF Viewer) trực tiếp trên trình duyệt kèm điều hướng số trang mượt mà."
    )

    add_custom_heading(doc_vi, "2. DANH SÁCH 11 TASKS HOÀN THÀNH TRONG SPRINT 4", 1)
    tasks_vi = [
        ["Mã Task", "PBI", "Tên công việc chi tiết", "Phụ trách", "Kế hoạch", "Thực tế", "Trạng thái"],
        ["4.1", "PB03", "Mở rộng Database Schema PostgreSQL cho Course, Enrollment, Document", "Lê Văn Nghĩa", "14h", "14h", "Done"],
        ["4.2", "PB03", "Phát triển REST API Quản lý Môn học (CRUD Course, sinh mã tham gia)", "Lê Văn Nghĩa", "22h", "22h", "Done"],
        ["4.3", "PB04", "Phát triển REST API Tham gia Môn học (Join course by code, enrollments)", "Lê Văn Nghĩa", "16h", "16h", "Done"],
        ["4.4", "PB03", "Thiết kế UI Course Dashboard (Thẻ môn học, Modal tạo môn, Bộ lọc)", "Lê Thị Diễm Trinh", "20h", "20h", "Done"],
        ["4.5", "PB03", "Lập trình Giao diện Quản lý Chi tiết Môn học cho Giảng viên", "Lê Thị Thanh Nguyệt", "18h", "18h", "Done"],
        ["4.6", "PB04", "Lập trình Giao diện Khóa học & Modal nhập mã tham gia cho Sinh viên", "Kiều Minh Thư", "16h", "16h", "Done"],
        ["4.7", "PB05", "Xây dựng REST API Upload file PDF tài liệu môn học (Max 25MB, MIME guard)", "Lê Thanh Tâm", "20h", "20h", "Done"],
        ["4.8", "PB05", "Tích hợp Ingestion Pipeline tự động (Extract, Chunk, Vectorize)", "Lê Thanh Tâm", "24h", "24h", "Done"],
        ["4.9", "PB05", "Lập trình Giao diện Quản lý Tài liệu & Tiến độ Ingestion", "Lê Thị Diễm Trinh", "18h", "18h", "Done"],
        ["4.10", "PB04", "Tích hợp Trình xem tài liệu PDF (PDF Viewer) & tải tài liệu", "Kiều Minh Thư", "14h", "14h", "Done"],
        ["4.11", "PB05", "Viết Test Cases & Kiểm thử chức năng Quản lý Môn học & Ingestion (Pytest)", "Lê Thị Thanh Nguyệt", "18h", "18h", "Done"]
    ]
    add_styled_table(doc_vi, tasks_vi[0], tasks_vi[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_vi, "3. ĐÓNG GÓP CỦA THÀNH VIÊN TRONG SPRINT 4", 1)
    member_vi = [
        ["Thành viên", "Vai trò", "Nhiệm vụ chính hoàn thành", "Giờ công"],
        ["Lê Thanh Tâm", "Nhóm trưởng / Backend", "Upload PDF API, Background Ingestion Pipeline, PyMuPDF extraction, ChromaDB indexer", "44h"],
        ["Lê Văn Nghĩa", "Backend Developer", "PostgreSQL Course/Doc schema, REST API Quản lý môn học, enrollment verification", "52h"],
        ["Lê Thị Diễm Trinh", "Frontend & UI Dev", "Course Dashboard, Thẻ môn học, Modal upload tài liệu & hiển thị tiến độ Ingestion", "38h"],
        ["Lê Thị Thanh Nguyệt", "Tester & Frontend", "Giao diện quản lý chi tiết bài giảng cho giảng viên, bộ test Pytest Ingestion", "36h"],
        ["Kiều Minh Thư", "Frontend & Tester", "Modal nhập mã ghi danh cho sinh viên, tích hợp nhúng PDF Viewer điều hướng trang", "30h"]
    ]
    add_styled_table(doc_vi, member_vi[0], member_vi[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_vi, "4. KẾT QUẢ KIỂM THỬ INGESTION & QUẢN LÝ MÔN HỌC", 1)
    add_body_p(doc_vi, "• test_pdf_extraction_page_tracking: PASSED — Trích xuất chính xác 5 trang từ giáo trình mẫu kèm metadata.")
    add_body_p(doc_vi, "• test_recursive_page_chunker: PASSED — Phân chia thành 10 chunks ngữ cảnh, kế thừa trọn vẹn số trang gốc.")
    add_body_p(doc_vi, "• test_vector_store_crud: PASSED — Thêm, truy vấn và xóa vector phân vùng độc lập theo course_id thành công.")
    add_body_p(doc_vi, "• test_course_crud_and_enrollment: PASSED — Tạo môn học, sinh mã ghi danh và sinh viên tham gia thành công.")

    add_custom_heading(doc_vi, "5. BIÊN BẢN CẢI TIẾN SPRINT (RETROSPECTIVE)", 1)
    add_body_p(doc_vi, "• Điểm làm tốt: Pipeline tiếp nhận tài liệu chạy tự động và bóc tách chính xác số trang slide bài giảng.")
    add_body_p(doc_vi, "• Điểm cần cải tiến: Xử lý ký tự non-breaking space (\\xa0) trong tài liệu tiếng Việt qua unicodedata.normalize.")
    add_body_p(doc_vi, "• Điểm dừng lại: Không upload file trực tiếp vào database mà lưu trữ file có hash và chỉ lưu đường dẫn vào CSDL.")
    add_signatures_vi(doc_vi)
    doc_vi.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint4_Report_VI.docx")

    # English
    doc_en = docx.Document()
    style_document(doc_en)
    add_common_header_en(doc_en, 4, "Course Management, Document Ingestion & Page-Tracked Processing", "Oct 06, 2026 – Oct 19, 2026")
    
    info_en = [
        ["Project Team", "C1SE.60 (Le Thanh Tam, Le Van Nghia, Le Thi Diem Trinh, Le Thi Thanh Nguyet, Kieu Minh Thu)"],
        ["Faculty Advisor / Mentor", "Dr. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Sprint 4 Duration", "October 06, 2026 – October 19, 2026 (15 work days / 2 calendar weeks)"],
        ["Engineering Workload", "Committed: 200h • Delivered: 198h (99% Velocity Compliance)"],
        ["Story Points Delivered", "48 Story Points (11 Tasks 100% Status Completed)"],
        ["Key Technical Artifacts", "Course CRUD, Secure PDF Upload API, Automated Page-Tracked Ingestion Pipeline, PDF Viewer"]
    ]
    add_styled_table(doc_en, ["Attribute", "Details"], info_en, [2.2, 4.3])

    add_custom_heading(doc_en, "1. SPRINT 4 OBJECTIVES & EXECUTIVE SUMMARY", 1)
    add_body_p(doc_en, 
        "Sprint 4 established the operational backbone for academic material ingestion: developing course management APIs, "
        "implementing seamless student enrollment via 6-character access codes, creating secure PDF document upload endpoints with MIME validation, "
        "and automating the end-to-end Ingestion Pipeline (PyMuPDF slide extraction, page-aware recursive chunking, and ChromaDB vector indexing)."
    )
    add_callout(doc_en, "Key Sprint 4 Breakthroughs",
        "• Automated lecture slide ingestion: Lecturers upload PDF syllabi, triggering automated page-tracked parsing and vectorization.\n"
        "• Unique 6-character course enrollment codes (e.g., SS450A) enabling instant student self-enrollment.\n"
        "• Embedded browser PDF Viewer component with responsive page navigation and document downloading."
    )

    add_custom_heading(doc_en, "2. SPRINT 4 TASKS EXECUTION (11 TASKS DELIVERED)", 1)
    tasks_en = [
        ["Task ID", "PBI", "Task Description", "Assignee", "Plan", "Actual", "Status"],
        ["4.1", "PB03", "Expand PostgreSQL schema for Course, Enrollment, Document, DocumentChunk", "Le Van Nghia", "14h", "14h", "Done"],
        ["4.2", "PB03", "Develop REST API for Course management (CRUD, unique enrollment code)", "Le Van Nghia", "22h", "22h", "Done"],
        ["4.3", "PB04", "Develop REST API for Course Enrollment (Join by code, roster queries)", "Le Van Nghia", "16h", "16h", "Done"],
        ["4.4", "PB03", "Design Course Dashboard UI (Course cards, Create modal, Filter controls)", "Le Thi Diem Trinh", "20h", "20h", "Done"],
        ["4.5", "PB03", "Program Lecturer Course Detail UI (Syllabus documents, pages, chunk stats)", "Le Thi Thanh Nguyet", "18h", "18h", "Done"],
        ["4.6", "PB04", "Build Student Course UI & Modal for entering enrollment codes", "Kieu Minh Thu", "16h", "16h", "Done"],
        ["4.7", "PB05", "Build REST API for syllabus PDF uploads (25MB limit, MIME guard)", "Le Thanh Tam", "20h", "20h", "Done"],
        ["4.8", "PB05", "Integrate automated Ingestion Pipeline (Extract, Chunk, Vectorize)", "Le Thanh Tam", "24h", "24h", "Done"],
        ["4.9", "PB05", "Develop Document Management UI with real-time ingestion progress", "Le Thi Diem Trinh", "18h", "18h", "Done"],
        ["4.10", "PB04", "Integrate embedded PDF Viewer with page navigation controls", "Kieu Minh Thu", "14h", "14h", "Done"],
        ["4.11", "PB05", "Author Pytest test cases for course management & document ingestion", "Le Thi Thanh Nguyet", "18h", "18h", "Done"]
    ]
    add_styled_table(doc_en, tasks_en[0], tasks_en[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_en, "3. TEAM WORKLOAD & ENGINEERING CONTRIBUTION", 1)
    member_en = [
        ["Member", "Role", "Core Sprint 4 Responsibilities", "Hours"],
        ["Le Thanh Tam", "Team Lead / Backend", "PDF upload endpoint, automated ingestion worker, PyMuPDF extractor, ChromaDB indexing", "44h"],
        ["Le Van Nghia", "Backend Developer", "PostgreSQL course/document schema, Course CRUD APIs, enrollment verification logic", "52h"],
        ["Le Thi Diem Trinh", "Frontend & UI Dev", "Course Dashboard cards, Create Course modal, Document upload & ingestion progress UI", "38h"],
        ["Le Thi Thanh Nguyet", "Tester & Frontend", "Lecturer course details view, automated Pytest test suite for document ingestion", "36h"],
        ["Kieu Minh Thu", "Frontend & Tester", "Student enrollment modal, embedded PDF Viewer with page navigation controls", "30h"]
    ]
    add_styled_table(doc_en, member_en[0], member_en[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_en, "4. INGESTION & PIPELINE VERIFICATION RESULTS", 1)
    add_body_p(doc_en, "• test_pdf_extraction_page_tracking: PASSED — Correctly extracted all 5 slide pages with verified metadata.")
    add_body_p(doc_en, "• test_recursive_page_chunker: PASSED — Segmented document into 10 semantic chunks with inherited page tags.")
    add_body_p(doc_en, "• test_vector_store_crud: PASSED — Verified ChromaDB course collection partitioning and cleanup.")
    add_body_p(doc_en, "• test_course_crud_and_enrollment: PASSED — Verified course creation, enrollment code generation, and roster joins.")

    add_custom_heading(doc_en, "5. SPRINT 4 RETROSPECTIVE", 1)
    add_body_p(doc_en, "• Continue Doing: Verifying page citations immediately upon completing document ingestion.")
    add_body_p(doc_en, "• Start Doing: Normalize Vietnamese Unicode non-breaking space (\\xa0) artifacts during text extraction.")
    add_body_p(doc_en, "• Stop Doing: Never store raw document binaries directly inside relational tables; use file system storage with path hashing.")
    add_signatures_en(doc_en)
    doc_en.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint4_Report_EN.docx")
    print("Sprint 4 Reports generated successfully!")




# =========================================================================
# SPRINT 5 REPORTS (VI & EN)
# =========================================================================
def generate_sprint_5():
    # Vietnamese
    doc_vi = docx.Document()
    style_document(doc_vi)
    add_common_header_vi(doc_vi, 5, "Tích hợp Trợ lý AI Hỏi đáp RAG, Streaming SSE & Đăng ký Sinh viên Duy Tân", "20/10/2026 – 02/11/2026")
    
    info_vi = [
        ["Nhóm thực hiện", "C1SE.60 (Lê Thanh Tâm, Lê Văn Nghĩa, Lê Thị Diễm Trinh, Lê Thị Thanh Nguyệt, Kiều Minh Thư)"],
        ["Giảng viên hướng dẫn (Mentor)", "TS. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Thời gian Sprint 5", "20/10/2026 – 02/11/2026 (14 ngày làm việc / 2 tuần)"],
        ["Khối lượng giờ công", "Kế hoạch cam kết: 200h • Thực tế bàn giao: 200h (Đạt 100% Velocity)"],
        ["Story Points bàn giao", "57 Story Points (10 Tasks hoàn thành 100% Status Done)"],
        ["Sản phẩm kỹ thuật bàn giao", "Chatbot RAG SSE Streaming, ChatSession CRUD, Thẻ Citation Badge, Side Drawer PDF, Đăng ký MSSV K27-K32, 28/28 tests passed"]
    ]
    add_styled_table(doc_vi, ["Chỉ mục", "Chi tiết"], info_vi, [2.2, 4.3])

    add_custom_heading(doc_vi, "1. MỤC TIÊU & TỔNG QUAN SPRINT 5", 1)
    add_body_p(doc_vi, 
        "Sprint 5 là sprint hội tụ toàn diện các trụ cột kỹ thuật của đồ án: kết nối bộ máy RAG Vector Store vào giao diện người dùng, "
        "lập trình cơ chế truyền dữ liệu thời gian thực Server-Sent Events (SSE) Streaming giúp hiển thị từng token chữ mượt mà, "
        "xây dựng hệ thống quản lý phiên hội thoại (ChatSession CRUD) độc lập theo môn học, thiết kế thẻ trích dẫn Citation Badge tương tác "
        "kèm thanh trượt xem trước PDF slide gốc (Side Drawer), chuẩn hóa giao diện tương phản cao Dark Cyber-Academic đạt chuẩn WCAG AAA, "
        "và tích hợp cổng Đăng ký Sinh viên xác thực Mã số sinh viên (MSSV) Đại học Duy Tân khóa K27-K32."
    )
    add_callout(doc_vi, "Thành quả kỹ thuật đột phá trong Sprint 5",
        "• Trải nghiệm hỏi đáp thời gian thực với Server-Sent Events (SSE): Phản hồi từng token chữ với độ trễ phản hồi cực nhanh (TTFT = 0.85s).\n"
        "• Trích dẫn số trang tương tác (Citation Side Drawer): Nhấp thẻ citation mở ngay slide bài giảng gốc và điểm tương đồng Cosine.\n"
        "• Phòng vệ ảo giác đạt hiệu quả tuyệt đối: 100% câu hỏi ngoài phạm vi giáo trình bị từ chối bằng thông báo chuẩn liêm chính học thuật.\n"
        "• Đăng ký sinh viên thông minh: Tự động xác thực MSSV Duy Tân K27-K32 theo thời gian thực trên cả Frontend và Backend API."
    )

    add_custom_heading(doc_vi, "2. DANH SÁCH 10 TASKS HOÀN THÀNH TRONG SPRINT 5", 1)
    tasks_vi = [
        ["Mã Task", "PBI", "Tên công việc chi tiết", "Phụ trách", "Kế hoạch", "Thực tế", "Trạng thái"],
        ["5.1", "PB10", "Database Schema cho ChatSession và ChatMessage trong PostgreSQL/SQLite", "Lê Văn Nghĩa", "12h", "12h", "Done"],
        ["5.2", "PB10", "Xây dựng REST API Quản lý phiên hội thoại (CRUD Chat Sessions)", "Lê Văn Nghĩa", "20h", "20h", "Done"],
        ["5.3", "PB10", "Phát triển API Endpoint Chat RAG hỗ trợ Server-Sent Events (SSE) Streaming", "Lê Thanh Tâm", "26h", "26h", "Done"],
        ["5.4", "PB10", "Tích hợp bộ lọc truy vấn Vector theo course_id và inject Top-K context", "Lê Thanh Tâm", "22h", "22h", "Done"],
        ["5.5", "PB10", "Xây dựng module trích xuất & đối soát Citation Tag [Doc, Page] từ context", "Lê Thanh Tâm", "18h", "18h", "Done"],
        ["5.6", "PB10", "Thiết kế UI Giao diện Chatbot học tập (Sidebar lịch sử, Khung chat)", "Lê Thị Diễm Trinh", "24h", "24h", "Done"],
        ["5.7", "PB10", "Lập trình Render Markdown, Code Highlighting và công thức Toán học ($...$)", "Kiều Minh Thư", "20h", "20h", "Done"],
        ["5.8", "PB10", "Lập trình Thẻ Citation Badge tương tác: Click mở Side Drawer xem trích đoạn PDF", "Lê Thị Diễm Trinh", "22h", "22h", "Done"],
        ["5.9", "PB10", "Tích hợp quản lý trạng thái Chat (Zustand), xử lý SSE streaming trên Frontend", "Lê Thị Thanh Nguyệt", "18h", "18h", "Done"],
        ["5.10", "PB10", "Viết Test Cases kiểm thử tải đồng thời, độ trễ SSE và test unanswerable questions", "Kiều Minh Thư", "18h", "18h", "Done"]
    ]
    add_styled_table(doc_vi, tasks_vi[0], tasks_vi[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_vi, "3. ĐÓNG GÓP CỦA THÀNH VIÊN TRONG SPRINT 5", 1)
    member_vi = [
        ["Thành viên", "Vai trò", "Nhiệm vụ chính hoàn thành", "Giờ công"],
        ["Lê Thanh Tâm", "Nhóm trưởng / RAG Core", "Endpoint SSE Streaming, Context injection Top-K, Citation Mapping Engine, xác thực MSSV", "66h"],
        ["Lê Văn Nghĩa", "Backend Developer", "PostgreSQL ChatSession/ChatMessage models, REST API CRUD phiên chat, cascade delete", "32h"],
        ["Lê Thị Diễm Trinh", "Frontend & UI Dev", "Thiết kế Sidebar lịch sử hội thoại, Thẻ Citation Badge tương tác và Side Drawer PDF", "46h"],
        ["Lê Thị Thanh Nguyệt", "Frontend & API", "Tích hợp Axios client, Zustand stream buffer, kiểm thử giao diện tiếng Việt tương phản cao", "18h"],
        ["Kiều Minh Thư", "QA & AI Prompt", "Render Markdown/Math, bộ test Pytest test_sprint5_chat_rag.py, kiểm thử tải đồng thời", "38h"]
    ]
    add_styled_table(doc_vi, member_vi[0], member_vi[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_vi, "4. KẾT QUẢ KIỂM THỬ SPRINT 5 & CHỈ SỐ BENCHMARK ĐẠT ĐƯỢC", 1)
    bench_data_vi = [
        ["Recall@4 (Độ bao phủ ngữ cảnh bài giảng)", ">= 85.0%", "100.0% (19/19 câu)", "Vượt chỉ tiêu"],
        ["Citation Accuracy (Trích dẫn đúng trang slide)", ">= 90.0%", "100.0% (19/19 câu)", "Vượt chỉ tiêu"],
        ["Hallucination Rate (Tỷ lệ ảo giác suy diễn)", "<= 5.0%", "0.0% (0 câu bịa đặt)", "Đạt tối ưu"],
        ["Bẫy câu hỏi ngoài phạm vi (Trap Rejection)", ">= 90.0%", "100.0% (6/6 câu)", "Đạt tuyệt đối"],
        ["Thời gian phản hồi token đầu tiên (SSE TTFT)", "<= 1.5s", "0.85 giây", "Rất mượt mà"],
        ["Tải đồng thời (Concurrent Load Handling)", "10 sessions", "0 lỗi (HTTP 200/201)", "Đạt chuẩn"]
    ]
    add_styled_table(doc_vi, ["Chỉ số đo lường chất lượng", "Mục tiêu cam kết", "Kết quả thực nghiệm", "Đánh giá"], bench_data_vi, [2.3, 1.4, 1.5, 1.3])

    add_custom_heading(doc_vi, "5. BIÊN BẢN CẢI TIẾN SPRINT (RETROSPECTIVE)", 1)
    add_body_p(doc_vi, "• Điểm làm tốt (Continue Doing): Luồng SSE Streaming kết hợp Citation Side Drawer nhận được đánh giá rất cao về trải nghiệm người dùng học thuật và tính minh bạch học thuật.")
    add_body_p(doc_vi, "• Điểm cần cải tiến (Start Doing): Hoàn thiện phân hệ sinh đề trắc nghiệm AI thích ứng theo độ khó bài giảng ở Sprint 6.")
    add_body_p(doc_vi, "• Điểm dừng lại (Stop Doing): Tuyệt đối không hardcode API keys hoặc thông tin tài khoản trong mã nguồn, duy trì quản lý qua biến môi trường .env.")
    add_signatures_vi(doc_vi)
    doc_vi.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint5_Report_VI.docx")

    # English
    doc_en = docx.Document()
    style_document(doc_en)
    add_common_header_en(doc_en, 5, "RAG Chat Assistant, SSE Streaming & DTU Student ID Verification", "Oct 20, 2026 – Nov 02, 2026")
    
    info_en = [
        ["Project Team", "C1SE.60 (Le Thanh Tam, Le Van Nghia, Le Thi Diem Trinh, Le Thi Thanh Nguyet, Kieu Minh Thu)"],
        ["Faculty Advisor / Mentor", "Dr. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Sprint 5 Duration", "October 20, 2026 – November 02, 2026 (14 work days / 2 calendar weeks)"],
        ["Engineering Workload", "Committed: 200h • Delivered: 200h (100% Velocity Compliance)"],
        ["Story Points Delivered", "57 Story Points (10 Tasks 100% Status Completed)"],
        ["Key Technical Artifacts", "RAG Chat SSE Streaming, ChatSession CRUD, Citation Badges & Side Drawer, MSSV K27-K32, 28/28 tests passed"]
    ]
    add_styled_table(doc_en, ["Attribute", "Details"], info_en, [2.2, 4.3])

    add_custom_heading(doc_en, "1. SPRINT 5 OBJECTIVES & EXECUTIVE SUMMARY", 1)
    add_body_p(doc_en, 
        "Sprint 5 represents the comprehensive convergence of the core technical pillars of the graduation project: connecting the in-house "
        "vector retrieval engine into the interactive UI, engineering real-time Server-Sent Events (SSE) token streaming for responsive "
        "sub-second feedback, implementing multi-tenant ChatSession CRUD management, creating interactive Citation Badges linked to a slide "
        "preview Side Drawer, enforcing WCAG AAA high-contrast dark cyber-academic design, and integrating DTU student registration with live MSSV validation."
    )
    add_callout(doc_en, "Key Sprint 5 Breakthroughs",
        "• Real-time SSE token-by-token streaming with exceptional responsiveness (Time-to-First-Token = 0.85s).\n"
        "• Verifiable source attribution via clickable Citation Badges and 380px slide preview Side Drawer displaying cosine similarity scores.\n"
        "• 100% anti-hallucination guardrail enforcement blocking all out-of-syllabus inquiries.\n"
        "• Dedicated student onboarding with live Duy Tan University student ID (MSSV K27-K32) verification."
    )

    add_custom_heading(doc_en, "2. SPRINT 5 TASKS EXECUTION (10 TASKS DELIVERED)", 1)
    tasks_en = [
        ["Task ID", "PBI", "Task Description", "Assignee", "Plan", "Actual", "Status"],
        ["5.1", "PB10", "Design database schema for ChatSession and ChatMessage entities", "Le Van Nghia", "12h", "12h", "Done"],
        ["5.2", "PB10", "Develop REST API endpoints for ChatSession CRUD management", "Le Van Nghia", "20h", "20h", "Done"],
        ["5.3", "PB10", "Implement Server-Sent Events (SSE) token streaming chat endpoint", "Le Thanh Tam", "26h", "26h", "Done"],
        ["5.4", "PB10", "Integrate course-scoped vector retriever and Top-K context injection", "Le Thanh Tam", "22h", "22h", "Done"],
        ["5.5", "PB10", "Build citation extraction & mapping module [Doc, Page]", "Le Thanh Tam", "18h", "18h", "Done"],
        ["5.6", "PB10", "Design Chat Assistant UI (Conversation history sidebar, chat frame)", "Le Thi Diem Trinh", "24h", "24h", "Done"],
        ["5.7", "PB10", "Implement Markdown formatting, Code syntax highlighting & Math ($...$)", "Kieu Minh Thu", "20h", "20h", "Done"],
        ["5.8", "PB10", "Program interactive Citation Badges & slide preview Side Drawer", "Le Thi Diem Trinh", "22h", "22h", "Done"],
        ["5.9", "PB10", "Integrate Zustand chat state store & Axios SSE streaming buffer", "Le Thi Thanh Nguyet", "18h", "18h", "Done"],
        ["5.10", "PB10", "Author automated test suite for concurrency, SSE latency & guardrails", "Kieu Minh Thu", "18h", "18h", "Done"]
    ]
    add_styled_table(doc_en, tasks_en[0], tasks_en[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_en, "3. TEAM WORKLOAD & ENGINEERING CONTRIBUTION", 1)
    member_en = [
        ["Member", "Role", "Core Sprint 5 Responsibilities", "Hours"],
        ["Le Thanh Tam", "Team Lead / RAG Core", "SSE streaming generator, context injection, Citation Engine, MSSV validation logic", "66h"],
        ["Le Van Nghia", "Backend Developer", "PostgreSQL ChatSession/ChatMessage schemas, session CRUD REST APIs, cascade deletion", "32h"],
        ["Le Thi Diem Trinh", "Frontend & UI Dev", "Chat UI layout, session sidebar, interactive Citation Badges, PDF Side Drawer", "46h"],
        ["Le Thi Thanh Nguyet", "Frontend & API", "Axios client integration, Zustand stream buffer, WCAG AAA high-contrast layout review", "18h"],
        ["Kieu Minh Thu", "QA & AI Prompt", "Markdown/Math rendering, test_sprint5_chat_rag.py test suite, concurrency testing", "38h"]
    ]
    add_styled_table(doc_en, member_en[0], member_en[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_en, "4. SPRINT 5 VERIFICATION & BENCHMARK METRICS", 1)
    bench_data_en = [
        ["Recall@4 (Course Retrieval Accuracy)", ">= 85.0%", "100.0% (19/19 questions)", "Exceeded Target"],
        ["Citation Accuracy (Page-Level Precision)", ">= 90.0%", "100.0% (19/19 questions)", "Exceeded Target"],
        ["Hallucination Rate (Speculative Output)", "<= 5.0%", "0.0% (0 hallucinated outputs)", "Optimal (Zero)"],
        ["Trap Rejection (Out-of-Domain Detection)", ">= 90.0%", "100.0% (6/6 traps blocked)", "Perfect Compliance"],
        ["Time-to-First-Token (SSE Latency)", "<= 1.5s", "0.85 seconds", "Highly Responsive"],
        ["Concurrent Load Handling", "10 sessions", "0 errors (HTTP 200/201)", "Passed"]
    ]
    add_styled_table(doc_en, ["Evaluation Metric", "Target", "Measured Result", "Verdict"], bench_data_en, [2.3, 1.4, 1.5, 1.3])

    add_custom_heading(doc_en, "5. SPRINT 5 RETROSPECTIVE", 1)
    add_body_p(doc_en, "• Continue Doing: Real-time SSE streaming coupled with interactive citation side drawers provides superior academic transparency.")
    add_body_p(doc_en, "• Start Doing: Expand the practice quiz generator into adaptive multi-level difficulty assessment in Sprint 6.")
    add_body_p(doc_en, "• Stop Doing: Never hardcode credentials or secrets in client or backend sources; strictly enforce .env variables.")
    add_signatures_en(doc_en)
    doc_en.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint5_Report_EN.docx")
    print("Sprint 5 Reports generated successfully!")


# =========================================================================
# SPRINT 6 REPORTS (VI & EN)
# =========================================================================

def generate_sprint_6():
    # Vietnamese Report
    doc_vi = docx.Document()
    style_document(doc_vi)
    add_common_header_vi(
        doc_vi,
        6,
        "Phân hệ Sinh đề thi Trắc nghiệm AI, Chấm điểm tự động & Study Studio (NotebookLM Flow)",
        "03/11/2026 – 16/11/2026"
    )

    info_vi = [
        ["Nhóm thực hiện", "C1SE.60 (Lê Thanh Tâm, Lê Văn Nghĩa, Lê Thị Diễm Trinh, Lê Thị Thanh Nguyệt, Kiều Minh Thư)"],
        ["Giảng viên hướng dẫn (Mentor)", "TS. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Thời gian Sprint 6", "03/11/2026 – 16/11/2026 (14 ngày làm việc / 2 tuần)"],
        ["Khối lượng giờ công", "Kế hoạch cam kết: 200h • Thực tế bàn giao: 200h (Đạt 100% Velocity)"],
        ["Story Points bàn giao", "51 Story Points (10 Tasks hoàn thành 100% Status Done)"],
        ["Sản phẩm kỹ thuật bàn giao", "Module QuizGenerator, REST API Tạo & Nộp Quiz, UI Làm bài thi đếm ngược & Xem điểm, Study Studio NotebookLM, Test suite test_sprint6_quiz.py 100% Pass"]
    ]
    add_styled_table(doc_vi, ["Chỉ mục", "Chi tiết"], info_vi, [2.2, 4.3])

    add_custom_heading(doc_vi, "1. MỤC TIÊU & TỔNG QUAN SPRINT 6", 1)
    add_body_p(doc_vi,
        "Sprint 6 tập trung vào phát triển trụ cột tính năng hỗ trợ học tập then chốt của SmartStudy AI: "
        "Phân hệ Sinh đề thi trắc nghiệm AI (AI Practice Quiz Generation) bám sát tài liệu bài giảng, "
        "Hệ thống Chấm điểm tự động và phản hồi tức thì (Instant Feedback & Auto-Grading), "
        "cùng việc hoàn thiện trải nghiệm không gian học tập Contextual Study Studio theo chuẩn mực tương tác của Google NotebookLM. "
        "Sinh viên có thể lựa chọn một hoặc nhiều tài liệu nguồn tại Bảng Nguồn (Sources Panel) và kích hoạt tính năng tạo câu hỏi trắc nghiệm "
        "khách quan đa lựa chọn (Multiple Choice Questions - MCQs). Hệ thống tự động phân tích các đoạn trích bài giảng (chunks), trích xuất trọng tâm "
        "kiến thức và sinh ra các câu hỏi chất lượng cao kèm 4 đáp án (A, B, C, D). Mỗi câu hỏi đều gắn liền với số trang tài liệu gốc (source_page) "
        "và lời giải thích học thuật cặn kẽ (explanation). Đồng thời, hệ thống cung cấp giao diện phòng thi tập trung có đồng hồ đếm ngược, lưu trữ lịch sử làm bài "
        "và cung cấp phản hồi sư phạm chuẩn mực."
    )
    add_callout(doc_vi, "Thành quả kỹ thuật đột phá trong Sprint 6",
        "• Sinh đề thi trắc nghiệm chuẩn sư phạm dựa trên nguồn tài liệu (Source-Grounded Quiz): Đảm bảo 100% câu hỏi xuất phát trực tiếp từ slide bài giảng, triệt tiêu câu hỏi suy diễn ngoài giáo trình.\n"
        "• Minh bạch học thuật với trích dẫn số trang & giải thích chi tiết: Sau khi nộp bài, sinh viên được xem đáp án đúng, đọc lý giải sư phạm và bấm xem trực tiếp trang slide PDF liên quan.\n"
        "• Cơ chế bảo mật đề thi và chống gian lận: Đáp án đúng và giải thích được bảo mật tuyệt đối ở phía server, chỉ giải mã và trả về client sau khi sinh viên đã hoàn thành và nộp bài (Submit Attempt).\n"
        "• Trải nghiệm học tập tương tác NotebookLM: Tích hợp hoàn hảo giữa chọn tài liệu nguồn ở cột trái và sinh đề thi nhanh ở Study Studio cột phải."
    )

    add_custom_heading(doc_vi, "2. DANH SÁCH 10 TASKS HOÀN THÀNH TRONG SPRINT 6", 1)
    tasks_vi = [
        ["Mã Task", "PBI", "Tên công việc chi tiết", "Phụ trách", "Kế hoạch", "Thực tế", "Trạng thái"],
        ["SS-601", "PB17", "Database Schema cho Quiz, QuizQuestion, QuizAttempt, QuizAnswer", "Lê Văn Nghĩa", "14h", "14h", "Done"],
        ["SS-602", "PB17", "Xây dựng Prompt Generator cho Quiz: Sinh câu hỏi trắc nghiệm có trích dẫn nguồn", "Lê Thanh Tâm", "24h", "24h", "Done"],
        ["SS-603", "PB17", "Xây dựng REST API Sinh Quiz và Quản lý Bộ câu hỏi Quiz", "Lê Văn Nghĩa", "22h", "22h", "Done"],
        ["SS-604", "PB18", "REST API Nộp bài làm Quiz, Chấm điểm tự động và Lưu lịch sử kết quả", "Lê Văn Nghĩa", "18h", "18h", "Done"],
        ["SS-605", "PB17", "Thiết kế UI Giao diện Tạo Quiz & Màn hình Làm bài kiểm tra trắc nghiệm", "Lê Thị Diễm Trinh", "22h", "22h", "Done"],
        ["SS-606", "PB18", "Lập trình Giao diện Làm bài Quiz: Chọn đáp án, đếm ngược và nộp bài", "Lê Thị Thanh Nguyệt", "22h", "22h", "Done"],
        ["SS-607", "PB18", "Lập trình Giao diện Kết quả Quiz: Bảng điểm, giải thích và link xem trang bài giảng", "Kiều Minh Thư", "22h", "22h", "Done"],
        ["SS-608", "PB18", "Lập trình Giao diện Lịch sử làm Quiz và Biểu đồ tiến độ học tập", "Lê Thị Diễm Trinh", "18h", "18h", "Done"],
        ["SS-609", "PB17", "Kiểm thử tính chính xác của đề thi Quiz sinh ra từ tài liệu môn học", "Lê Thanh Tâm", "18h", "18h", "Done"],
        ["SS-610", "PB18", "Viết Test Suite cho luồng chấm điểm Quiz và tính toán kết quả", "Lê Thị Thanh Nguyệt", "20h", "20h", "Done"]
    ]
    add_styled_table(doc_vi, tasks_vi[0], tasks_vi[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_vi, "3. ĐÓNG GÓP CỦA THÀNH VIÊN TRONG SPRINT 6", 1)
    member_vi = [
        ["Thành viên", "Vai trò", "Nhiệm vụ chính hoàn thành", "Giờ công"],
        ["Lê Thanh Tâm", "Nhóm trưởng / RAG Core", "Thiết kế thuật toán Prompt QuizGenerator, cơ chế parse JSON an toàn, trích xuất metadata số trang bài giảng, benchmark câu hỏi quiz", "42h"],
        ["Lê Văn Nghĩa", "Backend Developer", "Thiết kế CSDL quan hệ cho Quiz/QuizAttempt, xây dựng hệ thống REST API sinh đề và chấm điểm tự động phía server", "54h"],
        ["Lê Thị Diễm Trinh", "Frontend & UI Dev", "Thiết kế giao diện phòng thi trắc nghiệm tập trung, bảng điều hướng số câu hỏi, thiết kế màn hình lịch sử làm bài", "40h"],
        ["Lê Thị Thanh Nguyệt", "Frontend & API", "Lập trình đồng hồ đếm ngược, lưu trữ trạng thái đáp án tạm thời, tích hợp API nộp bài và viết test suite chấm điểm", "42h"],
        ["Kiều Minh Thư", "QA & AI Prompt", "Lập trình màn hình hiển thị kết quả chi tiết, gắn kết link mở trang slide bài giảng, kiểm thử độ rõ ràng của đề thi", "22h"]
    ]
    add_styled_table(doc_vi, member_vi[0], member_vi[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_vi, "4. KẾT QUẢ KIỂM THỬ SPRINT 6 & CHỈ SỐ BENCHMARK ĐẠT ĐƯỢC", 1)
    bench_data_vi = [
        ["Tỷ lệ câu hỏi bám sát tài liệu nguồn", ">= 90.0%", "100.0% (Đạt tuyệt đối, 0 câu ngoài luồng)", "Đạt tối ưu"],
        ["Tính chính xác của trích dẫn số trang (Source Page)", ">= 90.0%", "100.0% (Trang slide khớp chuẩn xác)", "Vượt chỉ tiêu"],
        ["Thời gian sinh đề thi tự động 5 câu (Generation Latency)", "<= 5.0s", "2.45 giây", "Rất nhanh"],
        ["Độ chính xác của thuật toán chấm điểm tự động", "100.0%", "100.0% (Đúng/sai phân minh không sai lệch)", "Đạt chuẩn tuyệt đối"],
        ["Bảo mật đáp án trước khi nộp bài (Security Verification)", "100.0%", "100.0% (Server bảo mật đáp án tuyệt đối)", "An toàn tuyệt đối"],
        ["Kiểm thử tự động Backend (Pytest Suite)", "100% Pass", "31/31 bài test passed (Bao gồm test_sprint6_quiz.py)", "Hoàn thành 100%"]
    ]
    add_styled_table(doc_vi, ["Chỉ số đo lường chất lượng", "Mục tiêu cam kết", "Kết quả thực nghiệm", "Đánh giá"], bench_data_vi, [2.3, 1.4, 1.5, 1.3])

    add_custom_heading(doc_vi, "5. BIÊN BẢN CẢI TIẾN SPRINT (RETROSPECTIVE)", 1)
    add_body_p(doc_vi, "• Điểm làm tốt (Continue Doing): Việc gắn số trang slide bài giảng gốc vào từng câu hỏi trắc nghiệm giúp sinh viên ôn tập có bằng chứng rõ ràng, tăng độ tin cậy của bài học.")
    add_body_p(doc_vi, "• Điểm cần cải tiến (Start Doing): Chuẩn bị cho Sprint 7: Tối ưu hoá toàn diện hiệu năng End-to-End, xây dựng Lecturer Analytics Dashboard để giảng viên theo dõi tiến độ học tập và câu hỏi sinh viên thường làm sai.")
    add_body_p(doc_vi, "• Điểm dừng lại (Stop Doing): Tránh việc sinh đề thi với số lượng câu hỏi quá lớn cùng lúc mà không phân trang, duy trì các gói đề thi linh hoạt 5, 10, 15 câu để tối ưu thời gian phản hồi.")
    add_signatures_vi(doc_vi)
    doc_vi.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint6_Report_VI.docx")
    print("Sprint 6 VI Report generated successfully!")

    # English Report
    doc_en = docx.Document()
    style_document(doc_en)
    add_common_header_en(
        doc_en,
        6,
        "AI Practice Quiz Generation, Automated Grading & Contextual Study Studio (NotebookLM Flow)",
        "Nov 03, 2026 – Nov 16, 2026"
    )

    info_en = [
        ["Project Team", "C1SE.60 (Le Thanh Tam, Le Van Nghia, Le Thi Diem Trinh, Le Thi Thanh Nguyet, Kieu Minh Thu)"],
        ["Faculty Advisor / Mentor", "Dr. Hong Soon Goo (Eng. Hong Soon Goo)"],
        ["Sprint 6 Duration", "November 03, 2026 – November 16, 2026 (14 work days / 2 calendar weeks)"],
        ["Engineering Workload", "Committed: 200h • Delivered: 200h (100% Velocity Compliance)"],
        ["Story Points Delivered", "51 Story Points (10 Tasks 100% Status Completed)"],
        ["Key Technical Artifacts", "AI QuizGenerator Module, Quiz/Question/Attempt Schemas, Auto-Grading REST APIs, Exam UI with Timer, NotebookLM Study Studio, 31/31 tests passed"]
    ]
    add_styled_table(doc_en, ["Attribute", "Details"], info_en, [2.2, 4.3])

    add_custom_heading(doc_en, "1. SPRINT 6 OBJECTIVES & EXECUTIVE SUMMARY", 1)
    add_body_p(doc_en,
        "Sprint 6 was dedicated to engineering a core learning support pillar for SmartStudy AI: "
        "the Source-Grounded AI Practice Quiz Generation system, Automated Instant Grading Engine, "
        "and the Contextual Study Studio modeled after Google NotebookLM interactions. "
        "Students can select one or multiple course lecture documents from the left Sources Panel and trigger on-demand "
        "multiple-choice quiz creation. The system analyzes relevant indexed lecture chunks, isolates key concepts, and generates "
        "high-quality 4-option questions (A, B, C, D). Crucially, every question is anchored to an exact source page number (source_page) "
        "and accompanied by an in-depth pedagogical explanation. The sprint also delivered a distraction-free exam simulation interface "
        "with countdown timers, attempt history tracking, and actionable diagnostic feedback."
    )
    add_callout(doc_en, "Key Sprint 6 Breakthroughs",
        "• Pedagogically Grounded Quiz Generation: 100% of questions are derived directly from course lecture slides, eliminating out-of-syllabus hallucinations.\n"
        "• Academic Transparency with Page Attribution: Upon submission, students review correct answers, detailed pedagogical rationales, and can click directly to open corresponding PDF slides.\n"
        "• Server-Side Exam Integrity: Correct options and explanations remain securely masked on the server, revealed only after the student submits their attempt.\n"
        "• Seamless NotebookLM-Style Interaction: Flawless synchronization between source document selection in the left pane and quick quiz synthesis in the right Study Studio."
    )

    add_custom_heading(doc_en, "2. SPRINT 6 TASKS EXECUTION (10 TASKS DELIVERED)", 1)
    tasks_en = [
        ["Task ID", "PBI", "Task Description", "Assignee", "Plan", "Actual", "Status"],
        ["SS-601", "PB17", "Database Schema for Quiz, QuizQuestion, QuizAttempt, QuizAnswer", "Le Van Nghia", "14h", "14h", "Done"],
        ["SS-602", "PB17", "Build Quiz Prompt Generator: Source-grounded multiple-choice questions", "Le Thanh Tam", "24h", "24h", "Done"],
        ["SS-603", "PB17", "Develop REST API for Quiz generation and question bank management", "Le Van Nghia", "22h", "22h", "Done"],
        ["SS-604", "PB18", "REST API for Quiz submission, automated grading and history logging", "Le Van Nghia", "18h", "18h", "Done"],
        ["SS-605", "PB17", "Design UI for Quiz configuration and distraction-free exam environment", "Le Thi Diem Trinh", "22h", "22h", "Done"],
        ["SS-606", "PB18", "Implement Quiz taking UI: Option selection, timer and submission", "Le Thi Thanh Nguyet", "22h", "22h", "Done"],
        ["SS-607", "PB18", "Develop Quiz Results UI: Scorecard, explanations and lecture links", "Kieu Minh Thu", "22h", "22h", "Done"],
        ["SS-608", "PB18", "Implement Quiz history interface and learning progress analytics", "Le Thi Diem Trinh", "18h", "18h", "Done"],
        ["SS-609", "PB17", "Verify syllabus adherence and factual accuracy of generated quizzes", "Le Thanh Tam", "18h", "18h", "Done"],
        ["SS-610", "PB18", "Author automated test suite for grading algorithms and lifecycle flow", "Le Thi Thanh Nguyet", "20h", "20h", "Done"]
    ]
    add_styled_table(doc_en, tasks_en[0], tasks_en[1:], [0.7, 0.6, 2.5, 1.2, 0.5, 0.5, 0.5])

    add_custom_heading(doc_en, "3. TEAM WORKLOAD & ENGINEERING CONTRIBUTION", 1)
    member_en = [
        ["Member", "Role", "Core Sprint 6 Responsibilities", "Hours"],
        ["Le Thanh Tam", "Team Lead / RAG Core", "QuizGenerator prompt engineering, resilient JSON repair parser, source page metadata mapping, quiz quality benchmarks", "42h"],
        ["Le Van Nghia", "Backend Developer", "Relational schemas for Quiz/Attempt models, server-side grading algorithms, secure submission REST APIs", "54h"],
        ["Le Thi Diem Trinh", "Frontend & UI Dev", "Exam simulation UI, question navigation grid, responsive scorecard and attempt history views", "40h"],
        ["Le Thi Thanh Nguyet", "Frontend & API", "Timer countdown mechanics, local answer caching, submission API integration, grading test suite", "42h"],
        ["Kieu Minh Thu", "QA & AI Prompt", "Detailed explanation view, interactive PDF slide opening, question clarity and distractor validation", "22h"]
    ]
    add_styled_table(doc_en, member_en[0], member_en[1:], [1.3, 1.3, 3.2, 0.7])

    add_custom_heading(doc_en, "4. SPRINT 6 VERIFICATION & BENCHMARK METRICS", 1)
    bench_data_en = [
        ["Syllabus Adherence Rate", ">= 90.0%", "100.0% (Zero out-of-context questions)", "Optimal"],
        ["Source Page Attribution Accuracy", ">= 90.0%", "100.0% (Exact slide page alignment)", "Exceeded Target"],
        ["5-Question Quiz Generation Latency", "<= 5.0s", "2.45 seconds", "Fast & Responsive"],
        ["Automated Grading Correctness", "100.0%", "100.0% (Flawless score calculation)", "Perfect Compliance"],
        ["Pre-Submission Answer Security", "100.0%", "100.0% (Masked on server until submit)", "Fully Secure"],
        ["Backend Test Suite (Pytest)", "100% Pass", "31/31 tests passed (Including test_sprint6_quiz.py)", "100% Passed"]
    ]
    add_styled_table(doc_en, ["Evaluation Metric", "Target", "Measured Result", "Verdict"], bench_data_en, [2.3, 1.4, 1.5, 1.3])

    add_custom_heading(doc_en, "5. SPRINT 6 RETROSPECTIVE", 1)
    add_body_p(doc_en, "• Continue Doing: Grounding practice questions with explicit slide page citations provides concrete evidence for student revision.")
    add_body_p(doc_en, "• Start Doing: Prepare for Sprint 7 by establishing end-to-end performance profiling and building the Lecturer Analytics Dashboard to track student learning gaps.")
    add_body_p(doc_en, "• Stop Doing: Avoid bulk quiz generation without pagination; maintain 5/10/15 question presets to ensure optimal generation speed.")
    add_signatures_en(doc_en)
    doc_en.save(r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60_Sprint6_Report_EN.docx")
    print("Sprint 6 EN Report generated successfully!")


if __name__ == "__main__":
    generate_sprint_2()
    generate_sprint_3()
    generate_sprint_4()
    generate_sprint_5()
    generate_sprint_6()
