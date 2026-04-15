param(
    [string]$DateString = (Get-Date -Format 'yyyy-MM-dd'),
    [string]$MemoryRoot = "$env:USERPROFILE\memory",
    [string]$SkillRoot = (Split-Path -Parent $PSScriptRoot),
    [string]$SessionPath
)

$ErrorActionPreference = 'Stop'

function Invoke-SessionTemplate {
    param(
        [Parameter(Mandatory)]
        [string]$TemplatePath,
        [Parameter(Mandatory)]
        [hashtable]$Replacements
    )

    $content = Get-Content -LiteralPath $TemplatePath -Raw -Encoding utf8
    foreach ($key in $Replacements.Keys) {
        $content = $content.Replace($key, $Replacements[$key])
    }
    $content
}

if (-not $SessionPath) {
    $SessionPath = & (Join-Path $SkillRoot 'scripts\get-next-session-path.ps1') -DateString $DateString -MemoryRoot $MemoryRoot
}

$resolvedSessionPath = [System.IO.Path]::GetFullPath($SessionPath)
$livePath = & (Join-Path $SkillRoot 'scripts\get-live-scratchpad-path.ps1') -SessionPath $resolvedSessionPath
$resolvedLivePath = [System.IO.Path]::GetFullPath($livePath)

$sessionFileName = [System.IO.Path]::GetFileNameWithoutExtension($resolvedSessionPath)
if ($sessionFileName -notmatch '^(?<date>\d{4}-\d{2}-\d{2})_session_(?<number>\d{3})$') {
    throw "SessionPath must match YYYY-MM-DD_session_NNN.md. Got: $resolvedSessionPath"
}

$dateString = $matches.date
$sessionNumber = $matches.number
$entryId = ('SESSION-{0}-{1}' -f ($dateString -replace '-', ''), $sessionNumber)

$sessionDirectory = Split-Path -Parent $resolvedSessionPath
New-Item -ItemType Directory -Force -Path $sessionDirectory | Out-Null

$sessionTemplatePath = Join-Path $SkillRoot 'assets\templates\session-insight-template.md'
$liveTemplatePath = Join-Path $SkillRoot 'assets\templates\live-scratchpad-template.md'

if (-not (Test-Path -LiteralPath $resolvedSessionPath)) {
    $sessionContent = Invoke-SessionTemplate -TemplatePath $sessionTemplatePath -Replacements @{
        'SESSION-YYYYMMDD-NNN' = $entryId
        '- date:' = ('- date: {0}' -f $dateString)
        '- session_id:' = ('- session_id: {0}' -f $entryId)
    }
    Set-Content -LiteralPath $resolvedSessionPath -Value $sessionContent -Encoding utf8
}

if (-not (Test-Path -LiteralPath $resolvedLivePath)) {
    $liveContent = Invoke-SessionTemplate -TemplatePath $liveTemplatePath -Replacements @{
        'SESSION-YYYYMMDD-NNN' = $entryId
        '- canonical_session_path:' = ('- canonical_session_path: {0}' -f $resolvedSessionPath)
    }
    Set-Content -LiteralPath $resolvedLivePath -Value $liveContent -Encoding utf8
}

Write-Output ('SESSION={0}' -f $resolvedSessionPath)
Write-Output ('LIVE={0}' -f $resolvedLivePath)
