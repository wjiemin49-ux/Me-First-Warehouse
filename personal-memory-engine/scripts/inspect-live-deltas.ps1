param(
    [Parameter(Mandatory)]
    [string]$LivePath
)

$ErrorActionPreference = 'Stop'

$resolvedLivePath = [System.IO.Path]::GetFullPath($LivePath)
if (-not (Test-Path -LiteralPath $resolvedLivePath)) {
    throw "LivePath does not exist: $LivePath"
}

$content = Get-Content -LiteralPath $resolvedLivePath -Raw -Encoding utf8
$normalizedContent = $content -replace "`r`n", "`n"
$pendingCount = [regex]::Matches($normalizedContent, '(?m)^- merge_status:[ \t]*pending[ \t]*$').Count
$missingFields = @()
$requiredFields = @('delta_id', 'timestamp', 'trigger', 'change_type', 'summary', 'candidate_targets', 'sensitivity', 'merge_status')

$sections = [regex]::Split($normalizedContent, '(?m)^### Delta \d+\s*$') | Select-Object -Skip 1
foreach ($section in $sections) {
    foreach ($field in $requiredFields) {
        if ($section -notmatch ("(?m)^- {0}:" -f [regex]::Escape($field))) {
            $missingFields += $field
        }
    }
}

$candidateTargets = [regex]::Matches($normalizedContent, '(?m)^- candidate_targets:[ \t]*(.*)$') |
    ForEach-Object { $_.Groups[1].Value.Trim() } |
    Where-Object { $_ } |
    Select-Object -Unique

$shouldReview = if ($pendingCount -ge 3) { 'yes' } else { 'no' }

Write-Output ('Live scratchpad: {0}' -f $resolvedLivePath)
Write-Output ('Pending deltas: {0}' -f $pendingCount)
Write-Output ('Consolidation review recommended: {0}' -f $shouldReview)
if ($candidateTargets.Count -gt 0) {
    Write-Output ('Candidate targets: {0}' -f ($candidateTargets -join ' | '))
}
if ($missingFields.Count -gt 0) {
    Write-Output ('Missing fields: {0}' -f (($missingFields | Sort-Object -Unique) -join ', '))
} else {
    Write-Output 'Missing fields: none'
}
