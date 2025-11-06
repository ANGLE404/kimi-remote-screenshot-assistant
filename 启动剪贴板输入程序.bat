@echo off
chcp 65001 >nul
title 剪贴板键盘模拟输入程序 - 启动器

:MENU
cls
echo.
echo ========================================
echo 🚀 剪贴板键盘模拟输入程序启动器
echo ========================================
echo.
echo 请选择要运行的版本：
echo.
echo 1. 简化版本 (推荐新手)
echo    • 快捷键：Win + V
echo    • 功能简单，易于使用
echo    • 2秒倒计时，自动输入
echo.
echo 2. 高级版本 (功能丰富)
echo    • 快捷键：Win + Shift + V/Q/T
echo    • 多种输入模式
echo    • 内容预览和分析
echo.
echo 3. 高级版本 + Conda环境 (pdf2zh)
echo    • 自动切换到pdf2zh conda环境
echo    • 适合已配置conda环境的用户
echo    • 功能与高级版本相同
echo.
echo 4. 查看使用说明
echo.
echo 5. 退出程序
echo.
echo ========================================

set /p choice=请输入选项 (1-5): 

if "%choice%"=="1" goto SIMPLE
if "%choice%"=="2" goto ADVANCED
if "%choice%"=="3" goto CONDA
if "%choice%"=="4" goto HELP
if "%choice%"=="5" goto EXIT

echo ❌ 无效选项，请重新选择
timeout /t 2 >nul
goto MENU

:SIMPLE
cls
echo.
echo ========================================
echo 🚀 启动简化版本
echo ========================================
echo 📋 快捷键：Win + V
echo 🔐 自动获取管理员权限
echo ⚠️ 安全提示：鼠标移至屏幕左上角可紧急停止
echo ========================================
echo.

REM 检查文件是否存在
if not exist "simple_clipboard_typer.py" (
    echo ❌ 错误：找不到程序文件 simple_clipboard_typer.py
    pause
    goto MENU
)

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Python环境
    echo 请先安装Python 3.7或更高版本
    pause
    goto MENU
)

REM 检查依赖
python -c "import pyautogui, pyperclip" >nul 2>&1
if errorlevel 1 (
    echo 📦 正在安装依赖库...
    pip install pyautogui pyperclip
)

echo 🎮 启动程序...
python simple_clipboard_typer.py
echo.
echo 👋 程序已退出
pause
goto MENU

:ADVANCED
cls
echo.
echo ========================================
echo 🚀 启动高级版本
echo ========================================
echo 📋 快捷键：
echo    • Win + Shift + V  → 延迟输入模式
echo    • Win + Shift + Q  → 即时输入模式
echo    • Win + Shift + T  → 交互式输入模式
echo 🔐 自动获取管理员权限
echo ========================================
echo.

REM 检查文件是否存在
if not exist "advanced_clipboard_typer.py" (
    echo ❌ 错误：找不到程序文件 advanced_clipboard_typer.py
    pause
    goto MENU
)

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Python环境
    echo 请先安装Python 3.7或更高版本
    pause
    goto MENU
)

REM 检查依赖
python -c "import pyautogui, pyperclip" >nul 2>&1
if errorlevel 1 (
    echo 📦 正在安装依赖库...
    pip install pyautogui pyperclip
)

echo 🎮 启动程序...
python advanced_clipboard_typer.py
echo.
echo 👋 程序已退出
pause
goto MENU

:CONDA
cls
echo.
echo ========================================
echo 🚀 启动高级版本 (Conda环境)
echo ========================================
echo 📦 目标环境：pdf2zh
echo 📋 快捷键：
echo    • Win + Shift + V  → 延迟输入模式
echo    • Win + Shift + Q  → 即时输入模式
echo    • Win + Shift + T  → 交互式输入模式
echo 🔐 自动获取管理员权限
echo ========================================
echo.

REM 检查文件是否存在
if not exist "run_advanced_typer_with_conda.bat" (
    echo ❌ 错误：找不到Conda启动脚本
    echo 请确保 run_advanced_typer_with_conda.bat 文件存在
    pause
    goto MENU
)

echo 🎮 启动程序 (使用Conda环境)...
call run_advanced_typer_with_conda.bat
echo.
echo 👋 程序已退出
pause
goto MENU

:HELP
cls
echo.
echo ========================================
echo 📖 使用说明
echo ========================================
echo.
echo 🎯 程序功能：
echo   通过全局快捷键将剪贴板内容自动输入到光标位置
echo.
echo 📋 使用步骤：
echo   1. 选择并启动对应版本的程序
echo   2. 程序会自动请求管理员权限（必需）
echo   3. 复制要输入的文本到剪贴板
echo   4. 将光标定位到目标输入位置
echo   5. 按下对应的快捷键触发输入
echo.
echo 🔧 快捷键说明：
echo   简化版本：Win + V
echo   高级版本：Win + Shift + V/Q/T
echo.
echo ⚠️ 注意事项：
echo   • 程序需要管理员权限才能注册全局热键
echo   • 鼠标移至屏幕左上角可紧急停止输入
echo   • 确保剪贴板中有内容再触发快捷键
echo   • 支持多行文本和特殊字符
echo.
echo 🛡️ 安全机制：
echo   • 输入进度显示和状态监控
echo   • 紧急停止功能
echo   • 内容长度限制保护
echo.
echo ========================================
pause
goto MENU

:EXIT
echo.
echo 👋 感谢使用！
timeout /t 2 >nul
exit