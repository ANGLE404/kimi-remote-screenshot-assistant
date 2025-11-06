# PowerShell脚本：自动配置Windows防火墙允许SharedClipboard远程访问
# 使用方法：以管理员身份运行此脚本
# 
# 作用：
# 1. 添加防火墙规则允许8088端口入站
# 2. 将SharedClipboard.exe添加到防火墙白名单（可选）
# 3. 验证配置是否成功

param(
    [string]$ExePath = "",
    [switch]$ShowHelp = $false
)

# 颜色定义
$Colors = @{
    Success = 'Green'
    Error = 'Red'
    Warning = 'Yellow'
    Info = 'Cyan'
}

function Write-ColorOutput {
    param([string]$Message, [string]$Color = 'White')
    Write-Host $Message -ForegroundColor $Color
}

# 检查管理员权限
function Test-AdminRights {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

# 显示帮助信息
function Show-Help {
    Write-ColorOutput "`n========== SharedClipboard 防火墙配置脚本 ==========" $Colors.Info
    Write-ColorOutput "
使用方法1 - 仅配置端口（推荐）：
  .\configure_firewall.ps1

使用方法2 - 同时配置EXE文件：
  .\configure_firewall.ps1 -ExePath 'C:\path\to\SharedClipboard.exe'

参数说明：
  -ExePath      : SharedClipboard.exe文件的完整路径（可选）
  -ShowHelp     : 显示本帮助信息

示例：
  .\configure_firewall.ps1
  .\configure_firewall.ps1 -ExePath 'C:\Users\Admin\Desktop\SharedClipboard.exe'

注意：必须以管理员身份运行此脚本
    " $Colors.Info
}

# 主函数
function Main {
    Write-ColorOutput "`n" $Colors.Info
    Write-ColorOutput "╔════════════════════════════════════════╗" $Colors.Info
    Write-ColorOutput "║   SharedClipboard 防火墙配置工具      ║" $Colors.Info
    Write-ColorOutput "╚════════════════════════════════════════╝" $Colors.Info
    
    # 检查管理员权限
    if (-not (Test-AdminRights)) {
        Write-ColorOutput "`n❌ 错误：必须以管理员身份运行此脚本！" $Colors.Error
        Write-ColorOutput "`n解决方法：" $Colors.Warning
        Write-ColorOutput "1. 右键点击 PowerShell 或 CMD"
        Write-ColorOutput "2. 选择 '以管理员身份运行'"
        Write-ColorOutput "3. 执行命令：Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process"
        Write-ColorOutput "4. 再次运行本脚本`n"
        exit 1
    }
    
    Write-ColorOutput "✅ 已验证管理员权限`n" $Colors.Success
    
    # 步骤1：添加8088端口入站规则
    Write-ColorOutput "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" $Colors.Info
    Write-ColorOutput "步骤1：配置8088端口防火墙规则" $Colors.Info
    Write-ColorOutput "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━`n" $Colors.Info
    
    # 检查规则是否已存在
    $ruleExists = Get-NetFirewallRule -DisplayName "Allow Port 8088 - SharedClipboard" -ErrorAction SilentlyContinue
    
    if ($ruleExists) {
        Write-ColorOutput "⚠️  规则已存在，跳过创建..." $Colors.Warning
    } else {
        try {
            New-NetFirewallRule -DisplayName "Allow Port 8088 - SharedClipboard" `
                                -Direction Inbound `
                                -Action Allow `
                                -Protocol TCP `
                                -LocalPort 8088 `
                                -Enabled True | Out-Null
            Write-ColorOutput "✅ 已成功添加TCP端口8088入站规则`n" $Colors.Success
        } catch {
            Write-ColorOutput "❌ 添加规则失败：$_`n" $Colors.Error
            exit 1
        }
    }
    
    # 步骤2：如果提供了EXE路径，添加应用级规则
    if ($ExePath -and $ExePath -ne "") {
        Write-ColorOutput "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" $Colors.Info
        Write-ColorOutput "步骤2：将应用添加到防火墙白名单" $Colors.Info
        Write-ColorOutput "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━`n" $Colors.Info
        
        # 验证文件存在
        if (-not (Test-Path $ExePath)) {
            Write-ColorOutput "❌ 错误：找不到文件 $ExePath`n" $Colors.Error
            Write-ColorOutput "请检查文件路径是否正确`n" $Colors.Warning
        } else {
            $appRuleExists = Get-NetFirewallRule -DisplayName "SharedClipboard Remote Access" -ErrorAction SilentlyContinue
            
            if ($appRuleExists) {
                Write-ColorOutput "⚠️  应用规则已存在，跳过创建..." $Colors.Warning
            } else {
                try {
                    New-NetFirewallRule -DisplayName "SharedClipboard Remote Access" `
                                        -Direction Inbound `
                                        -Action Allow `
                                        -Program $ExePath `
                                        -Enabled True | Out-Null
                    Write-ColorOutput "✅ 已成功将应用添加到防火墙白名单`n" $Colors.Success
                } catch {
                    Write-ColorOutput "❌ 添加应用规则失败：$_`n" $Colors.Error
                    exit 1
                }
            }
            
            Write-ColorOutput "📄 应用信息：`n" $Colors.Info
            $fileInfo = Get-Item $ExePath
            Write-ColorOutput "   路径：$ExePath"
            Write-ColorOutput "   大小：$([Math]::Round($fileInfo.Length / 1MB, 2)) MB"
            Write-ColorOutput "   修改时间：$($fileInfo.LastWriteTime)`n"
        }
    }
    
    # 步骤3：验证防火墙规则
    Write-ColorOutput "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" $Colors.Info
    Write-ColorOutput "步骤3：验证防火墙配置" $Colors.Info
    Write-ColorOutput "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━`n" $Colors.Info
    
    $portRule = Get-NetFirewallRule -DisplayName "Allow Port 8088 - SharedClipboard" -ErrorAction SilentlyContinue
    if ($portRule -and $portRule.Enabled) {
        Write-ColorOutput "✅ 端口规则已启用" $Colors.Success
        Get-NetFirewallRule -DisplayName "Allow Port 8088 - SharedClipboard" | Get-NetFirewallPortFilter | Select-Object Protocol, LocalPort
    }
    
    if ($ExePath -and $ExePath -ne "" -and (Test-Path $ExePath)) {
        $appRule = Get-NetFirewallRule -DisplayName "SharedClipboard Remote Access" -ErrorAction SilentlyContinue
        if ($appRule -and $appRule.Enabled) {
            Write-ColorOutput "`n✅ 应用白名单规则已启用" $Colors.Success
            Get-NetFirewallRule -DisplayName "SharedClipboard Remote Access" | Select-Object DisplayName, Enabled, Direction
        }
    }
    
    # 步骤4：显示测试命令
    Write-ColorOutput "`n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" $Colors.Info
    Write-ColorOutput "步骤4：验证配置（在新的PowerShell或CMD中运行）" $Colors.Info
    Write-ColorOutput "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━`n" $Colors.Info
    
    Write-ColorOutput "本地测试（此计算机）："
    Write-ColorOutput "  测试访问：http://127.0.0.1:8088`n" $Colors.Warning
    
    # 获取本机IP地址
    try {
        $hostname = [System.Net.Dns]::GetHostName()
        $ipAddress = [System.Net.Dns]::GetHostAddresses($hostname) | Where-Object { $_.AddressFamily -eq 'InterNetwork' } | Select-Object -First 1
        
        if ($ipAddress) {
            $ip = $ipAddress.IPAddressToString
            Write-ColorOutput "远程测试（其他计算机，需在同一网络）："
            Write-ColorOutput "  测试访问：http://$ip`:8088`n" $Colors.Warning
            
            Write-ColorOutput "网络诊断命令："
            Write-ColorOutput "  检查端口监听状态："
            Write-ColorOutput "  netstat -ano | findstr :8088`n" $Colors.Warning
            
            Write-ColorOutput "  检查网络连通性："
            Write-ColorOutput "  Test-NetConnection -ComputerName $ip -Port 8088 -InformationLevel Detailed`n" $Colors.Warning
        }
    } catch {
        Write-ColorOutput "⚠️  无法自动获取IP地址，请手动检查：`n" $Colors.Warning
        Write-ColorOutput "  在cmd中运行：ipconfig`n"
    }
    
    # 最终总结
    Write-ColorOutput "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" $Colors.Info
    Write-ColorOutput "✅ 防火墙配置完成！" $Colors.Success
    Write-ColorOutput "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━`n" $Colors.Info
    
    Write-ColorOutput "后续步骤：" $Colors.Info
    Write-ColorOutput "1. 启动 SharedClipboard.exe 应用程序"
    Write-ColorOutput "2. 在浏览器中测试本地访问：http://127.0.0.1:8088"
    Write-ColorOutput "3. 从其他计算机测试远程访问：http://{本机IP}:8088`n"
    
    Write-ColorOutput "若仍无法访问，请参考 REMOTE_ACCESS_GUIDE.md 中的故障排查步骤`n" $Colors.Warning
}

# 脚本入口
if ($ShowHelp) {
    Show-Help
} else {
    Main
}

Write-ColorOutput "按任意键退出..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")