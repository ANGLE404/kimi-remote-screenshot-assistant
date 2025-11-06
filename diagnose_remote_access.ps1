# PowerShell脚本：SharedClipboard远程访问诊断工具
# 用途：快速诊断为什么无法进行远程访问
# 使用：直接运行此脚本（无需管理员权限）

param(
    [string]$ServerIP = "",
    [int]$ServerPort = 8088
)

$Colors = @{
    Success = 'Green'
    Error = 'Red'
    Warning = 'Yellow'
    Info = 'Cyan'
    Debug = 'Gray'
}

function Write-Section {
    param([string]$Title)
    Write-Host "`n" -NoNewline
    Write-Host "╔" + ("═" * ($Title.Length + 2)) + "╗"
    Write-Host "║ $Title ║"
    Write-Host "╚" + ("═" * ($Title.Length + 2)) + "╝" -ForegroundColor $Colors.Info
}

function Write-Test {
    param([string]$TestName, [string]$Status, [string]$Message = "")
    $statusColor = if ($Status -eq "✅") { $Colors.Success } else { $Colors.Error }
    Write-Host "  $Status $TestName" -ForegroundColor $statusColor
    if ($Message) {
        Write-Host "     └─ $Message" -ForegroundColor $Colors.Debug
    }
}

function Get-LocalIP {
    try {
        $hostname = [System.Net.Dns]::GetHostName()
        $addresses = [System.Net.Dns]::GetHostAddresses($hostname)
        $ipv4 = $addresses | Where-Object { $_.AddressFamily -eq 'InterNetwork' } | Select-Object -First 1
        return $ipv4.IPAddressToString
    }
    catch {
        return $null
    }
}

function Test-PortListening {
    param([int]$Port)
    try {
        $connections = netstat -ano 2>$null | Select-String ":$Port "
        if ($connections) {
            return $true
        }
        return $false
    }
    catch {
        return $false
    }
}

function Get-ProcessUsingPort {
    param([int]$Port)
    try {
        $output = netstat -ano | Select-String ":$Port " | Select-String "LISTENING"
        if ($output) {
            $parts = $output -split '\s+' | Where-Object { $_ -ne '' }
            $pid = $parts[-1]
            $process = Get-Process -Id $pid -ErrorAction SilentlyContinue
            if ($process) {
                return @{ PID = $pid; Name = $process.ProcessName }
            }
        }
        return $null
    }
    catch {
        return $null
    }
}

function Test-FirewallRule {
    param([int]$Port)
    try {
        $rule = Get-NetFirewallRule -DisplayName "*8088*" -ErrorAction SilentlyContinue
        if ($rule) {
            return @{ Exists = $true; Enabled = $rule.Enabled }
        }
        return @{ Exists = $false; Enabled = $false }
    }
    catch {
        return @{ Exists = $false; Enabled = $false }
    }
}

function Test-RemoteConnectivity {
    param([string]$IP, [int]$Port)
    try {
        $tcpClient = New-Object System.Net.Sockets.TcpClient
        $asyncResult = $tcpClient.BeginConnect($IP, $Port, $null, $null)
        $wait = $asyncResult.AsyncWaitHandle.WaitOne(2000, $false)
        
        if ($wait -and $tcpClient.Connected) {
            $tcpClient.Close()
            return $true
        }
        $tcpClient.Close()
        return $false
    }
    catch {
        return $false
    }
}

function Test-NetworkInterfaces {
    try {
        $adapters = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' }
        return $adapters
    }
    catch {
        return $null
    }
}

# 主诊断流程
Write-Host "
╔════════════════════════════════════════════════════════╗
║    SharedClipboard 远程访问诊断工具 v1.0              ║
╚════════════════════════════════════════════════════════╝
" -ForegroundColor $Colors.Info

Write-Host "本诊断工具将帮助您快速定位远程访问问题所在`n" -ForegroundColor $Colors.Warning

# 收集基本信息
Write-Section "1. 基本系统信息"

$hostname = [System.Net.Dns]::GetHostName()
$localIP = Get-LocalIP
$osInfo = [System.Runtime.InteropServices.RuntimeInformation]::OSDescription

Write-Host "  计算机名：$hostname"
Write-Host "  本地IP地址：$localIP"
Write-Host "  操作系统：$osInfo`n"

# 检查端口监听
Write-Section "2. 端口监听状态"

if (Test-PortListening -Port $ServerPort) {
    Write-Test "端口 $ServerPort" "✅" "正在监听"
    $proc = Get-ProcessUsingPort -Port $ServerPort
    if ($proc) {
        Write-Host "     进程：$($proc.Name) (PID: $($proc.PID))" -ForegroundColor $Colors.Debug
    }
} else {
    Write-Test "端口 $ServerPort" "❌" "未监听（应用可能未启动）"
}

# 检查防火墙规则
Write-Section "3. 防火墙配置"

$fwRule = Test-FirewallRule -Port $ServerPort

if ($fwRule.Exists) {
    if ($fwRule.Enabled) {
        Write-Test "防火墙规则" "✅" "已配置且已启用"
    } else {
        Write-Test "防火墙规则" "⚠️ " "已配置但被禁用"
    }
} else {
    Write-Test "防火墙规则" "❌" "未配置"
    Write-Host "`n  解决方案：运行 configure_firewall.ps1 脚本进行自动配置" -ForegroundColor $Colors.Warning
}

# 检查网络接口
Write-Section "4. 网络接口状态"

$adapters = Test-NetworkInterfaces
if ($adapters) {
    Write-Test "网络连接" "✅" "$($adapters.Count) 个活跃网络接口"
    foreach ($adapter in $adapters) {
        $config = Get-NetIPAddress -InterfaceIndex $adapter.ifIndex -AddressFamily IPv4 -ErrorAction SilentlyContinue
        if ($config) {
            Write-Host "     • $($adapter.Name): $($config.IPAddress)" -ForegroundColor $Colors.Debug
        }
    }
} else {
    Write-Test "网络连接" "❌" "无法获取网络信息"
}

# 连通性测试
Write-Section "5. 本地连通性测试"

$localConnected = Test-RemoteConnectivity -IP "127.0.0.1" -Port $ServerPort
if ($localConnected) {
    Write-Test "本地回环" "✅" "127.0.0.1:$ServerPort 可达"
} else {
    Write-Test "本地回环" "❌" "127.0.0.1:$ServerPort 不可达"
    Write-Host "     可能原因："
    Write-Host "     1. 应用程序未启动"
    Write-Host "     2. 应用程序启动失败"
    Write-Host "     3. 端口被占用" -ForegroundColor $Colors.Warning
}

if ($localIP) {
    $ipConnected = Test-RemoteConnectivity -IP $localIP -Port $ServerPort
    if ($ipConnected) {
        Write-Test "本地IP地址" "✅" "$localIP`:$ServerPort 可达"
    } else {
        Write-Test "本地IP地址" "❌" "$localIP`:$ServerPort 不可达"
        Write-Host "     可能原因：防火墙阻止（详见第3项）" -ForegroundColor $Colors.Warning
    }
}

# 诊断总结
Write-Section "6. 诊断总结与建议"

$issues = @()

if (-not (Test-PortListening -Port $ServerPort)) {
    $issues += "❌ 端口未监听 - 应用程序未启动或启动失败"
}

$fwRule = Test-FirewallRule -Port $ServerPort
if (-not $fwRule.Exists) {
    $issues += "❌ 防火墙规则缺失 - 需要配置允许规则"
} elseif (-not $fwRule.Enabled) {
    $issues += "⚠️ 防火墙规则已禁用 - 需要启用该规则"
}

if ($issues.Count -eq 0) {
    Write-Host "✅ 所有检查都已通过！远程访问应该可以正常工作。" -ForegroundColor $Colors.Success
    Write-Host "`n   如果仍然无法访问，请尝试：`n" -ForegroundColor $Colors.Info
    Write-Host "   1. 重启应用程序"
    Write-Host "   2. 重启计算机"
    Write-Host "   3. 检查网络连接"
    Write-Host "   4. 查看应用程序的错误日志"
} else {
    Write-Host "发现的问题：`n" -ForegroundColor $Colors.Error
    foreach ($issue in $issues) {
        Write-Host "   $issue"
    }
    Write-Host "`n建议的解决步骤：`n" -ForegroundColor $Colors.Warning
    
    if ($issues -join "`n" -like "*防火墙*") {
        Write-Host "   1. 运行防火墙配置脚本："
        Write-Host "      .\configure_firewall.ps1`n" -ForegroundColor $Colors.Info
    }
    
    if ($issues -join "`n" -like "*端口未监听*") {
        Write-Host "   2. 启动应用程序或检查启动日志"
        Write-Host "   3. 查看应用是否有错误消息`n" -ForegroundColor $Colors.Info
    }
}

# 高级诊断信息
Write-Section "7. 高级诊断信息"

Write-Host "  如需详细诊断，可运行以下命令：`n" -ForegroundColor $Colors.Info

$commands = @(
    "查看所有监听的端口：`n    netstat -ano | findstr LISTENING",
    "检查特定端口：`n    netstat -ano | findstr :$ServerPort",
    "查看防火墙规则：`n    netsh advfirewall firewall show rule name=all",
    "查看网络配置：`n    ipconfig /all",
    "测试远程连通性：`n    Test-NetConnection -ComputerName $localIP -Port $ServerPort",
    "查看系统日志：`n    Get-EventLog -LogName System -Newest 50"
)

foreach ($cmd in $commands) {
    Write-Host "  • $cmd`n" -ForegroundColor $Colors.Debug
}

# 文档推荐
Write-Section "8. 推荐阅读"

Write-Host "  • REMOTE_ACCESS_GUIDE.md - 完整的远程访问指南" -ForegroundColor $Colors.Info
Write-Host "  • REMOTE_ACCESS_UPDATES.md - 技术实现细节" -ForegroundColor $Colors.Info
Write-Host "  • 运行 configure_firewall.ps1 - 自动配置防火墙`n" -ForegroundColor $Colors.Info

Write-Host "诊断完成！按任意键退出..." -ForegroundColor $Colors.Info
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")