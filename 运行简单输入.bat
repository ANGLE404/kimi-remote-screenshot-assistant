@echo off
chcp 65001 >nul
title 剪贴板键盘输入程序 - 简单版
echo.
echo ========================================
echo        剪贴板键盘输入程序 - 简单版
echo        运行后直接输入剪贴板内容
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
cd /d "%~dp0"
python simple_type.py
echo.
echo 程序已退出
pause