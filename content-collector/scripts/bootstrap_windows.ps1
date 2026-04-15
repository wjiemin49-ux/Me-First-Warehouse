param(
    [string]$AppToken = "",
    [string]$TableId = "",
    [string]$UserAccessToken = "",
    [switch]$SkipOcrInstall
)

$ErrorActionPreference = "Stop"

function Set-UserEnvVar {
    param(
        [Parameter(Mandatory = $true)][string]$Name,
        [Parameter(Mandatory = $false)][string]$Value
    )

    if ([string]::IsNullOrWhiteSpace($Value)) {
        $existing = [Environment]::GetEnvironmentVariable($Name, "User")
        if ([string]::IsNullOrWhiteSpace($existing)) {
            Write-Warning "$Name is not set yet."
        }
        else {
            Set-Item -Path "Env:$Name" -Value $existing
            Write-Host "$Name already exists in user environment."
        }
        return
    }

    [Environment]::SetEnvironmentVariable($Name, $Value, "User")
    Set-Item -Path "Env:$Name" -Value $Value
    Write-Host "Persisted $Name to the user environment."
}

function Add-ToUserPath {
    param([Parameter(Mandatory = $true)][string]$Entry)

    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $parts = @()
    if ($userPath) {
        $parts = $userPath.Split(';', [System.StringSplitOptions]::RemoveEmptyEntries)
    }
    if ($parts -contains $Entry) {
        return
    }
    $updated = @($parts + $Entry) -join ';'
    [Environment]::SetEnvironmentVariable("Path", $updated, "User")
    if (-not ($env:Path.Split(';', [System.StringSplitOptions]::RemoveEmptyEntries) -contains $Entry)) {
        $env:Path = "$env:Path;$Entry"
    }
    Write-Host "Added to user PATH: $Entry"
}

function Find-TesseractBinary {
    $command = Get-Command tesseract -ErrorAction SilentlyContinue
    if ($command) {
        return $command.Source
    }

    $candidates = @(
        "C:\Program Files\Tesseract-OCR\tesseract.exe",
        "C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        "$HOME\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"
    )

    foreach ($candidate in $candidates) {
        if (Test-Path $candidate) {
            return $candidate
        }
    }

    return $null
}

function Wait-ForTesseractBinary {
    param([int]$Seconds = 30)

    for ($i = 0; $i -lt $Seconds; $i++) {
        $binary = Find-TesseractBinary
        if ($binary) {
            return $binary
        }
        Start-Sleep -Seconds 1
    }

    return $null
}

function Get-UserTessdataDir {
    $dir = Join-Path $HOME "AppData\Local\Tesseract-OCR\tessdata"
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
    return $dir
}

function Ensure-TesseractInstalled {
    $existing = Find-TesseractBinary
    if ($existing) {
        Add-ToUserPath -Entry (Split-Path $existing -Parent)
        Write-Host "Tesseract already available: $existing"
        return $existing
    }

    Write-Host "Installing Tesseract with winget..."
    winget install --id tesseract-ocr.tesseract --accept-package-agreements --accept-source-agreements --silent

    $binary = Wait-ForTesseractBinary -Seconds 45
    if (-not $binary) {
        throw "Tesseract installation finished but the binary was not found."
    }

    Add-ToUserPath -Entry (Split-Path $binary -Parent)
    return $binary
}

function Ensure-TesseractLanguage {
    param(
        [Parameter(Mandatory = $true)][string]$Binary,
        [Parameter(Mandatory = $true)][string]$LanguageCode
    )

    $userTessdata = Get-UserTessdataDir
    Set-UserEnvVar -Name "TESSDATA_PREFIX" -Value $userTessdata

    $langOutput = & $Binary --list-langs --tessdata-dir $userTessdata 2>$null
    if ($langOutput -match "(?m)^$LanguageCode$") {
        Write-Host "Tesseract language already available: $LanguageCode"
        return
    }

    $destination = Join-Path $userTessdata "$LanguageCode.traineddata"
    $sourceUrl = "https://github.com/tesseract-ocr/tessdata_fast/raw/main/$LanguageCode.traineddata"

    Write-Host "Downloading Tesseract language pack: $LanguageCode"
    Invoke-WebRequest -Uri $sourceUrl -OutFile $destination
}

Set-UserEnvVar -Name "FEISHU_BITABLE_APP_TOKEN" -Value $AppToken
Set-UserEnvVar -Name "FEISHU_BITABLE_TABLE_ID" -Value $TableId
Set-UserEnvVar -Name "FEISHU_USER_ACCESS_TOKEN" -Value $UserAccessToken

if (-not $SkipOcrInstall) {
    $tesseractBinary = Ensure-TesseractInstalled
    Ensure-TesseractLanguage -Binary $tesseractBinary -LanguageCode "chi_sim"
    Ensure-TesseractLanguage -Binary $tesseractBinary -LanguageCode "eng"

    Write-Host "Installing Python OCR dependencies..."
    python -m pip install --user pytesseract Pillow
}

Write-Host "Running OCR self-check..."
python "$PSScriptRoot\ocr_image.py" --self-check

$currentAppToken = $env:FEISHU_BITABLE_APP_TOKEN
$currentTableId = $env:FEISHU_BITABLE_TABLE_ID
$currentUserToken = $env:FEISHU_USER_ACCESS_TOKEN
if (-not [string]::IsNullOrWhiteSpace($currentAppToken) -and -not [string]::IsNullOrWhiteSpace($currentTableId) -and -not [string]::IsNullOrWhiteSpace($currentUserToken)) {
    Write-Host "Running Feishu Bitable validation..."
    python "$PSScriptRoot\save_to_bitable.py" --validate-config
}
else {
    Write-Host "Skipping Feishu validation because one or more Feishu env vars are still missing."
}

Write-Host ""
Write-Host "Bootstrap finished. Restart Codex or open a new terminal to pick up persisted environment variables."
