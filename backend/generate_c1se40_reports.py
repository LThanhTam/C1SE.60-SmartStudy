import os
import datetime
import openpyxl
from openpyxl.cell.cell import Cell
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, Reference

TEMPLATE_PATH = r"D:\Mon_Hoc_O_Truong\Capstone 1\Mẫu Báo Cáo\C1SE40-Sprint1_Ver1.4.xlsx"

SPRINT_DEFINITIONS = {
    2: {
        "title": "Sprint 2",
        "module": "Sprint 2: RAG Retrieval, Citation & Evaluation Subsystem",
        "start_date": datetime.date(2026, 9, 8),
        "end_date": datetime.date(2026, 9, 21),
        "days_count": 14,
        "members": [
            ("Tam", "Lê Thanh Tâm", 65, 64),
            ("Nghia", "Lê Văn Nghĩa", 45, 44),
            ("Trinh", "Lê Thị Diễm Trinh", 20, 22),
            ("Nguyet", "Lê Thị Thanh Nguyệt", 42, 42),
            ("Thu", "Kiều Minh Thư", 33, 32),
        ],
        "tasks": [
            ("RAG Engine", "Xây dựng thuật toán similarity search Top-K có threshold filter", "Tam", 16, 16, 1, 4),
            ("Database", "Phân vùng dữ liệu vector theo course_id ngăn chặn rò rỉ dữ liệu", "Nghia", 14, 14, 2, 5),
            ("RAG Engine", "Thiết kế & tinh chỉnh System Prompt grounding nghiêm ngặt", "Tam", 15, 14, 3, 6),
            ("AI Service", "Tích hợp LLM client (OpenAI GPT-4o-mini / Gemini API)", "Nghia", 16, 16, 5, 8),
            ("Citation", "Xây dựng cơ chế trích xuất citation tag [Doc, Page] từ context", "Tam", 18, 18, 6, 9),
            ("Frontend", "Thiết kế giao diện thẻ citation xem trước snippet & trang PDF", "Trinh", 20, 22, 7, 10),
            ("RAG Engine", "Lập trình kiểm tra câu hỏi nằm ngoài tài liệu (Insufficient Info)", "Tam", 16, 16, 8, 11),
            ("Testing", "Xây dựng bộ câu hỏi Benchmark Ground-Truth (25 câu hỏi)", "Nguyet", 22, 22, 8, 12),
            ("Testing", "Viết script chạy tự động đánh giá Recall@K và đo lường Latency", "Thu", 18, 18, 10, 13),
            ("Testing", "Thực hiện chấm điểm thủ công Answer Correctness & Hallucination", "Nguyet", 20, 20, 11, 14),
            ("Reporting", "Tổng hợp báo cáo số liệu RAG Benchmark cho Đề cương & Báo cáo", "Thu", 15, 14, 12, 14),
            ("Optimization", "Tối ưu hóa thời gian phản hồi (caching vector, indexing)", "Nghia", 15, 14, 13, 14),
        ]
    },
    3: {
        "title": "Sprint 3",
        "module": "Sprint 3: Core System Architecture & Authentication RBAC",
        "start_date": datetime.date(2026, 9, 22),
        "end_date": datetime.date(2026, 10, 5),
        "days_count": 14,
        "members": [
            ("Tam", "Lê Thanh Tâm", 48, 48),
            ("Nghia", "Lê Văn Nghĩa", 62, 62),
            ("Trinh", "Lê Thị Diễm Trinh", 42, 42),
            ("Nguyet", "Lê Thị Thanh Nguyệt", 30, 30),
            ("Thu", "Kiều Minh Thư", 18, 18),
        ],
        "tasks": [
            ("Database", "Thiết kế ERD & dựng Database Schema PostgreSQL (Users, Roles)", "Nghia", 20, 20, 2, 6),
            ("Backend", "Cấu hình FastAPI Boilerplate, Clean Architecture & Alembic", "Tam", 18, 18, 3, 7),
            ("Backend", "Phát triển REST API Đăng ký, Đăng nhập, Hashing Bcrypt, JWT", "Nghia", 24, 24, 4, 8),
            ("Security", "Xây dựng Middleware & Dependency RBAC bảo vệ endpoints", "Tam", 16, 16, 5, 8),
            ("Frontend", "Thiết kế UI/UX & Design System (Tailwind CSS, Icons)", "Trinh", 20, 20, 1, 5),
            ("Frontend", "Lập trình Giao diện Đăng ký, Đăng nhập & Validation form", "Trinh", 22, 22, 3, 7),
            ("Frontend", "Tích hợp Client State (Zustand) & Axios Interceptor", "Nguyet", 16, 16, 5, 8),
            ("Backend", "Xây dựng REST API Admin Dashboard: Quản lý users & role", "Nghia", 18, 18, 6, 9),
            ("Frontend", "Lập trình Giao diện Quản trị viên (Admin Portal) quản lý Users", "Thu", 18, 18, 7, 10),
            ("Testing", "Viết Unit Test & Integration Test Pytest cho Auth & RBAC", "Tam", 14, 14, 8, 11),
            ("Testing", "Thiết kế Test Cases & Kiểm thử chức năng Auth / RBAC trên UI", "Nguyet", 14, 14, 9, 12),
        ]
    },
    4: {
        "title": "Sprint 4",
        "module": "Sprint 4: Course & Document Management & Automated Ingestion",
        "start_date": datetime.date(2026, 10, 6),
        "end_date": datetime.date(2026, 10, 19),
        "days_count": 14,
        "members": [
            ("Tam", "Lê Thanh Tâm", 44, 44),
            ("Nghia", "Lê Văn Nghĩa", 52, 52),
            ("Trinh", "Lê Thị Diễm Trinh", 38, 38),
            ("Nguyet", "Lê Thị Thanh Nguyệt", 36, 36),
            ("Thu", "Kiều Minh Thư", 30, 30),
        ],
        "tasks": [
            ("Database", "Mở rộng Database Schema PostgreSQL cho Course, Enrollment, Document", "Nghia", 14, 14, 2, 5),
            ("Backend", "Phát triển REST API Quản lý Môn học (CRUD Course, sinh mã tham gia)", "Nghia", 22, 22, 3, 7),
            ("Backend", "Phát triển REST API Tham gia Môn học (Join course by code, enrollments)", "Nghia", 16, 16, 4, 7),
            ("Frontend", "Thiết kế UI Course Dashboard (Thẻ môn học, Modal tạo môn, Bộ lọc)", "Trinh", 20, 20, 1, 5),
            ("Frontend", "Lập trình Giao diện Quản lý Chi tiết Môn học cho Giảng viên", "Nguyet", 18, 18, 3, 6),
            ("Frontend", "Lập trình Giao diện Khóa học & Modal nhập mã tham gia cho Sinh viên", "Thu", 16, 16, 4, 7),
            ("Backend", "Xây dựng REST API Upload file PDF tài liệu môn học (Max 25MB)", "Tam", 20, 20, 5, 8),
            ("AI-RAG", "Tích hợp Ingestion Pipeline tự động (Extract, Chunk, Vectorize)", "Tam", 24, 24, 6, 9),
            ("Frontend", "Lập trình Giao diện Quản lý Tài liệu & Tiến độ Ingestion", "Trinh", 18, 18, 7, 10),
            ("Frontend", "Tích hợp Trình xem tài liệu PDF (PDF Viewer) & tải tài liệu", "Thu", 14, 14, 8, 11),
            ("Testing", "Viết Test Cases & Kiểm thử chức năng Quản lý Môn học & Ingestion", "Nguyet", 18, 18, 9, 12),
            ]
            },
            5: {
            "title": "Sprint 5",
            "module": "Sprint 5: RAG Integration & AI Chat Assistant",
            "start_date": datetime.date(2026, 10, 20),
            "end_date": datetime.date(2026, 11, 2),
            "days_count": 14,
            "members": [
                ("Tam", "Lê Thanh Tâm", 66, 66),
                ("Nghia", "Lê Văn Nghĩa", 32, 32),
                ("Trinh", "Lê Thị Diễm Trinh", 46, 46),
                ("Nguyet", "Lê Thị Thanh Nguyệt", 18, 18),
                ("Thu", "Kiều Minh Thư", 38, 38),
            ],
            "tasks": [
                ("Database", "Database Schema cho ChatSession và ChatMessage trong PostgreSQL", "Nghia", 12, 12, 1, 3),
                ("Backend", "Xây dựng REST API Quản lý phiên hội thoại (CRUD Chat Sessions)", "Nghia", 20, 20, 3, 7),
                ("RAG-Chat", "Phát triển API Endpoint Chat RAG hỗ trợ Server-Sent Events (SSE) Streaming", "Tam", 26, 26, 4, 8),
                ("RAG-Chat", "Tích hợp bộ lọc truy vấn Vector theo course_id hiện tại và inject Top-K context", "Tam", 22, 22, 2, 6),
                ("Citation", "Xây dựng module trích xuất & đối soát Citation Tag [Doc, Page] từ context", "Tam", 18, 18, 6, 9),
                ("Frontend", "Thiết kế UI Giao diện Chatbot học tập (Sidebar lịch sử, Khung chat)", "Trinh", 24, 24, 1, 5),
                ("Frontend", "Lập trình Render Markdown, Code Highlighting và công thức Toán học ($...$)", "Thu", 20, 20, 3, 7),
                ("Frontend", "Lập trình Thẻ Citation Badge tương tác: Click mở Side Drawer xem trích đoạn PDF", "Trinh", 22, 22, 5, 9),
                ("Frontend", "Tích hợp quản lý trạng thái Chat (Zustand), xử lý SSE streaming trên Frontend", "Nguyet", 18, 18, 6, 10),
                ("Testing", "Viết Test Cases kiểm thử tải đồng thời, độ trễ SSE và test unanswerable questions", "Thu", 18, 18, 7, 11),
            ]
            }
            }


def build_sprint_report(s_num, s_info):
    wb = openpyxl.load_workbook(TEMPLATE_PATH)
    
    start_dt = s_info["start_date"]
    end_dt = s_info["end_date"]
    days_cnt = s_info["days_count"]
    dates = [start_dt + datetime.timedelta(days=i) for i in range(days_cnt)]
    
    font_bold = Font(name="Times New Roman", size=13, bold=True)
    font_reg = Font(name="Times New Roman", size=12, bold=False)
    
    fill_yellow = PatternFill(start_color="FFFFFF00", end_color="FFFFFF00", fill_type="solid")
    fill_gray_total = PatternFill(start_color="FFD8D8D8", end_color="FFD8D8D8", fill_type="solid")
    
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    
    # -------------------------------------------------------------
    # 1. SHEET: ESTIMATE
    # -------------------------------------------------------------
    ws_est = wb["Estimate"]
    
    ws_est["C1"].value = "SmartStudy AI (SS-APLA) – AI-Powered Learning Assistant Based on Course Materials"
    ws_est["C2"].value = s_info["module"]
    ws_est["C3"].value = "C1SE.60"
    ws_est["C4"].value = start_dt.strftime("%d/%m/%Y")
    ws_est["C5"].value = end_dt.strftime("%d/%m/%Y")
    
    total_est = sum(m[2] for m in s_info["members"])
    for idx, m in enumerate(s_info["members"]):
        r = 9 + idx
        ws_est.cell(r, 1).value = idx + 1
        ws_est.cell(r, 2).value = m[0]
        ws_est.cell(r, 3).value = m[1]
        ws_est.cell(r, 4).value = m[2]
        ws_est.cell(r, 8).value = "On Time"
    
    ws_est["A14"].value = "Total"
    ws_est["D14"].value = total_est
    
    # Unmerge rows >= 16 in Estimate
    for m in [m for m in list(ws_est.merged_cells.ranges) if m.min_row >= 16]:
        ws_est.unmerge_cells(str(m))
        
    for r in range(16, 75):
        for c in range(1, 35):
            cell = ws_est.cell(r, c)
            if isinstance(cell, Cell):
                cell.value = None
                cell.fill = PatternFill(fill_type=None)
                
    # Clear any old date headers
    for c in range(6, 35):
        cell = ws_est.cell(15, c)
        if isinstance(cell, Cell):
            cell.value = None
            cell.fill = PatternFill(fill_type=None)

    ws_est["A15"].value = f"SPRINT {s_num} REPORT"
    ws_est["B15"].value = "Component"
    ws_est["C15"].value = "Task Name"
    ws_est["D15"].value = "Responsible Member"
    ws_est["E15"].value = "Estimate"
    
    for d_idx, dt in enumerate(dates):
        c = 6 + d_idx
        ws_est.cell(15, c).value = datetime.datetime(dt.year, dt.month, dt.day)
        ws_est.cell(15, c).number_format = "[$-409]d\\-mmm\\-yy"
        ws_est.cell(15, c).font = font_bold
        ws_est.cell(15, c).alignment = align_center
        
    task_start_row = 16
    n_tasks = len(s_info["tasks"])
    
    for t_idx, t in enumerate(s_info["tasks"]):
        r = task_start_row + t_idx
        comp, name, member, est_hrs, act_hrs, s_day, e_day = t
        
        ws_est.merge_cells(f"B{r}:C{r}")
        ws_est.cell(r, 2).value = f"[{comp}] {name}"
        ws_est.cell(r, 2).font = font_reg
        ws_est.cell(r, 2).alignment = align_left
        
        ws_est.cell(r, 4).value = member
        ws_est.cell(r, 4).font = font_reg
        ws_est.cell(r, 4).alignment = align_center
        
        ws_est.cell(r, 5).value = est_hrs
        ws_est.cell(r, 5).font = font_reg
        ws_est.cell(r, 5).alignment = align_center
        
        span = max(1, e_day - s_day + 1)
        burn_rate = est_hrs / span
        
        for d in range(1, days_cnt + 1):
            c = 5 + d
            if d < s_day:
                rem = est_hrs
            elif s_day <= d <= e_day:
                rem = max(0, round(est_hrs - burn_rate * (d - s_day + 1)))
            else:
                rem = 0
                
            ws_est.cell(r, c).value = rem
            ws_est.cell(r, c).font = font_reg
            ws_est.cell(r, c).alignment = align_center
            if rem > 0:
                ws_est.cell(r, c).fill = fill_yellow
                
    total_est_row = task_start_row + n_tasks
    ws_est.cell(total_est_row, 4).value = "TOTAL"
    ws_est.cell(total_est_row, 4).font = font_bold
    ws_est.cell(total_est_row, 4).alignment = align_center
    ws_est.cell(total_est_row, 5).value = total_est
    ws_est.cell(total_est_row, 5).font = font_bold
    ws_est.cell(total_est_row, 5).alignment = align_center
    
    est_curve = []
    for d in range(1, days_cnt + 1):
        c = 5 + d
        d_val = sum(ws_est.cell(r, c).value or 0 for r in range(task_start_row, total_est_row))
        ws_est.cell(total_est_row, c).value = d_val
        ws_est.cell(total_est_row, c).font = font_bold
        ws_est.cell(total_est_row, c).alignment = align_center
        ws_est.cell(total_est_row, c).fill = fill_gray_total
        est_curve.append(d_val)
        
    # -------------------------------------------------------------
    # 2. SHEET: ACTUAL
    # -------------------------------------------------------------
    ws_act = wb["Actual"]
    
    ws_act["C1"].value = "SmartStudy AI (SS-APLA) – AI-Powered Learning Assistant Based on Course Materials"
    ws_act["C2"].value = s_info["module"]
    ws_act["C3"].value = "C1SE.60"
    ws_act["C4"].value = start_dt.strftime("%d/%m/%Y")
    ws_act["C5"].value = end_dt.strftime("%d/%m/%Y")
    
    # In Actual of template, unmerge A13:C13 and J12:K12 if present so row 13 is free for 5th member
    act_merges = [str(m) for m in ws_act.merged_cells.ranges]
    if "A13:C13" in act_merges:
        ws_act.unmerge_cells("A13:C13")
    if "J12:K12" in act_merges:
        ws_act.unmerge_cells("J12:K12")
    if "B8:C8" not in act_merges:
        ws_act.merge_cells("B8:C8")
    
    total_act = sum(m[3] for m in s_info["members"])
    for idx, m in enumerate(s_info["members"]):
        r = 9 + idx
        ws_act.cell(r, 1).value = idx + 1
        ws_act.cell(r, 2).value = m[0]
        ws_act.cell(r, 3).value = m[1]
        ws_act.cell(r, 4).value = m[2]
        ws_act.cell(r, 5).value = m[3]
        ws_act.cell(r, 8).value = "On Time"
        
    ws_act.merge_cells("A14:C14")
    ws_act["A14"].value = "Total"
    ws_act["D14"].value = total_est
    ws_act["E14"].value = total_act
    for c in range(6, 35):
        cell14 = ws_act.cell(14, c)
        if isinstance(cell14, Cell):
            cell14.value = None
            cell14.fill = PatternFill(fill_type=None)
        cell15 = ws_act.cell(15, c)
        if isinstance(cell15, Cell):
            cell15.value = None
            cell15.fill = PatternFill(fill_type=None)
    
    # Unmerge rows >= 15 in Actual
    for m in [m for m in list(ws_act.merged_cells.ranges) if m.min_row >= 15]:
        ws_act.unmerge_cells(str(m))
        
    for r in range(15, 75):
        for c in range(1, 35):
            cell = ws_act.cell(r, c)
            if isinstance(cell, Cell):
                cell.value = None
                cell.fill = PatternFill(fill_type=None)
                
    ws_act["A15"].value = f"SPRINT {s_num} REPORT"
    ws_act["B15"].value = "Component"
    ws_act["C15"].value = "Task Name"
    ws_act["D15"].value = "Responsible Member"
    ws_act["E15"].value = "Actual"
    
    for d_idx, dt in enumerate(dates):
        c = 6 + d_idx
        ws_act.cell(15, c).value = datetime.datetime(dt.year, dt.month, dt.day)
        ws_act.cell(15, c).number_format = "[$-409]d\\-mmm\\-yy"
        ws_act.cell(15, c).font = font_bold
        ws_act.cell(15, c).alignment = align_center
        
    task_start_row_act = 16
    for t_idx, t in enumerate(s_info["tasks"]):
        r = task_start_row_act + t_idx
        comp, name, member, est_hrs, act_hrs, s_day, e_day = t
        
        ws_act.merge_cells(f"B{r}:C{r}")
        ws_act.cell(r, 2).value = f"[{comp}] {name}"
        ws_act.cell(r, 2).font = font_reg
        ws_act.cell(r, 2).alignment = align_left
        
        ws_act.cell(r, 4).value = member
        ws_act.cell(r, 4).font = font_reg
        ws_act.cell(r, 4).alignment = align_center
        
        ws_act.cell(r, 5).value = act_hrs
        ws_act.cell(r, 5).font = font_reg
        ws_act.cell(r, 5).alignment = align_center
        
        span = max(1, e_day - s_day + 1)
        burn_rate = act_hrs / span
        
        for d in range(1, days_cnt + 1):
            c = 5 + d
            if d < s_day:
                rem = act_hrs
            elif s_day <= d <= e_day:
                rem = max(0, round(act_hrs - burn_rate * (d - s_day + 1)))
            else:
                rem = 0
                
            ws_act.cell(r, c).value = rem
            ws_act.cell(r, c).font = font_reg
            ws_act.cell(r, c).alignment = align_center
            if rem > 0:
                ws_act.cell(r, c).fill = fill_yellow
                
    total_act_row = task_start_row_act + n_tasks
    ws_act.cell(total_act_row, 4).value = "TOTAL"
    ws_act.cell(total_act_row, 4).font = font_bold
    ws_act.cell(total_act_row, 4).alignment = align_center
    ws_act.cell(total_act_row, 5).value = total_act
    ws_act.cell(total_act_row, 5).font = font_bold
    ws_act.cell(total_act_row, 5).alignment = align_center
    
    act_curve = []
    for d in range(1, days_cnt + 1):
        c = 5 + d
        d_val = sum(ws_act.cell(r, c).value or 0 for r in range(task_start_row_act, total_act_row))
        ws_act.cell(total_act_row, c).value = d_val
        ws_act.cell(total_act_row, c).font = font_bold
        ws_act.cell(total_act_row, c).alignment = align_center
        ws_act.cell(total_act_row, c).fill = fill_gray_total
        act_curve.append(d_val)
        
    # -------------------------------------------------------------
    # 3. SHEET: CHART
    # -------------------------------------------------------------
    ws_chart = wb["Chart"]
    ws_chart["A1"].value = f"Burn down chart Sprint {s_num}"
    
    for r in range(4, 45):
        for c in range(1, 10):
            cell = ws_chart.cell(r, c)
            if isinstance(cell, Cell):
                cell.value = None
                
    ws_chart["A3"].value = "Estimate"
    ws_chart["B3"].value = "Actual"
    ws_chart["C3"].value = "Date"
    
    for d in range(days_cnt):
        r = 4 + d
        ws_chart.cell(r, 1).value = est_curve[d]
        ws_chart.cell(r, 2).value = act_curve[d]
        dt = dates[d]
        ws_chart.cell(r, 3).value = datetime.datetime(dt.year, dt.month, dt.day)
        ws_chart.cell(r, 3).number_format = "d-mmm-yy"
        
    # Re-create LineChart to guarantee 100% chart accuracy
    ws_chart._charts = []
    chart = LineChart()
    chart.title = f"Burn down chart Sprint {s_num}"
    chart.width = 18
    chart.height = 10
    chart.style = 13
    chart.y_axis.title = "Remaining Hours"
    chart.x_axis.title = "Date"
    
    end_chart_row = 3 + days_cnt
    data_ref = Reference(ws_chart, min_col=1, max_col=2, min_row=3, max_row=end_chart_row)
    cats_ref = Reference(ws_chart, min_col=3, min_row=4, max_row=end_chart_row)
    
    chart.add_data(data_ref, titles_from_data=True)
    chart.set_categories(cats_ref)
    
    for s in chart.series:
        s.marker.symbol = 'circle'
        s.marker.size = 5
        s.smooth = False
        
    ws_chart.add_chart(chart, "E4")
    
    # Save files
    out_name = f"C1SE.60-Sprint{s_num}_Ver1.0.xlsx"
    out_p1 = os.path.join(r"D:\Mon_Hoc_O_Truong\Capstone 1", out_name)
    out_p2 = os.path.join(r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy", out_name)
    wb.save(out_p1)
    wb.save(out_p2)
    print(f"Generated {out_name} successfully at {out_p1} and {out_p2}!")


if __name__ == "__main__":
    for s_num in [2, 3, 4, 5]:
        build_sprint_report(s_num, SPRINT_DEFINITIONS[s_num])
