@echo off
chcp 65001 >nul
title 高级剪贴板键盘模拟输入程序

echo.
echo ========================================
echo 🚀 高级剪贴板键盘模拟输入程序
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Python环境
    echo 请先安装Python 3.7或更高版本
    echo 下载地址：https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM 检查是否在正确的目录
if not exist "advanced_clipboard_typer.py" (
    echo ❌ 错误：找不到程序文件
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
echo 📝 默认快捷键：
echo    • Win + Shift + V  → 延迟输入模式
echo    • Win + Shift + Q  → 即时输入模式  
echo    • Win + Shift + T  → 交互式输入模式
echo.

REM 启动程序
python advanced_clipboard_typer.py

echo.
echo 👋 程序已退出
pause