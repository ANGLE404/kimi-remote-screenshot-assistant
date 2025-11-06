@echo off
chcp 65001 >nul
title Windows版快速键盘输入程序 - Ctrl+Shift+Q
echo.
echo ========================================
echo      Windows版快速键盘输入程序
echo         热键: Ctrl + Shift + Q
echo ========================================
echo.
echo 正在激活conda环境: pdf2zh
call conda activate pdf2zh
if errorlevel 1 (
    echo 错误: 无法激活conda环境 pdf2zh
    echo 请确保已安装Anaconda/Miniconda并配置了pdf2zh环境
    pause
    exit /b 1
)
echo ✓ conda环境已激活
echo.
echo 正在启动程序...
echo.
python "%~dp0quick_type_win.py"
echo.
echo 程序已退出
pause