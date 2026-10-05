import openpyxl
import datetime

file_path = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\C1SE.60_SmartStudy_Product_and_Sprint_Backlog.xlsx"
wb = openpyxl.load_workbook(file_path)

# 1. Update Main Sheet
main = wb['Main']
# Sprint 4 is row 26
main.cell(26, 12).value = "Complete"
main.cell(26, 14).value = 198
# Sprint 5 is row 27
main.cell(27, 12).value = "Complete"
main.cell(27, 14).value = 200
# Sprint 6 is row 28
main.cell(28, 12).value = "Complete"
main.cell(28, 14).value = 196

# 2. Update Product Backlog
pb = wb['Product Backlog']
# PB03 (row 10)
pb.cell(10, 10).value = "Completed"
pb.cell(10, 15).value = 58
pb.cell(10, 17).value = "Completed"

# PB04 (row 11)
pb.cell(11, 10).value = "Completed"
pb.cell(11, 15).value = 48
pb.cell(11, 17).value = "Completed"

# PB05 (row 12)
pb.cell(12, 10).value = "Completed"
pb.cell(12, 15).value = 64
pb.cell(12, 17).value = "Completed"

# PB10 (row 17)
pb.cell(17, 10).value = "Completed"
pb.cell(17, 15).value = 68
pb.cell(17, 17).value = "Completed"

# PB16 (row 23)
pb.cell(23, 10).value = "Completed"
pb.cell(23, 15).value = 48
pb.cell(23, 17).value = "Completed"

# PB17 (row 24)
pb.cell(24, 10).value = "Completed"
pb.cell(24, 15).value = 66
pb.cell(24, 17).value = "Completed"

# PB18 (row 25)
pb.cell(25, 10).value = "Completed"
pb.cell(25, 15).value = 58
pb.cell(25, 17).value = "Completed"

# PB20 (row 27)
pb.cell(27, 10).value = "Completed"
pb.cell(27, 15).value = 52
pb.cell(27, 17).value = "Completed"

# 3. Add Sprint 4 Backlog
if "Sprint 4 Backlog" not in wb.sheetnames:
    s3 = wb['Sprint 3 Backlog']
    s4 = wb.copy_worksheet(s3)
    s4.title = "Sprint 4 Backlog"
    idx = wb.sheetnames.index("Impediment")
    wb._sheets.insert(idx, wb._sheets.pop(wb._sheets.index(s4)))
else:
    s4 = wb['Sprint 4 Backlog']

# Clear tasks rows 8 to 36
for r in range(8, 37):
    for c in range(2, 27):
        s4.cell(r, c).value = None

sprint4_tasks = [
    ("4.1", "PB03", "Mở rộng Database Schema PostgreSQL cho Course, Enrollment, Document", "Nghia", "Done", 14, 14, [0,4,4,4,2,0,0,0,0,0,0,0,0,0,0]),
    ("4.2", "PB03", "Phát triển REST API Quản lý Môn học (CRUD Course, sinh mã tham gia)", "Nghia", "Done", 22, 22, [0,0,4,4,4,6,4,0,0,0,0,0,0,0,0]),
    ("4.3", "PB04", "Phát triển REST API Tham gia Môn học (Join course by code, enrollments)", "Nghia", "Done", 16, 16, [0,0,0,4,4,4,4,0,0,0,0,0,0,0,0]),
    ("4.4", "PB03", "Thiết kế UI Course Dashboard (Thẻ môn học, Modal tạo môn, Bộ lọc)", "Trinh", "Done", 20, 20, [4,4,4,4,4,0,0,0,0,0,0,0,0,0,0]),
    ("4.5", "PB03", "Lập trình Giao diện Quản lý Chi tiết Môn học cho Giảng viên", "Nguyet", "Done", 18, 18, [0,0,4,4,4,6,0,0,0,0,0,0,0,0,0]),
    ("4.6", "PB04", "Lập trình Giao diện Khóa học & Modal nhập mã tham gia cho Sinh viên", "Thu", "Done", 16, 16, [0,0,0,4,4,4,4,0,0,0,0,0,0,0,0]),
    ("4.7", "PB05", "Xây dựng REST API Upload file PDF tài liệu môn học (Max 25MB, MIME guard)", "Tam", "Done", 20, 20, [0,0,0,0,4,6,6,4,0,0,0,0,0,0,0]),
    ("4.8", "PB05", "Tích hợp Ingestion Pipeline tự động (Extract, Chunk, Vectorize)", "Tam", "Done", 24, 24, [0,0,0,0,0,6,6,6,6,0,0,0,0,0,0]),
    ("4.9", "PB05", "Lập trình Giao diện Quản lý Tài liệu & Tiến độ Ingestion", "Trinh", "Done", 18, 18, [0,0,0,0,0,0,4,6,4,4,0,0,0,0,0]),
    ("4.10", "PB04", "Tích hợp Trình xem tài liệu PDF (PDF Viewer) & tải tài liệu", "Thu", "Done", 14, 14, [0,0,0,0,0,0,0,4,4,4,2,0,0,0,0]),
    ("4.11", "PB05", "Viết Test Cases & Kiểm thử chức năng Quản lý Môn học & Ingestion (Pytest)", "Nguyet", "Done", 18, 18, [0,0,0,0,0,0,0,0,4,6,4,4,0,0,0])
]

for idx, task in enumerate(sprint4_tasks):
    r = 8 + idx
    s4.cell(r, 2, task[0])
    s4.cell(r, 3, task[1])
    s4.cell(r, 4, task[2])
    s4.cell(r, 5, task[3])
    s4.cell(r, 6, task[4])
    s4.cell(r, 7, task[5])
    s4.cell(r, 8, f"=SUM(L{r}:Z{r})")
    s4.cell(r, 9, f"=G{r}-H{r}")
    s4.cell(r, 10, task[6])
    s4.cell(r, 11, f"=SUM(J{r}-G{r})")
    for d_idx, hrs in enumerate(task[7]):
        if hrs > 0:
            s4.cell(r, 12 + d_idx, hrs)

# 4. Update Retrospective for Sprint 4
retro = wb['Retrospective']
r = 13
retro.cell(r, 2, 4)
retro.cell(r, 3, 5)
retro.cell(r, 4, datetime.date(2026, 10, 19))
retro.cell(r, 5, "Tam")
retro.cell(r, 6, "Kết hợp kiểm thử Recall@K và Citation Accuracy ngay sau khi Ingestion tài liệu thành công")
retro.cell(r, 7, "Toàn bộ pipeline bóc tách PDF, chunking và sinh vector ChromaDB chạy mượt mà 100%")
retro.cell(r, 8, "Cần lưu ý xử lý non-breaking space (\\xa0) khi parse PDF tiếng Việt")
retro.cell(r, 9, "Sprint 4 hoàn thành 100% mục tiêu, pipeline Ingestion và phân quyền môn học vận hành ổn định.")

wb.save(file_path)
print("Updated Excel file with Sprint 4 successfully!")
