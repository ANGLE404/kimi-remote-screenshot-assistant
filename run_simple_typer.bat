@echo off
chcp 65001 >nul
title 简化版剪贴板键盘输入程序

echo.
echo ========================================
echo 🚀 简化版剪贴板键盘输入程序
echo ========================================
echo 📋 功能：Win+V 快捷键触发剪贴板内容输入
echo 🔐 自动获取管理员权限
echo ========================================
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Python环境
    echo 请先安装Python 3.7或更高版本
    echo 下载地址：https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM 检查程序文件
if not exist "simple_clipboard_typer.py" (
    echo ❌ 错误：找不到程序文件 simple_clipboard_typer.py
    echo 请确保在正确的目录下运行此批处理文件
    echo.
    pause
    exit /b 1
)

REM 检查并安装依赖
echo 📦 检查依赖库...
python -c "import pyautogui, pyperclip" >nul 2>&1
if errorlevel 1 (
    echo ⚠️ 检测到缺少依赖库，正在安装...
    pip install pyautogui pyperclip
    if errorlevel 1 (
        echo ❌ 依赖库安装失败
        echo 请手动运行：pip install pyautogui pyperclip
        echo.
        pause
        exit /b 1
    )
    echo ✅ 依赖库安装完成
)

echo ✅ 环境检查完成
echo.
echo 🎮 启动程序...
echo 📝 快捷键：Win + V
echo ⚠️ 安全提示：鼠标移至屏幕左上角可紧急停止
echo.

REM 启动程序
python simple_clipboard_typer.py

echo.
echo 👋 程序已退出
pause