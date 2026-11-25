import openpyxl
import datetime
from openpyxl.chart import LineChart, Reference

file_path = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\C1SE.60_SmartStudy_Product_and_Sprint_Backlog.xlsx"
wb = openpyxl.load_workbook(file_path)

# -------------------------------------------------------------
# 1. Update Sprint Backlog Headers, Dates & Member Daily Hours
# -------------------------------------------------------------
sprint_configs = {
    "Sprint 1 Backlog": {
        "title": "Sprint 1: RAG Pilot - Core Feasibility",
        "start": "25/08/2026",
        "end": "07/09/2026",
    },
    "Sprint 2 Backlog": {
        "title": "Sprint 2: RAG Retrieval, Citation & Evaluation Subsystem",
        "start": "08/09/2026",
        "end": "21/09/2026",
    },
    "Sprint 3 Backlog": {
        "title": "Sprint 3: Core System Architecture & Authentication RBAC",
        "start": "22/09/2026",
        "end": "05/10/2026",
    },
    "Sprint 4 Backlog": {
        "title": "Sprint 4: Course & Document Management & Automated Ingestion",
        "start": "06/10/2026",
        "end": "19/10/2026",
    },
    "Sprint 5 Backlog": {
        "title": "Sprint 5: RAG Integration & AI Chat Assistant",
        "start": "20/10/2026",
        "end": "02/11/2026",
    },
}

member_mapping = {
    45: "Tam",
    46: "Nghia",
    47: "Trinh",
    48: "Nguyet",
    49: "Thu",
}

for sname, cfg in sprint_configs.items():
    if sname in wb.sheetnames:
        ws = wb[sname]
        ws.cell(5, 2).value = f"Sprint Backlog - {cfg['title']}"

        # Calculate and write Member daily worked hours (Rows 45-49, Cols 12-26)
        for row_idx, member_nick in member_mapping.items():
            for day_col in range(12, 27):
                day_total = 0
                for task_row in range(8, 37):
                    owner = ws.cell(task_row, 5).value
                    val = ws.cell(task_row, day_col).value
                    if owner and member_nick in str(owner) and isinstance(val, (int, float)):
                        day_total += val
                ws.cell(row_idx, day_col).value = day_total if day_total > 0 else None

# -------------------------------------------------------------
# 2. Add / Update Impediment Sheet (IMP04, IMP05, IMP06)
# -------------------------------------------------------------
imp = wb["Impediment"]
impediments = [
    (11, "IMP04", "Phân quyền RBAC qua JWT có thể bị lỗi khi sinh viên truy cập API admin trái phép.", "Nghia", datetime.date(2026, 9, 28), 3, "PB01", "Nghia", "Done", "Triển khai Dependency injection kiểm tra vai trò RoleChecker ở cấp độ endpoint và viết unit test Pytest xác thực 100%.", datetime.date(2026, 10, 2)),
    (12, "IMP05", "Ký tự non-breaking space (\\xa0) trong PDF tiếng Việt làm sai lệch từ khóa và giảm độ tương đồng Cosine.", "Tam", datetime.date(2026, 10, 10), 4, "PB05", "Tam", "Done", "Tích hợp thư viện unicodedata.normalize('NFKC') trong bộ lọc Text Cleaner trước khi chunking.", datetime.date(2026, 10, 14)),
    (13, "IMP06", "Độ trễ khi sinh câu trả lời RAG qua mạng gây cảm giác chờ đợi lâu cho sinh viên.", "Tam", datetime.date(2026, 10, 23), 5, "PB10", "Tam", "Done", "Chuyển đổi endpoint sang Server-Sent Events (SSE) streaming token theo thời gian thực và xây dựng fallback REST.", datetime.date(2026, 10, 28)),
]

for row_data in impediments:
    r = row_data[0]
    imp.cell(r, 2).value = row_data[1]
    imp.cell(r, 3).value = row_data[2]
    imp.cell(r, 4).value = row_data[3]
    imp.cell(r, 5).value = row_data[4]
    imp.cell(r, 6).value = row_data[5]
    imp.cell(r, 7).value = row_data[6]
    imp.cell(r, 8).value = row_data[7]
    imp.cell(r, 9).value = row_data[8]
    imp.cell(r, 10).value = row_data[9]
    imp.cell(r, 11).value = row_data[10]

# -------------------------------------------------------------
# 3. Create Sprint 2, 3, 4, 5 Reports Sheets with Charts
# -------------------------------------------------------------
reports_to_create = [
    (2, "Sprint 2 Backlog", "Sprint 2 Reports"),
    (3, "Sprint 3 Backlog", "Sprint 3 Reports"),
    (4, "Sprint 4 Backlog", "Sprint 4 Reports"),
    (5, "Sprint 5 Backlog", "Sprint 5 Reports"),
]

for s_num, backlog_name, report_name in reports_to_create:
    if report_name in wb.sheetnames:
        rep_ws = wb[report_name]
    else:
        rep_ws = wb.create_sheet(report_name)

    rep_ws.cell(5, 2).value = f"Sprint {s_num} Reports & Dashboards"
    rep_ws.cell(8, 2).value = "Burn down Chart"
    rep_ws.cell(8, 11).value = "Burn up Chart"

    # Burn Down Chart
    chart_down = LineChart()
    chart_down.title = f"Burn Down Chart - Sprint {s_num}"
    chart_down.width = 15
    chart_down.height = 7.5
    chart_down.x_axis.title = "Days"
    chart_down.y_axis.title = "Remaining Hours"

    backlog_ws = wb[backlog_name]
    data_down = Reference(backlog_ws, min_col=12, max_col=26, min_row=39, max_row=39)
    cats = Reference(backlog_ws, min_col=12, max_col=26, min_row=7, max_row=7)
    chart_down.add_data(data_down, from_rows=True)
    chart_down.set_categories(cats)

    # Burn Up Chart
    chart_up = LineChart()
    chart_up.title = f"Burn Up Chart - Sprint {s_num}"
    chart_up.width = 15
    chart_up.height = 7.5
    chart_up.x_axis.title = "Days"
    chart_up.y_axis.title = "Delivered Hours"

    data_up = Reference(backlog_ws, min_col=12, max_col=26, min_row=40, max_row=40)
    chart_up.add_data(data_up, from_rows=True)
    chart_up.set_categories(cats)

    # Clear old charts if any
    rep_ws._charts = []
    rep_ws.add_chart(chart_down, "B9")
    rep_ws.add_chart(chart_up, "K9")

# -------------------------------------------------------------
# 4. Reorder Sheets logically
# -------------------------------------------------------------
desired_order = [
    "Main",
    "Product Backlog",
    "Sprint 1 Backlog",
    "Sprint 1 Reports",
    "Sprint 2 Backlog",
    "Sprint 2 Reports",
    "Sprint 3 Backlog",
    "Sprint 3 Reports",
    "Sprint 4 Backlog",
    "Sprint 4 Reports",
    "Sprint 5 Backlog",
    "Sprint 5 Reports",
    "Impediment",
    "Retrospective",
    "References",
]

existing_names = [s for s in desired_order if s in wb.sheetnames]
for s in wb.sheetnames:
    if s not in existing_names:
        existing_names.append(s)

wb._sheets = [wb[s] for s in existing_names]

wb.save(file_path)
print("Updated full Excel workbook successfully!")
