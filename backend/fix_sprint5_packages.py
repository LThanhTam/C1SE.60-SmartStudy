import zipfile
from pathlib import Path

BASE_DIR = Path(r"D:\Mon_Hoc_O_Truong\Capstone 1")
S5_DIR = BASE_DIR / "Member_Code_Packages"
REPO_URL = "https://github.com/LThanhTam/C1SE.60-SmartStudy.git"

S5_MEMBERS = [
    {
        "zip_name": "Le_Van_Nghia_Backend_DB.zip",
        "full_name": "Le Van Nghia",
        "display_name": "Lê Văn Nghĩa",
        "email": "nghia.le@duytan.edu.vn",
        "role": "Backend / Database & Security",
        "branch": "feature/backend-database-nghia",
        "commit_msg": "feat(backend): sync Sprint 5 relational database schema, JWT RBAC security, and course/admin endpoints",
    },
    {
        "zip_name": "Le_Thi_Diem_Trinh_Frontend_UI.zip",
        "full_name": "Le Thi Diem Trinh",
        "display_name": "Lê Thị Diễm Trinh",
        "email": "trinh.le@duytan.edu.vn",
        "role": "Frontend / UI-UX Design",
        "branch": "feature/frontend-ui-trinh",
        "commit_msg": "feat(ui): sync Sprint 5 dark cyber-academic UI, course dashboard cards, and interactive citation drawer",
    },
    {
        "zip_name": "Le_Thi_Thanh_Nguyet_Frontend_API.zip",
        "full_name": "Le Thi Thanh Nguyet",
        "display_name": "Lê Thị Thanh Nguyệt",
        "email": "nguyet.le@duytan.edu.vn",
        "role": "Frontend & API Integration",
        "branch": "feature/frontend-api-nguyet",
        "commit_msg": "feat(frontend): sync Sprint 5 REST/SSE streaming clients, auth state management, and unified Vietnamese UI",
    },
    {
        "zip_name": "Kieu_Minh_Thu_QA_Benchmark.zip",
        "full_name": "Kieu Minh Thu",
        "display_name": "Kiều Minh Thư",
        "email": "thu.kieu@duytan.edu.vn",
        "role": "QA Testing, AI Prompt & Evaluation",
        "branch": "feature/qa-benchmark-thu",
        "commit_msg": "test(qa): sync Sprint 5 automated pytest test suite, 25 ground-truth benchmark, and evaluation metrics",
    },
    {
        "zip_name": "Le_Thanh_Tam_RAG_Core_Leader.zip",
        "full_name": "Le Thanh Tam",
        "display_name": "Lê Thanh Tâm",
        "email": "lethanhtam2k5@gmail.com",
        "role": "Leader / RAG Core & Architecture",
        "branch": "feature/rag-core-tam",
        "commit_msg": "feat(rag): sync Sprint 5 RAG core pipeline, SSE streaming, and citation mapping engine",
    },
]


def make_s5_bat(m: dict) -> str:
    return f"""@echo off
chcp 65001 >nul
title SmartStudy AI - Push Code Sprint 5 ({m["full_name"]})
echo ===================================================================
echo   SMARTSTUDY AI (C1SE.60) - DAY CODE SPRINT 5 LEN GITHUB (DA SUA LOI)
echo   Thanh vien : {m["display_name"]}
echo   Vai tro    : {m["role"]}
echo   Nhanh Git  : {m["branch"]}
echo ===================================================================
echo.

where git >nul 2>&1
if %errorlevel% neq 0 (
    echo [LOI] May tinh chua cai dat Git!
    echo Vui long tai Git tai: https://git-scm.com/downloads
    pause
    exit /b 1
)

set "SRC_DIR=%~dp0"
set "WORK_DIR=%~dp0repo_git_sprint5"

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
git config user.name "{m["full_name"]}"
git config user.email "{m["email"]}"

echo [3/5] Dang tao/dat lai nhanh Sprint 5 tach chuan tu main: {m["branch"]}...
git checkout -B {m["branch"]} origin/main

echo [4/5] Dang chep cac file ma nguon Sprint 5 cua ban vao repo (bo qua file tam)...
if exist "%SRC_DIR%backend" xcopy "%SRC_DIR%backend\\*" "%WORK_DIR%\\backend\\" /E /Y /I /Q
if exist "%SRC_DIR%frontend" xcopy "%SRC_DIR%frontend\\*" "%WORK_DIR%\\frontend\\" /E /Y /I /Q
if exist "%SRC_DIR%.github" xcopy "%SRC_DIR%.github\\*" "%WORK_DIR%\\.github\\" /E /Y /I /Q

echo [5/5] Dang commit va day code len GitHub...
git add .
git status --short
git commit --allow-empty -m "{m["commit_msg"]}"

git push -u origin {m["branch"]} --force
if %errorlevel% neq 0 (
    echo.
    echo [LOI] Push that bai! Vui long kiem tra dang nhap GitHub va thu lai.
    pause
    exit /b 1
)

echo.
echo ===================================================================
echo   THANH CONG! Nhanh Sprint 5 cua ban da duoc sua lich su chuan (0 | 1)!
echo   Mo link sau de tao Pull Request:
echo   https://github.com/LThanhTam/C1SE.60-SmartStudy/compare/main...{m["branch"]}?expand=1
echo ===================================================================
echo.
pause
"""


def make_s5_md(m: dict) -> str:
    return f"""# Hướng dẫn đẩy code Sprint 5 lên GitHub (Đã sửa lỗi Unrelated Histories) — {m["display_name"]}

- **Nhánh Sprint 5:** `{m["branch"]}`
- **Kho GitHub:** {REPO_URL}

## Cách 1: 1-Click tự động (Khuyên dùng)
1. Giải nén file `{m["zip_name"]}` ra thư mục mới.
2. Vào thư mục `SmartStudy`, nhấp đúp chạy **`HUONG_DAN_UP_CODE.bat`**.
3. Script sẽ tự động `git clone --branch main` (KHÔNG dùng `git init`), tạo nhánh `{m["branch"]}` tách chuẩn từ `main`, chép code và push lên GitHub.
4. Mở link sau để bấm **Create pull request**:
   - https://github.com/LThanhTam/C1SE.60-SmartStudy/compare/main...{m["branch"]}?expand=1

## Cách 2: Chạy thủ công (KHÔNG dùng `git init`)
```bash
git clone --branch main {REPO_URL} C1SE.60-SmartStudy-S5
cd C1SE.60-SmartStudy-S5
git config user.name "{m["full_name"]}"
git config user.email "{m["email"]}"
git checkout -B {m["branch"]} origin/main
```
Copy các thư mục `backend/` hoặc `frontend/` từ gói ZIP dán đè vào `C1SE.60-SmartStudy-S5/`, rồi chạy:
```bash
git add .
git commit -m "{m["commit_msg"]}"
git push -u origin {m["branch"]} --force
```
"""


def main():
    for m in S5_MEMBERS:
        zip_path = S5_DIR / m["zip_name"]
        if not zip_path.exists():
            print(f"[SKIP] Not found: {zip_path}")
            continue

        tmp_path = zip_path.with_suffix(".zip.tmp")
        kept = 0
        removed = []
        with zipfile.ZipFile(zip_path, "r") as zin, zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                name = item.filename
                # Remove old broken .bat/.md and unwanted db/lock files
                if name.endswith("HUONG_DAN_UP_CODE.bat") or name.endswith("HUONG_DAN_UP_CODE.md"):
                    removed.append(name)
                    continue
                if name.endswith(".db") or ".~lock." in name:
                    removed.append(name)
                    continue
                zout.writestr(item, zin.read(name))
                kept += 1

            zout.writestr("SmartStudy/HUONG_DAN_UP_CODE.bat", make_s5_bat(m).encode("utf-8"))
            zout.writestr("SmartStudy/HUONG_DAN_UP_CODE.md", make_s5_md(m).encode("utf-8"))

        tmp_path.replace(zip_path)
        print(f"Patched {zip_path.name}: kept {kept} files, replaced/removed {removed}")


if __name__ == "__main__":
    main()
