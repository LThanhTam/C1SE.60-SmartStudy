import os
import shutil
import zipfile
from pathlib import Path

BASE_DIR = Path(r"D:\Mon_Hoc_O_Truong\Capstone 1")
REPO_DIR = BASE_DIR / "SmartStudy"
OUT_DIR = BASE_DIR / "Member_Code_Packages_Sprint6"
REPO_URL = "https://github.com/LThanhTam/C1SE.60-SmartStudy.git"

MEMBERS = [
    {
        "zip_name": "Le_Thanh_Tam_Sprint6_RAG_Core.zip",
        "full_name": "Le Thanh Tam",
        "display_name": "Lê Thanh Tâm",
        "email": "lethanhtam2k5@gmail.com",
        "role": "Leader / RAG Core & Prompt Engineering",
        "branch": "feature/sprint6-rag-core-tam",
        "tasks": "SS-602, SS-609 — Nâng cấp RAG Core Zero-Mock, Quiz Prompt Generator & Báo cáo Sprint 6",
        "commit_msg": "feat(sprint-6): upgrade RAG core pipeline (zero-mock), quiz generator, and Sprint 6 reports",
        "files": [
            ".gitignore",
            "C1SE.60-Sprint6_Ver1.0.xlsx",
            "C1SE.60_SmartStudy_Product_and_Sprint_Backlog.xlsx",
            "backend/generate_sprint_reports.py",
            "backend/update_backlog_s6.py",
            "backend/app/rag/embedder.py",
            "backend/app/rag/extractor.py",
            "backend/app/rag/generator.py",
            "backend/app/rag/prompt_builder.py",
            "backend/app/rag/quiz_generator.py",
            "backend/app/rag/retriever.py",
            "backend/app/rag/vector_store.py",
        ],
    },
    {
        "zip_name": "Le_Van_Nghia_Sprint6_Backend_Quiz_API.zip",
        "full_name": "Le Van Nghia",
        "display_name": "Lê Văn Nghĩa",
        "email": "nghia.le@duytan.edu.vn",
        "role": "Backend Developer & Database",
        "branch": "feature/sprint6-quiz-backend-nghia",
        "tasks": "SS-601, SS-603, SS-604 — Database Quiz/Attempt, REST API Sinh & Chấm điểm Quiz, CORS & Startup DB",
        "commit_msg": "feat(sprint-6): implement Quiz REST APIs, auto-grading service, CORS config, and DB seeding",
        "files": [
            "backend/app/config.py",
            "backend/app/initial_data.py",
            "backend/app/main.py",
            "backend/app/models/quiz.py",
            "backend/app/schemas/chat.py",
            "backend/app/schemas/quiz.py",
            "backend/app/api/v1/endpoints/courses.py",
            "backend/app/api/v1/endpoints/quizzes.py",
            "backend/app/services/chat_service.py",
            "backend/app/services/course_service.py",
            "backend/app/services/quiz_service.py",
        ],
    },
    {
        "zip_name": "Le_Thi_Diem_Trinh_Sprint6_Frontend_UI.zip",
        "full_name": "Le Thi Diem Trinh",
        "display_name": "Lê Thị Diễm Trinh",
        "email": "trinh.le@duytan.edu.vn",
        "role": "Frontend & UI/UX Design",
        "branch": "feature/sprint6-quiz-ui-trinh",
        "tasks": "SS-605, SS-608 — Giao diện NotebookLM 3 cột, Dark/Light Mode, Sources Panel & UI quản lý",
        "commit_msg": "feat(sprint-6): design NotebookLM UI layout, Dark/Light theme, Sources Panel, and management views",
        "files": [
            "frontend/index.html",
            "frontend/src/index.css",
            "frontend/src/main.tsx",
            "frontend/src/App.tsx",
            "frontend/src/context/ThemeContext.tsx",
            "frontend/src/components/ThemeToggle.tsx",
            "frontend/src/components/Header.tsx",
            "frontend/src/components/Sidebar.tsx",
            "frontend/src/components/LandingView.tsx",
            "frontend/src/components/SourcesPanel.tsx",
            "frontend/src/components/DocumentsView.tsx",
            "frontend/src/components/StudentsView.tsx",
            "frontend/src/components/AdminUsersView.tsx",
        ],
    },
    {
        "zip_name": "Le_Thi_Thanh_Nguyet_Sprint6_Frontend_API.zip",
        "full_name": "Le Thi Thanh Nguyet",
        "display_name": "Lê Thị Thanh Nguyệt",
        "email": "nguyet.le@duytan.edu.vn",
        "role": "Frontend & API Integration",
        "branch": "feature/sprint6-quiz-api-nguyet",
        "tasks": "SS-606 — Tích hợp API Streaming SSE, tách lỗi isError/isOutOfScope, đồng bộ Chat Session & Modals",
        "commit_msg": "feat(sprint-6): integrate real RAG/Quiz APIs, SSE streaming error handling, and interactive modals",
        "files": [
            "frontend/vite.config.ts",
            "frontend/.env.example",
            "frontend/src/services/api.ts",
            "frontend/src/components/UnifiedRAGApp.tsx",
            "frontend/src/components/NotebookWorkspace.tsx",
            "frontend/src/components/ChatView.tsx",
            "frontend/src/components/AuthModal.tsx",
            "frontend/src/components/RegisterModal.tsx",
            "frontend/src/components/EnrollModal.tsx",
            "frontend/src/components/CreateCourseModal.tsx",
        ],
    },
    {
        "zip_name": "Kieu_Minh_Thu_Sprint6_Quiz_QA.zip",
        "full_name": "Kieu Minh Thu",
        "display_name": "Kiều Minh Thư",
        "email": "thu.kieu@duytan.edu.vn",
        "role": "QA Testing, Quiz Results & Evaluation",
        "branch": "feature/sprint6-quiz-qa-thu",
        "tasks": "SS-607, SS-610 — Giao diện Kết quả Quiz, Contextual Study Studio, Citation Drawer & Test Suite Pytest",
        "commit_msg": "feat(sprint-6): implement QuizView, ContextualInspector, CitationDrawer, and Sprint 6 Pytest suite",
        "files": [
            "frontend/src/components/QuizView.tsx",
            "frontend/src/components/ContextualInspector.tsx",
            "frontend/src/components/CitationDrawer.tsx",
            "frontend/src/components/BenchmarkView.tsx",
            "backend/tests/conftest.py",
            "backend/tests/test_rag_pipeline.py",
            "backend/tests/test_sprint6_quiz.py",
        ],
    },
]


def make_bat_script(member: dict) -> str:
    return f"""@echo off
chcp 65001 >nul
title SmartStudy AI - Push Code Sprint 6 ({member["full_name"]})
echo ===================================================================
echo   SMARTSTUDY AI (C1SE.60) - DAY CODE SPRINT 6 LEN GITHUB
echo   Thanh vien : {member["display_name"]}
echo   Vai tro    : {member["role"]}
echo   Nhanh Git  : {member["branch"]}
echo ===================================================================
echo.

where git >nul 2>&1
if %errorlevel% neq 0 (
    echo [LOI] May tinh chua cai dat Git!
    echo Vui long tai Git tai: https://git-scm.com/downloads
    pause
    exit /b 1
)

set "WORK_DIR=%~dp0repo_git_sprint6"
set "CODE_DIR=%~dp0code"

if exist "%WORK_DIR%" (
    echo [1/5] Dang don dep thu muc tam cu...
    rmdir /s /q "%WORK_DIR%"
)

echo [1/5] Dang clone kho luu tru goc tu GitHub (giu dung lich su nhanh main)...
git clone --branch main {REPO_URL} "%WORK_DIR%"
if %errorlevel% neq 0 (
    echo [LOI] Khong the clone repository. Kiem tra lai mang hoac quyen Collaborator!
    pause
    exit /b 1
)

cd /d "%WORK_DIR%"

echo [2/5] Dang cau hinh thong tin Git cua ban...
git config user.name "{member["full_name"]}"
git config user.email "{member["email"]}"

echo [3/5] Dang tao nhanh Sprint 6 tach tu main: {member["branch"]}...
git checkout -B {member["branch"]} origin/main

echo [4/5] Dang chep cac file ma nguon Sprint 6 cua ban vao repo...
xcopy "%CODE_DIR%\\*" "%WORK_DIR%\\" /E /Y /I /Q

echo [5/5] Dang commit va day code len GitHub...
git add .
git status --short
git commit -m "{member["commit_msg"]}"
if %errorlevel% neq 0 (
    echo [THONG BAO] Khong co thay doi moi nao de commit (hoac file da giong tren main).
    pause
    exit /b 0
)

git push -u origin {member["branch"]} --force
if %errorlevel% neq 0 (
    echo.
    echo [LOI] Push that bai! Vui long kiem tra dang nhap GitHub (trinh duyet se bat len) va thu lai.
    pause
    exit /b 1
)

echo.
echo ===================================================================
echo   THANH CONG! Ma nguon Sprint 6 cua ban da duoc day len GitHub!
echo   Hay mo link sau de tao Pull Request gop vao main:
echo   https://github.com/LThanhTam/C1SE.60-SmartStudy/compare/main...{member["branch"]}?expand=1
echo ===================================================================
echo.
pause
"""


def make_member_readme(member: dict) -> str:
    file_bullets = "\n".join(f"- `{f}`" for f in member["files"])
    return f"""# Hướng dẫn đẩy code Sprint 6 lên GitHub — {member["display_name"]}

- **Vai trò:** {member["role"]}
- **Nhiệm vụ Sprint 6:** {member["tasks"]}
- **Nhánh Git riêng:** `{member["branch"]}`
- **Repository:** {REPO_URL}

---

## Cách 1: Chạy tự động 1-Click (Khuyên dùng)

1. Giải nén file `{member["zip_name"]}` ra một thư mục trên máy tính.
2. Nhấp đúp chuột vào file **`UP_CODE_SPRINT6.bat`**.
3. Script sẽ tự động:
   - Clone repo chuẩn từ nhánh `main` (đảm bảo **chung lịch sử commit**, không bao giờ bị lỗi *entirely different commit histories*).
   - Tạo nhánh `{member["branch"]}` tách từ `main`.
   - Copy đúng các file Sprint 6 bạn phụ trách vào đúng vị trí thư mục.
   - Commit và Push lên GitHub.
4. Khi thấy báo **THÀNH CÔNG**, mở link tạo Pull Request hiện trên màn hình (hoặc link dưới đây) rồi bấm **Create pull request**:
   - https://github.com/LThanhTam/C1SE.60-SmartStudy/compare/main...{member["branch"]}?expand=1

---

## Cách 2: Gõ lệnh thủ công (Terminal / Git Bash)

```bash
git clone --branch main {REPO_URL} C1SE.60-SmartStudy
cd C1SE.60-SmartStudy
git config user.name "{member["full_name"]}"
git config user.email "{member["email"]}"
git checkout -B {member["branch"]} origin/main
```

Sau đó copy toàn bộ thư mục bên trong `code/` dán đè vào thư mục `C1SE.60-SmartStudy/`, rồi chạy:

```bash
git add .
git commit -m "{member["commit_msg"]}"
git push -u origin {member["branch"]}
```

---

## Danh sách file Sprint 6 trong gói của bạn ({len(member["files"])} files)

{file_bullets}
"""


def main():
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Verify zero file overlap & existence
    seen_files = {}
    for m in MEMBERS:
        for rel in m["files"]:
            if rel in seen_files:
                raise ValueError(f"Duplicate file {rel} assigned to both {seen_files[rel]} and {m['display_name']}")
            seen_files[rel] = m["display_name"]
            src = REPO_DIR / rel
            if not src.exists():
                raise FileNotFoundError(f"Missing source file: {src}")

    # Build ZIP for each member
    for m in MEMBERS:
        zip_path = OUT_DIR / m["zip_name"]
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for rel in m["files"]:
                src = REPO_DIR / rel
                zf.write(src, arcname=f"code/{rel}")
            zf.writestr("UP_CODE_SPRINT6.bat", make_bat_script(m).encode("utf-8"))
            zf.writestr("HUONG_DAN_UP_CODE_SPRINT6.md", make_member_readme(m).encode("utf-8"))
        print(f"Created {zip_path.name} ({len(m['files'])} source files + .bat + .md)")

    # Write Master Guide for Leader
    rows = []
    for m in MEMBERS:
        rows.append(
            f"| **{m['display_name']}** | {m['role']} | `{m['zip_name']}` | `{m['branch']}` | {len(m['files'])} files |"
        )
    table = "\n".join(rows)

    detail_sections = []
    for m in MEMBERS:
        flist = "\n".join(f"  - `{f}`" for f in m["files"])
        detail_sections.append(
            f"### {m['display_name']} (`{m['branch']}`)\n"
            f"- **Nhiệm vụ:** {m['tasks']}\n"
            f"- **Link tạo PR:** https://github.com/LThanhTam/C1SE.60-SmartStudy/compare/main...{m['branch']}?expand=1\n"
            f"- **Danh sách file ({len(m['files'])}):**\n{flist}\n"
        )

    master_md = f"""# 📦 BẢNG PHÂN CHIA CODE SPRINT 6 CHO 5 THÀNH VIÊN — NHÓM C1SE.60

Tất cả các gói đã được chia **không trùng lặp bất kỳ file nào (Zero Merge Conflicts)** và đi kèm script **`UP_CODE_SPRINT6.bat`** tự động clone chuẩn từ nhánh `main` (khắc phục hoàn toàn lỗi *entirely different commit histories*).

| Thành viên | Vai trò | File ZIP gửi qua Zalo/Drive | Nhánh GitHub Sprint 6 | Số lượng file |
| :--- | :--- | :--- | :--- | :---: |
{table}

---

## Thứ tự Merge Pull Request khuyến nghị cho Leader (Lê Thanh Tâm)
Vì 5 gói hoàn toàn **không chồng chéo file**, Leader có thể duyệt & bấm **Merge pull request** vào `main` theo bất kỳ thứ tự nào đều **không bị xung đột (0 conflicts)**. Tuy nhiên để CI/CD build xanh từng bước, nên merge theo thứ tự:
1. `feature/sprint6-rag-core-tam` (Lê Thanh Tâm)
2. `feature/sprint6-quiz-backend-nghia` (Lê Văn Nghĩa)
3. `feature/sprint6-quiz-ui-trinh` (Lê Thị Diễm Trinh)
4. `feature/sprint6-quiz-api-nguyet` (Lê Thị Thanh Nguyệt)
5. `feature/sprint6-quiz-qa-thu` (Kiều Minh Thư)

---

## Chi tiết từng gói mã nguồn

{"".join(detail_sections)}
"""
    (OUT_DIR / "HUONG_DAN_CHIA_CODE_SPRINT6.md").write_text(master_md, encoding="utf-8")
    print("Master guide written successfully!")


if __name__ == "__main__":
    main()
