@echo off
REM ========================================
REM 共享剪切板 + Kimi AI 启动脚本
REM ========================================
REM 这个脚本会提示你输入Kimi API密钥，然后启动应用

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║   🚀 共享剪切板 + Kimi AI 启动程序                       ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

REM 检查Python是否已安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Python！
    echo 请先安装Python 3.7+ 版本
    echo 官网: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python已安装
echo.

REM 检查依赖是否已安装
echo 🔍 检查依赖库...
python -m pip show openai >nul 2>&1
if errorlevel 1 (
    echo ⚠️  检测到缺少openai库，正在安装...
    python -m pip install -q openai>=1.0.0
    echo ✅ openai库已安装
) else (
    echo ✅ openai库已安装
)

echo.
echo ========================================
echo 📋 Kimi API 密钥配置
echo ========================================
echo.
echo 你有以下两种方式配置API密钥：
echo.
echo [1] 在网页界面中配置 (推荐)
echo     - 启动应用后访问 http://localhost:8088/kimi
echo     - 点击右上角⚙️设置按钮输入密钥
echo.
echo [2] 现在输入API密钥 (此选项)
echo.
set /p choice="请选择 [1 或 2]，直接按Enter使用选项1: "
if "%choice%"=="" set choice=1

if "%choice%"=="2" (
    echo.
    echo 📌 获取API密钥：
    echo    1. 访问 https://platform.moonshot.cn
    echo    2. 登录/注册账户
    echo    3. 在API管理中创建密钥
    echo.
    set /p api_key="请输入你的Kimi API密钥 (sk_...): "
    
    if "!api_key!"=="" (
        echo ❌ 密钥不能为空
        pause
        exit /b 1
    )
    
    set KIMI_API_KEY=!api_key!
    echo ✅ 密钥已设置
) else (
    echo ℹ️  将在网页中配置密钥
)

echo.
echo ========================================
echo 🚀 启动应用
echo ========================================
echo.
echo 正在启动Flask应用...
echo 访问地址: http://localhost:8088
echo 新集成页面: http://localhost:8088/kimi
echo.
echo 🔒 安全提示：
echo    - 不要在其他计算机上输入你的API密钥
echo    - 保管好你的API密钥，避免泄露
echo.
echo 按任意键启动...
pause >nul

python app.py

REM 如果app.py运行失败，显示错误
if errorlevel 1 (
    echo.
    echo ❌ 应用启动失败！
    echo.
    echo 故障排除：
    echo 1. 确保已安装所有依赖: pip install -r requirements.txt
    echo 2. 检查Python版本: python --version
    echo 3. 查看错误日志上方的详细信息
    echo.
    pause
    exit /b 1
)

pause