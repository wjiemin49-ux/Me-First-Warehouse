param(
    [string]$ProjectRoot = "D:\me\jietu",
    [int]$LogTail = 40
)

$envPath = Join-Path $ProjectRoot ".env"
$appLog = Join-Path $ProjectRoot "logs\app.log"
$launcherLog = Join-Path $ProjectRoot "logs\launcher.log"
$dbPath = Join-Path $ProjectRoot "data\processed_records.db"

Write-Output "== Project Root =="
Write-Output $ProjectRoot

Write-Output ""
Write-Output "== .env =="
if (Test-Path $envPath) {
    Get-Content $envPath
} else {
    Write-Output "MISSING"
}

Write-Output ""
Write-Output "== Running main.py Processes =="
Get-CimInstance Win32_Process |
    Where-Object { $_.CommandLine -like "*main.py*" } |
    Select-Object ProcessId, Name, CommandLine

Write-Output ""
Write-Output "== Clipboard Image State =="
Add-Type -AssemblyName System.Windows.Forms
if ([System.Windows.Forms.Clipboard]::ContainsImage()) {
    Write-Output "Clipboard currently contains an image."
} else {
    Write-Output "Clipboard currently does not contain an image."
}

Write-Output ""
Write-Output "== Recent app.log =="
if (Test-Path $appLog) {
    Get-Content $appLog -Tail $LogTail
} else {
    Write-Output "MISSING"
}

Write-Output ""
Write-Output "== Recent launcher.log =="
if (Test-Path $launcherLog) {
    Get-Content $launcherLog -Tail $LogTail
} else {
    Write-Output "MISSING"
}

Write-Output ""
Write-Output "== Recent record count =="
if (Test-Path $dbPath) {
    @"
import sqlite3
conn = sqlite3.connect(r"$dbPath")
cur = conn.execute("SELECT COUNT(*) FROM screenshot_records")
print(cur.fetchone()[0])
conn.close()
"@ | python -
} else {
    Write-Output "MISSING"
}
