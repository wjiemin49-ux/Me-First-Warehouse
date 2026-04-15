$ErrorActionPreference = "Stop"

function Test-TcpPort {
    param(
        [int]$Port,
        [int]$TimeoutMs = 2000
    )

    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $async = $client.BeginConnect("127.0.0.1", $Port, $null, $null)
        if (-not $async.AsyncWaitHandle.WaitOne($TimeoutMs, $false)) {
            $client.Close()
            return $false
        }
        $client.EndConnect($async)
        $client.Close()
        return $true
    } catch {
        return $false
    }
}

function Get-ChromeDebugPort {
    $paths = @(
        (Join-Path $env:LOCALAPPDATA "Google\\Chrome\\User Data\\DevToolsActivePort"),
        (Join-Path $env:LOCALAPPDATA "Chromium\\User Data\\DevToolsActivePort")
    )

    foreach ($path in $paths) {
        if (-not (Test-Path $path)) {
            continue
        }

        try {
            $lines = Get-Content $path -ErrorAction Stop
            if ($lines.Count -gt 0) {
                $port = [int]$lines[0]
                if ($port -gt 0 -and $port -lt 65536 -and (Test-TcpPort -Port $port)) {
                    return $port
                }
            }
        } catch {
        }
    }

    foreach ($port in 9222, 9229, 9333) {
        if (Test-TcpPort -Port $port) {
            return $port
        }
    }

    return $null
}

function Test-ProxyReady {
    try {
        $response = Invoke-WebRequest -UseBasicParsing "http://127.0.0.1:3456/targets" -TimeoutSec 3
        return $response.Content.TrimStart().StartsWith("[")
    } catch {
        return $false
    }
}

$node = Get-Command node -ErrorAction SilentlyContinue
if (-not $node) {
    Write-Output "node: missing - 请安装 Node.js 22+"
    exit 1
}

$nodeVersion = (& node --version 2>$null).Trim()
$nodeMajor = [int](($nodeVersion -replace "^v", "").Split(".")[0])
if ($nodeMajor -ge 22) {
    Write-Output "node: ok ($nodeVersion)"
} else {
    Write-Output "node: warn ($nodeVersion, 建议升级到 22+)"
}

$chromePort = Get-ChromeDebugPort
if (-not $chromePort) {
    Write-Output "chrome: not connected - 请打开 chrome://inspect/#remote-debugging 并勾选 Allow remote debugging"
    exit 1
}
Write-Output "chrome: ok (port $chromePort)"

if (Test-ProxyReady) {
    Write-Output "proxy: ready"
    exit 0
}

Write-Output "proxy: connecting..."
$proxyScript = Join-Path $PSScriptRoot "cdp-proxy.mjs"
$existingProxy = Get-CimInstance Win32_Process -Filter "name = 'node.exe'" |
    Where-Object { $_.CommandLine -like "*cdp-proxy.mjs*" }

if (-not $existingProxy) {
    Start-Process -FilePath node -ArgumentList @($proxyScript) -WindowStyle Hidden | Out-Null
}

Start-Sleep -Seconds 2
for ($i = 1; $i -le 15; $i++) {
    if (Test-ProxyReady) {
        Write-Output "proxy: ready"
        exit 0
    }

    if ($i -eq 1) {
        Write-Output "提示: 如果 Chrome 弹出授权框，请点击允许后稍等..."
    }

    Start-Sleep -Seconds 2
}

Write-Output "proxy: timeout - 请检查 Chrome 远程调试设置"
exit 1
