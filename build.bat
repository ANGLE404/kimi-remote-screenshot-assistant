@echo off
chcp 65001 >nul
echo.
echo ================================================================
echo 🚀 共享剪切板应用程序 - Nuitka打包脚本
echo ================================================================
echo.

:: 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到Python环境，请先安装Python
    pause
    exit /b 1
)

echo ✅ Python环境检查通过
echo.

:: 执行打包脚本
echo 🔨 开始执行Nuitka打包...
echo.
python build_nuitka.py

if errorlevel 1 (
    echo.
    echo ❌ 打包过程中发生错误
    pause
    exit /b 1
)

echo.
echo ================================================================
echo ✅ 打包完成！
echo ================================================================
echo.
echo 📦 可执行文件已生成在 dist 目录中
echo 🚀 您可以直接运行 SharedClipboard.exe
echo.
pause