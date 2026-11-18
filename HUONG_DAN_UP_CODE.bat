@echo off
title SmartStudy AI - Push Code to GitHub (Lê Thị Diễm Trinh)
echo ===================================================================
echo   DONG BO MA NGUON LEN GITHUB CHO: LÊ THỊ DIỄM TRINH
echo   Vai tro: Frontend / UI-UX & Design System Engineer
echo   Nhanh lam viec: feature/frontend-ui-trinh
echo ===================================================================
echo.

cd /d "%~dp0"

echo [1/5] Kiem tra Git tren may tinh...
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Git chua duoc cai dat tren may tinh cua ban!
    echo Vui long cai dat Git tai: https://git-scm.com/downloads
    pause
    exit /b 1
)

echo [2/5] Cau hinh thong tin tac gia Git...
git config user.name "Lê Thị Diễm Trinh"
git config user.email "trinh.le@duytan.edu.vn"
echo Da cau hinh tac gia: Lê Thị Diễm Trinh ^<trinh.le@duytan.edu.vn^>

echo.
echo [3/5] Kiem tra ket noi den GitHub Repository...
git remote -v >nul 2>&1
if %errorlevel% neq 0 (
    git init
    git remote add origin "https://github.com/LThanhTam/C1SE.60-SmartStudy.git"
) else (
    git remote set-url origin "https://github.com/LThanhTam/C1SE.60-SmartStudy.git"
)

echo.
echo [4/5] Chuyen sang nhanh ca nhan "feature/frontend-ui-trinh"...
git checkout -b feature/frontend-ui-trinh 2>nul || git checkout feature/frontend-ui-trinh

echo.
echo [5/5] Commit ma nguon va Day (Push) len GitHub...
git add .
git commit -m "feat(ui): design dark cyber-academic UI, course dashboard cards, and interactive citation drawer"
git push -u origin feature/frontend-ui-trinh

if %errorlevel% equ 0 (
    echo.
    echo ===================================================================
    echo   THANH CONG! Ma nguon cua ban da duoc day len GitHub!
    echo   Hay truy cap: https://github.com/LThanhTam/C1SE.60-SmartStudy
    echo   va bam "Compare & pull request" de Leader review va merge!
    echo ===================================================================
) else (
    echo.
    echo [THONG BAO] Neu GitHub yeu cau dang nhap, ban hay dang nhap tren trinh duyet
    echo hoac su dung GitHub Personal Access Token (PAT).
)

echo.
pause
