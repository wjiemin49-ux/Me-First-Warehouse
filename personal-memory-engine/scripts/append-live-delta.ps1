param(
    [Parameter(Mandatory)]
    [string]$LivePath,
    [Parameter(Mandatory)]
    [string]$Trigger,
    [Parameter(Mandatory)]
    [string]$ChangeType,
    [Parameter(Mandatory)]
    [string]$Summary,
    [Parameter(Mandatory)]
    [string]$CandidateTargets,
    [Parameter(Mandatory)]
    [string]$Sensitivity,
    [string]$Timestamp = (Get-Date -Format 'yyyy-MM-ddTHH:mm:ss')
)

$ErrorActionPreference = 'Stop'

$resolvedLivePath = [System.IO.Path]::GetFullPath($LivePath)
if (-not (Test-Path -LiteralPath $resolvedLivePath)) {
    throw "LivePath does not exist: $LivePath"
}

$liveFileName = [System.IO.Path]::GetFileNameWithoutExtension($resolvedLivePath)
if ($liveFileName -notmatch '^(?<date>\d{4}-\d{2}-\d{2})_session_(?<number>\d{3})_live$') {
    throw "LivePath must match YYYY-MM-DD_session_NNN_live.md. Got: $LivePath"
}

$dateToken = $matches.date -replace '-', ''
$sessionNumber = $matches.number
$rawContent = Get-Content -LiteralPath $resolvedLivePath -Raw -Encoding utf8

$existingIds = [regex]::Matches($rawContent, 'DELTA-\d{8}-\d{3}-(\d{3})') |
    ForEach-Object { [int]$_.Groups[1].Value }

$nextIndex = if ($existingIds.Count -gt 0) {
    ((($existingIds | Measure-Object -Maximum).Maximum) + 1)
} else {
    1
}

$deltaOrdinal = '{0:D3}' -f ([int]$nextIndex)
$deltaId = "DELTA-$dateToken-$sessionNumber-$deltaOrdinal"
$displayIndex = $nextIndex
$normalizedTargets = ($CandidateTargets -split '\s*,\s*' | Where-Object { $_ }) -join ', '

$deltaBlock = @"

### Delta $displayIndex

- delta_id: $deltaId
- timestamp: $Timestamp
- trigger: $Trigger
- change_type: $ChangeType
- summary: $Summary
- candidate_targets: $normalizedTargets
- sensitivity: $Sensitivity
- merge_status: pending
"@

Add-Content -LiteralPath $resolvedLivePath -Value $deltaBlock -Encoding utf8
Write-Output $deltaId
