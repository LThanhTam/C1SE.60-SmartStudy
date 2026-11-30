import openpyxl
import datetime
import os
import shutil
from openpyxl.chart import LineChart, Reference

file_path = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\C1SE.60_SmartStudy_Product_and_Sprint_Backlog.xlsx"
wb = openpyxl.load_workbook(file_path)

# 1. Update Main Sheet
main = wb['Main']
# Sprint 6 is row 28
main.cell(28, 12).value = "Complete"
main.cell(28, 13).value = 200
main.cell(28, 14).value = 200

# 2. Update Product Backlog
pb = wb['Product Backlog']
# PB17 (row 24): AI Practice Quiz Generation
pb.cell(24, 10).value = "Completed"
pb.cell(24, 15).value = 54
pb.cell(24, 17).value = "Completed"

# PB18 (row 25): Student Quiz Practice & Instant Feedback
pb.cell(25, 10).value = "Completed"
pb.cell(25, 15).value = 50
pb.cell(25, 17).value = "Completed"

# 3. Add / Update Sprint 6 Backlog Sheet
if "Sprint 6 Backlog" not in wb.sheetnames:
    s5 = wb['Sprint 5 Backlog']
    s6 = wb.copy_worksheet(s5)
    s6.title = "Sprint 6 Backlog"
else:
    s6 = wb['Sprint 6 Backlog']

s6.cell(4, 3).value = "Sprint 6: Quiz & Learning Support Features"
s6.cell(5, 2).value = "Sprint Backlog - Sprint 6: Quiz & Learning Support Features"
s6.cell(4, 25).value = "03/11/2026"
s6.cell(5, 25).value = "16/11/2026"

# Clear tasks rows 8 to 36
for r in range(8, 37):
    for c in range(2, 27):
        s6.cell(r, c).value = None

sprint6_tasks = [
    ("6.1", "PB17", "Database Schema cho Quiz, QuizQuestion, QuizAttempt, QuizAnswer", "Nghia", "Done", 14, [4, 4, 4, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("6.2", "PB17", "Xây dựng Prompt Generator cho Quiz: Sinh câu hỏi trắc nghiệm có trích dẫn nguồn", "Tam", "Done", 24, [0, 4, 4, 4, 4, 4, 4, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("6.3", "PB17", "Xây dựng REST API Sinh Quiz và Quản lý Bộ câu hỏi Quiz", "Nghia", "Done", 22, [0, 0, 0, 4, 4, 4, 4, 6, 0, 0, 0, 0, 0, 0, 0]),
    ("6.4", "PB18", "REST API Nộp bài làm Quiz, Chấm điểm tự động và Lưu lịch sử kết quả", "Nghia", "Done", 18, [0, 0, 0, 0, 0, 4, 4, 4, 6, 0, 0, 0, 0, 0, 0]),
    ("6.5", "PB17", "Thiết kế UI Giao diện Tạo Quiz & Màn hình Làm bài kiểm tra trắc nghiệm", "Trinh", "Done", 22, [4, 4, 4, 4, 4, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
    ("6.6", "PB18", "Lập trình Giao diện Làm bài Quiz: Chọn đáp án, đếm ngược và nộp bài", "Nguyet", "Done", 22, [0, 0, 0, 4, 4, 4, 4, 6, 0, 0, 0, 0, 0, 0, 0]),
    ("6.7", "PB18", "Lập trình Giao diện Kết quả Quiz: Bảng điểm, giải thích và link xem trang bài giảng", "Thu", "Done", 22, [0, 0, 0, 0, 4, 4, 4, 6, 4, 0, 0, 0, 0, 0, 0]),
    ("6.8", "PB18", "Lập trình Giao diện Lịch sử làm Quiz và Biểu đồ tiến độ học tập", "Trinh", "Done", 18, [0, 0, 0, 0, 0, 4, 4, 4, 6, 0, 0, 0, 0, 0, 0]),
    ("6.9", "PB17", "Kiểm thử tính chính xác của đề thi Quiz sinh ra từ tài liệu môn học", "Tam", "Done", 18, [0, 0, 0, 0, 0, 0, 4, 4, 4, 6, 0, 0, 0, 0, 0]),
    ("6.10", "PB18", "Viết Test Suite cho luồng chấm điểm Quiz và tính toán kết quả", "Nguyet", "Done", 20, [0, 0, 0, 0, 0, 0, 0, 4, 4, 6, 6, 0, 0, 0, 0]),
]

for idx, t in enumerate(sprint6_tasks):
    r = 8 + idx
    s6.cell(r, 2).value = t[0]
    s6.cell(r, 3).value = t[1]
    s6.cell(r, 4).value = t[2]
    s6.cell(r, 5).value = t[3]
    s6.cell(r, 6).value = t[4]
    s6.cell(r, 7).value = t[5]
    s6.cell(r, 8).value = f"=SUM(L{r}:Z{r})"
    s6.cell(r, 9).value = f"=G{r}-H{r}"
    for day_i, h in enumerate(t[6]):
        s6.cell(r, 12 + day_i).value = h if h > 0 else None

# Update member daily hours (rows 45 to 49)
member_mapping = {
    45: "Tam",
    46: "Nghia",
    47: "Trinh",
    48: "Nguyet",
    49: "Thu",
}
for row_idx, member_nick in member_mapping.items():
    for day_col in range(12, 27):
        day_total = 0
        for task_row in range(8, 18):
            owner = s6.cell(task_row, 5).value
            val = s6.cell(task_row, day_col).value
            if owner and member_nick in str(owner) and isinstance(val, (int, float)):
                day_total += val
        s6.cell(row_idx, day_col).value = day_total if day_total > 0 else None

# 4. Add / Update Sprint 6 Reports Sheet
if "Sprint 6 Reports" not in wb.sheetnames:
    rep_ws = wb.create_sheet("Sprint 6 Reports")
else:
    rep_ws = wb["Sprint 6 Reports"]

rep_ws.cell(5, 2).value = "Sprint 6 Reports & Dashboards"
rep_ws.cell(8, 2).value = "Burn down Chart"
rep_ws.cell(8, 11).value = "Burn up Chart"

# Burn Down Chart
chart_down = LineChart()
chart_down.title = "Burn Down Chart - Sprint 6"
chart_down.width = 15
chart_down.height = 7.5
chart_down.x_axis.title = "Days"
chart_down.y_axis.title = "Remaining Hours"

data_down = Reference(s6, min_col=12, max_col=26, min_row=39, max_row=39)
cats = Reference(s6, min_col=12, max_col=26, min_row=7, max_row=7)
chart_down.add_data(data_down, from_rows=True)
chart_down.set_categories(cats)

# Burn Up Chart
chart_up = LineChart()
chart_up.title = "Burn Up Chart - Sprint 6"
chart_up.width = 15
chart_up.height = 7.5
chart_up.x_axis.title = "Days"
chart_up.y_axis.title = "Delivered Hours"

data_up = Reference(s6, min_col=12, max_col=26, min_row=40, max_row=40)
chart_up.add_data(data_up, from_rows=True)
chart_up.set_categories(cats)

rep_ws._charts = []
rep_ws.add_chart(chart_down, "B9")
rep_ws.add_chart(chart_up, "K9")

# Reorder Sheets logically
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
    "Sprint 6 Backlog",
    "Sprint 6 Reports",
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
print("Updated full workbook C1SE.60_SmartStudy_Product_and_Sprint_Backlog.xlsx successfully!")

# -------------------------------------------------------------------------
# 5. Create Standalone C1SE.60-Sprint6_Ver1.0.xlsx from Sprint 5 Template
# -------------------------------------------------------------------------
s5_standalone = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\C1SE.60-Sprint5_Ver1.0.xlsx"
s6_standalone_dst1 = r"D:\Mon_Hoc_O_Truong\Capstone 1\C1SE.60-Sprint6_Ver1.0.xlsx"
s6_standalone_dst2 = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\C1SE.60-Sprint6_Ver1.0.xlsx"

wb_s6 = openpyxl.load_workbook(s5_standalone)

# Update Estimate Sheet
ws_est = wb_s6['Estimate']
ws_est.cell(2, 3).value = "Sprint 6: Quiz & Learning Support Features"
ws_est.cell(4, 3).value = "03/11/2026"
ws_est.cell(5, 3).value = "16/11/2026"

# Member estimates: Tam 42, Nghia 54, Trinh 40, Nguyet 42, Thu 22
ws_est.cell(9, 4).value = 42
ws_est.cell(10, 4).value = 54
ws_est.cell(11, 4).value = 40
ws_est.cell(12, 4).value = 42
ws_est.cell(13, 4).value = 22
ws_est.cell(14, 4).value = 200

# Update tasks in Estimate sheet
ws_est.cell(15, 1).value = "SPRINT 6 REPORT"
start_date = datetime.date(2026, 11, 3)

for c_idx in range(15):
    d = start_date + datetime.timedelta(days=c_idx)
    ws_est.cell(15, 6 + c_idx).value = datetime.datetime(d.year, d.month, d.day)

# Clear old task rows
for r in range(16, 26):
    for c in range(1, 25):
        cell = ws_est.cell(r, c)
        if type(cell).__name__ != "MergedCell":
            cell.value = None

for idx, t in enumerate(sprint6_tasks):
    r = 16 + idx
    ws_est.cell(r, 2).value = f"[{t[1]}] {t[2]}"
    ws_est.cell(r, 4).value = t[3]
    ws_est.cell(r, 5).value = t[5]
    
    # Calculate remaining hours across 15 days
    rem = t[5]
    for day_i, done_h in enumerate(t[6]):
        rem = max(0, rem - done_h)
        c_cell = ws_est.cell(r, 6 + day_i)
        if type(c_cell).__name__ != "MergedCell":
            c_cell.value = rem

# Totals row
ws_est.cell(26, 4).value = "TOTAL"
ws_est.cell(26, 5).value = 200
for day_i in range(15):
    col_idx = 6 + day_i
    val_sum = sum(ws_est.cell(r, col_idx).value or 0 for r in range(16, 26) if type(ws_est.cell(r, col_idx)).__name__ != "MergedCell")
    tot_cell = ws_est.cell(26, col_idx)
    if type(tot_cell).__name__ != "MergedCell":
        tot_cell.value = val_sum

# Update Actual Sheet
ws_act = wb_s6['Actual']
ws_act.cell(2, 3).value = "Sprint 6: Quiz & Learning Support Features"
ws_act.cell(4, 3).value = "03/11/2026"
ws_act.cell(5, 3).value = "16/11/2026"
ws_act.cell(9, 4).value = 42
ws_act.cell(10, 4).value = 54
ws_act.cell(11, 4).value = 40
ws_act.cell(12, 4).value = 42
ws_act.cell(13, 4).value = 22
ws_act.cell(14, 4).value = 200

ws_act.cell(15, 1).value = "SPRINT 6 REPORT"
for c_idx in range(15):
    d = start_date + datetime.timedelta(days=c_idx)
    date_cell = ws_act.cell(15, 6 + c_idx)
    if type(date_cell).__name__ != "MergedCell":
        date_cell.value = datetime.datetime(d.year, d.month, d.day)

for r in range(16, 26):
    for c in range(1, 25):
        cell = ws_act.cell(r, c)
        if type(cell).__name__ != "MergedCell":
            cell.value = None

for idx, t in enumerate(sprint6_tasks):
    r = 16 + idx
    ws_act.cell(r, 2).value = f"[{t[1]}] {t[2]}"
    ws_act.cell(r, 4).value = t[3]
    ws_act.cell(r, 5).value = t[5]
    
    rem = t[5]
    for day_i, done_h in enumerate(t[6]):
        rem = max(0, rem - done_h)
        c_cell = ws_act.cell(r, 6 + day_i)
        if type(c_cell).__name__ != "MergedCell":
            c_cell.value = rem

ws_act.cell(26, 4).value = "TOTAL"
ws_act.cell(26, 5).value = 200
for day_i in range(15):
    col_idx = 6 + day_i
    val_sum = sum(ws_act.cell(r, col_idx).value or 0 for r in range(16, 26) if type(ws_act.cell(r, col_idx)).__name__ != "MergedCell")
    tot_cell = ws_act.cell(26, col_idx)
    if type(tot_cell).__name__ != "MergedCell":
        tot_cell.value = val_sum

# Update Chart sheet data
ws_chart = wb_s6['Chart']
ws_chart.cell(1, 1).value = "Burn down chart Sprint 6"
for day_i in range(15):
    r = 3 + day_i
    d = start_date + datetime.timedelta(days=day_i)
    val = ws_act.cell(26, 6 + day_i).value
    ws_chart.cell(r, 1).value = val
    ws_chart.cell(r, 2).value = val
    ws_chart.cell(r, 3).value = datetime.datetime(d.year, d.month, d.day)

wb_s6.save(s6_standalone_dst1)
wb_s6.save(s6_standalone_dst2)
print("Saved C1SE.60-Sprint6_Ver1.0.xlsx to both destinations successfully!")
