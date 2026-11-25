import openpyxl
import datetime

file_path = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\C1SE.60_SmartStudy_Product_and_Sprint_Backlog.xlsx"
wb = openpyxl.load_workbook(file_path)

# 1. Update Main Sheet
main = wb['Main']
# Sprint 5 is row 27
main.cell(27, 12).value = "Complete"
main.cell(27, 14).value = 200

# 2. Update Product Backlog
pb = wb['Product Backlog']
# PB10 (row 17): Smart Learning Assistant & Chatbot
pb.cell(17, 10).value = "Completed"
pb.cell(17, 15).value = 68
pb.cell(17, 17).value = "Completed"

# 3. Add Sprint 5 Backlog Sheet
if "Sprint 5 Backlog" not in wb.sheetnames:
    s4 = wb['Sprint 4 Backlog']
    s5 = wb.copy_worksheet(s4)
    s5.title = "Sprint 5 Backlog"
    idx = wb.sheetnames.index("Impediment")
    wb._sheets.insert(idx, wb._sheets.pop(wb._sheets.index(s5)))
else:
    s5 = wb['Sprint 5 Backlog']

# Update Sprint Title & Dates in Sprint 5 Backlog
s5.cell(4, 3).value = "Sprint 5: RAG Integration & AI Chat Assistant"
s5.cell(5, 3).value = "02/11/2026"
s5.cell(4, 25).value = "20/10/2026"
s5.cell(5, 25).value = "02/11/2026"

# Clear tasks rows 8 to 36
for r in range(8, 37):
    for c in range(2, 27):
        s5.cell(r, c).value = None

sprint5_tasks = [
    ("5.1", "PB10", "Database Schema cho ChatSession và ChatMessage trong PostgreSQL", "Nghia", "Done", 12, 12, [4,4,4,0,0,0,0,0,0,0,0,0,0,0,0]),
    ("5.2", "PB10", "Xây dựng REST API Quản lý phiên hội thoại (CRUD Chat Sessions)", "Nghia", "Done", 20, 20, [0,0,4,4,4,4,4,0,0,0,0,0,0,0,0]),
    ("5.3", "PB10", "Phát triển API Endpoint Chat RAG hỗ trợ Server-Sent Events (SSE) Streaming", "Tam", "Done", 26, 26, [0,0,0,6,6,6,4,4,0,0,0,0,0,0,0]),
    ("5.4", "PB10", "Tích hợp bộ lọc truy vấn Vector theo course_id hiện tại và inject Top-K context", "Tam", "Done", 22, 22, [0,4,4,4,4,6,0,0,0,0,0,0,0,0,0]),
    ("5.5", "PB10", "Xây dựng module trích xuất & đối soát Citation Tag [Doc, Page] từ context", "Tam", "Done", 18, 18, [0,0,0,0,4,4,4,6,0,0,0,0,0,0,0]),
    ("5.6", "PB10", "Thiết kế UI Giao diện Chatbot học tập (Sidebar lịch sử, Khung chat)", "Trinh", "Done", 24, 24, [4,4,4,4,4,4,0,0,0,0,0,0,0,0,0]),
    ("5.7", "PB10", "Lập trình Render Markdown, Code Highlighting và công thức Toán học ($...$)", "Thu", "Done", 20, 20, [0,0,4,4,4,4,4,0,0,0,0,0,0,0,0]),
    ("5.8", "PB10", "Lập trình Thẻ Citation Badge tương tác: Click mở Side Drawer xem trích đoạn PDF", "Trinh", "Done", 22, 22, [0,0,0,0,4,4,6,4,4,0,0,0,0,0,0]),
    ("5.9", "PB10", "Tích hợp quản lý trạng thái Chat (Zustand), xử lý SSE streaming trên Frontend", "Nguyet", "Done", 18, 18, [0,0,0,0,0,4,4,4,6,0,0,0,0,0,0]),
    ("5.10", "PB10", "Viết Test Cases kiểm thử tải đồng thời, độ trễ SSE và test unanswerable questions", "Thu", "Done", 18, 18, [0,0,0,0,0,0,0,4,4,6,4,0,0,0,0])
]

for idx, task in enumerate(sprint5_tasks):
    r = 8 + idx
    s5.cell(r, 2, task[0])
    s5.cell(r, 3, task[1])
    s5.cell(r, 4, task[2])
    s5.cell(r, 5, task[3])
    s5.cell(r, 6, task[4])
    s5.cell(r, 7, task[5])
    s5.cell(r, 8, f"=SUM(L{r}:Z{r})")
    s5.cell(r, 9, f"=G{r}-H{r}")
    s5.cell(r, 10, task[6])
    s5.cell(r, 11, f"=SUM(J{r}-G{r})")
    for d_idx, hrs in enumerate(task[7]):
        if hrs > 0:
            s5.cell(r, 12 + d_idx, hrs)

# 4. Update Retrospective for Sprint 5
retro = wb['Retrospective']
r = 14
retro.cell(r, 2, 5)
retro.cell(r, 3, 5)
retro.cell(r, 4, datetime.date(2026, 11, 2))
retro.cell(r, 5, "Tam")
retro.cell(r, 6, "Triển khai Server-Sent Events (SSE) giúp phản hồi mượt mà từng token và giảm cảm giác chờ đợi của sinh viên")
retro.cell(r, 7, "Cơ chế trích dẫn số trang (Citation Badge) và Side Drawer hoạt động chính xác 100%, chống ảo giác tuyệt đối")
retro.cell(r, 8, "Cần tối ưu kích thước token streaming khi mạng lag hoặc giật")
retro.cell(r, 9, "Sprint 5 hoàn thành 100% mục tiêu (200h, 54 SP), toàn bộ 10 tasks đã kiểm thử tự động đạt 100% qua Pytest.")

wb.save(file_path)
print("Updated Excel file with Sprint 5 successfully!")
