@echo off
REM 批处理脚本：自动配置Windows防火墙允许SharedClipboard远程访问
REM 使用方法：以管理员身份运行此脚本
REM 
REM 功能：添加防火墙规则允许8088端口入站

chcp 65001 >nul
cls

echo.
echo ╔════════════════════════════════════════╗
echo ║   SharedClipboard 防火墙配置工具      ║
echo ╚════════════════════════════════════════╝
echo.

REM 检查是否以管理员身份运行
net session >nul 2>&1
if %errorlevel% neq 0 (
    color 0c
    echo.
    echo ❌ 错误：必须以管理员身份运行此脚本！
    echo.
    echo 解决方法：
    echo 1. 右键点击此 .bat 文件
    echo 2. 选择 "以管理员身份运行"
    echo.
    pause
    exit /b 1
)

color 0a
echo ✅ 已验证管理员权限
echo.

REM 步骤1：添加8088端口入站规则
echo ════════════════════════════════════════
echo 步骤1：配置8088端口防火墙规则
echo ════════════════════════════════════════
echo.

echo 正在检查防火墙规则...
netsh advfirewall firewall show rule name="Allow Port 8088 - SharedClipboard" >nul 2>&1

if %errorlevel% equ 0 (
    echo ⚠️  规则已存在，跳过创建...
    echo.
) else (
    echo 正在添加防火墙规则...
    netsh advfirewall firewall add rule name="Allow Port 8088 - SharedClipboard" ^
            dir=in action=allow protocol=tcp localport=8088 enable=yes
    
    if %errorlevel% equ 0 (
        color 0a
        echo ✅ 已成功添加TCP端口8088入站规则
        echo.
    ) else (
        color 0c
        echo ❌ 添加规则失败！
        echo.
        pause
        exit /b 1
    )
)

REM 步骤2：验证防火墙规则
echo ════════════════════════════════════════
echo 步骤2：验证防火墙配置
echo ════════════════════════════════════════
echo.

echo 已配置的防火墙规则：
echo.
netsh advfirewall firewall show rule name="Allow Port 8088 - SharedClipboard"
echo.

REM 步骤3：显示测试命令
echo ════════════════════════════════════════
echo 步骤3：验证配置
echo ════════════════════════════════════════
echo.

echo 本地测试（此计算机）：
echo   测试访问：http://127.0.0.1:8088
echo.

REM 获取本机IP地址
for /f "tokens=2 delims=:" %%A in ('ipconfig ^| findstr IPv4') do (
    set "IP_ADDRESS=%%A"
)

if defined IP_ADDRESS (
    REM 移除IP地址前的空格
    for /f "tokens=* delims= " %%A in ("%IP_ADDRESS%") do set "IP_ADDRESS=%%A"
    
    echo 远程测试（其他计算机，需在同一网络）：
    echo   测试访问：http://%IP_ADDRESS%:8088
    echo.
)

echo 网络诊断命令：
echo.
echo 检查端口监听状态：
echo   netstat -ano ^| findstr :8088
echo.
echo 检查防火墙状态：
echo   netsh advfirewall show allprofiles
echo.

REM 最终总结
echo ════════════════════════════════════════
color 0a
echo ✅ 防火墙配置完成！
color 0f
echo ════════════════════════════════════════
echo.

echo 后续步骤：
echo 1. 启动 SharedClipboard.exe 应用程序
echo 2. 在浏览器中测试本地访问：http://127.0.0.1:8088
echo 3. 从其他计算机测试远程访问：http://[你的IP]:8088
echo.
echo 若仍无法访问，请参考 REMOTE_ACCESS_GUIDE.md 中的故障排查步骤
echo.

pause