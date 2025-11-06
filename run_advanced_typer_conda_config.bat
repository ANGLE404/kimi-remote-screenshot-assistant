@echo off
chcp 65001 >nul
title 高级剪贴板键盘模拟输入程序 - Conda环境配置

echo.
echo ========================================
echo 🚀 高级剪贴板键盘模拟输入程序
echo 📦 Conda环境配置启动器
echo ========================================
echo.

REM 检查conda是否安装
where conda >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Conda环境
    echo 请先安装Anaconda或Miniconda
    echo 下载地址：https://www.anaconda.com/products/distribution
    echo.
    echo 🔄 回退到系统Python环境...
    goto :use_system_python
)

echo 📦 检测到Conda环境管理器
echo.

REM 显示可用的conda环境
echo 📋 当前可用的Conda环境：
echo ----------------------------------------
conda info --envs
echo ----------------------------------------
echo.

REM 询问用户选择环境
echo 💡 常用环境名称示例：
echo    • base (默认环境)
echo    • pdf2zh (PDF翻译环境)
echo    • pytorch (深度学习环境)
echo    • tensorflow (机器学习环境)
echo.

set /p CONDA_ENV_NAME=请输入要使用的Conda环境名称 (直接回车使用pdf2zh): 

REM 如果用户没有输入，使用默认值
if "%CONDA_ENV_NAME%"=="" set CONDA_ENV_NAME=pdf2zh

echo.
echo 🎯 选择的环境: %CONDA_ENV_NAME%

REM 检查指定的conda环境是否存在
conda info --envs | findstr /C:"%CONDA_ENV_NAME%" >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：Conda环境 '%CONDA_ENV_NAME%' 不存在
    echo.
    set /p create_env=是否创建新环境？(y/N): 
    if /i "!create_env!"=="y" (
        echo 🔨 创建新的Conda环境: %CONDA_ENV_NAME%
        conda create -n %CONDA_ENV_NAME% python=3.9 -y
        if errorlevel 1 (
            echo ❌ 环境创建失败
            goto :use_system_python
        )
        echo ✅ 环境创建成功
    ) else (
        echo 🔄 回退到系统Python环境...
        goto :use_system_python
    )
)

echo ✅ 找到Conda环境: %CONDA_ENV_NAME%
echo 🔄 激活环境...

REM 激活conda环境
call conda activate %CONDA_ENV_NAME%
if errorlevel 1 (
    echo ❌ 激活Conda环境失败
    goto :use_system_python
)

echo ✅ 成功激活Conda环境: %CONDA_ENV_NAME%
echo 🐍 Python路径: 
where python
echo.

goto :check_dependencies

:use_system_python
echo.
echo 🔄 使用系统Python环境...
REM 检查系统Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Python环境
    echo 请先安装Python 3.7或更高版本
    echo 下载地址：https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo ✅ 检测到系统Python环境
python --version

:check_dependencies
REM 检查是否在正确的目录
if not exist "advanced_clipboard_typer.py" (
    echo ❌ 错误：找不到程序文件
    echo 请确保在正确的目录下运行此批处理文件
    echo 当前目录: %CD%
    echo.
    pause
    exit /b 1
)

REM 检查并安装依赖
echo.
echo 📦 检查依赖库...
python -c "import pyautogui, pyperclip" >nul 2>&1
if errorlevel 1 (
    echo ⚠️ 检测到缺少依赖库，正在安装...
    echo 📥 安装 pyautogui pyperclip...
    pip install pyautogui pyperclip
    if errorlevel 1 (
        echo ❌ 依赖库安装失败
        echo 请手动运行：pip install pyautogui pyperclip
        echo.
        if defined CONDA_DEFAULT_ENV (
            echo 💡 如果使用Conda环境，也可以尝试：
            echo    conda install -c conda-forge pyautogui
            echo    pip install pyperclip
        )
        echo.
        pause
        exit /b 1
    )
    echo ✅ 依赖库安装完成
) else (
    echo ✅ 依赖库检查完成
)

REM 显示环境信息
echo.
echo 🔍 当前环境信息：
echo    Python版本: 
python --version
echo    Python路径: 
where python
if defined CONDA_DEFAULT_ENV (
    echo    Conda环境: %CONDA_DEFAULT_ENV%
)
echo.

echo ✅ 环境检查完成
echo.
echo 🎮 启动程序...
echo 📝 默认快捷键：
echo    • Win + Shift + V  → 延迟输入模式
echo    • Win + Shift + Q  → 即时输入模式  
echo    • Win + Shift + T  → 交互式输入模式
echo.
echo ⚠️ 程序需要管理员权限，如果弹出UAC提示请点击"是"
echo.

REM 启动程序
python advanced_clipboard_typer.py

echo.
echo 👋 程序已退出
if defined CONDA_DEFAULT_ENV (
    echo 🔄 保持Conda环境: %CONDA_DEFAULT_ENV%
)
pause