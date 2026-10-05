import csv

# Đọc file tasks cũ và tái cấu trúc theo đúng chuẩn trường mặc định của Jira:
# 1. Đổi 'Component' -> 'Component/s'
# 2. Đổi 'Estimate Hours' -> 'Original estimate' (thêm hậu tố 'h', vd: '20h')
# 3. Gộp 'Acceptance Criteria' vào thẳng 'Description' (có format markdown/bullet đẹp mắt)
#    để không bị lỗi thiếu Custom Field trên Jira.
# 4. Giữ lại Issue Type, Summary, Priority, Assignee, Sprint, Story Points.

input_csv = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\Jira_Tasks_Sprint3_to_8.csv"
output_csv = r"D:\Mon_Hoc_O_Truong\Capstone 1\SmartStudy\Jira_Tasks_Sprint3_to_8_Jira_Standard.csv"

rows_out = []
with open(input_csv, mode="r", encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for r in reader:
        # Gộp description và acceptance criteria
        desc_combined = (
            f"{r['Description']}\n\n"
            f"*Parent Story/Epic:* {r['Parent Epic']}\n\n"
            f"*Acceptance Criteria:*\n{r['Acceptance Criteria']}"
        )
        
        # Format estimate chuẩn Jira (vd: 20h)
        est = f"{r['Estimate Hours']}h"
        
        rows_out.append({
            "Issue Type": r["Issue Type"],
            "Summary": r["Summary"],
            "Description": desc_combined,
            "Component/s": r["Component"],
            "Assignee": r["Assignee"],
            "Priority": r["Priority"],
            "Original estimate": est,
            "Story Points": r["Story Points"],
            "Sprint": r["Sprint"]
        })

fieldnames = [
    "Issue Type", "Summary", "Description", "Component/s",
    "Assignee", "Priority", "Original estimate", "Story Points", "Sprint"
]

with open(output_csv, mode="w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows_out:
        writer.writerow(row)

print("Exported standard CSV:", output_csv)
