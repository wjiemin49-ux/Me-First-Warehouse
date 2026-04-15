param(
    [string]$MemoryRoot = "$env:USERPROFILE\memory",
    [switch]$Apply,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'

if (-not $Apply -and -not $DryRun) {
    $DryRun = $true
}

function Get-NormalizedContent {
    param(
        [Parameter(Mandatory)]
        [string]$Path
    )

    if (-not (Test-Path -LiteralPath $Path)) {
        return ''
    }

    (Get-Content -LiteralPath $Path -Raw -Encoding utf8) -replace "`r`n", "`n"
}

$insightsRoot = Join-Path $MemoryRoot '03_conversation_insights'
if (-not (Test-Path -LiteralPath $insightsRoot)) {
    throw "Conversation insights root does not exist: $insightsRoot"
}

$orphanLives = Get-ChildItem -LiteralPath $insightsRoot -Recurse -Filter '*_live.md' -File -ErrorAction SilentlyContinue |
    Where-Object {
        $canonicalPath = Join-Path $_.DirectoryName (('{0}.md' -f ($_.BaseName -replace '_live$', '')))
        -not (Test-Path -LiteralPath $canonicalPath)
    } |
    Sort-Object FullName

if ($orphanLives.Count -eq 0) {
    Write-Output 'No orphan live scratchpads found.'
    exit 0
}

foreach ($liveFile in $orphanLives) {
    $canonicalPath = Join-Path $liveFile.DirectoryName (('{0}.md' -f ($liveFile.BaseName -replace '_live$', '')))
    $canonicalName = [System.IO.Path]::GetFileNameWithoutExtension($canonicalPath)
    if ($canonicalName -notmatch '^(?<date>\d{4}-\d{2}-\d{2})_session_(?<number>\d{3})$') {
        throw "Unexpected orphan live scratchpad name: $($liveFile.FullName)"
    }

    $entryId = ('SESSION-{0}-{1}' -f ($matches.date -replace '-', ''), $matches.number)
    if ($DryRun) {
        Write-Output ('Would create canonical session: {0} <- {1}' -f $canonicalPath, $liveFile.FullName)
        continue
    }

    $liveContent = Get-NormalizedContent -Path $liveFile.FullName
    $normalizedLiveContent = $liveContent
    if ($normalizedLiveContent -notmatch '(?m)^## Meta\s*$') {
        $normalizedLiveContent = @"
# Live Scratchpad

## Meta

- session_entry_id: $entryId
- canonical_session_path: $canonicalPath
- last_consolidated_delta_id:
- status: active

## Delta Log

"@
    }

    if ($normalizedLiveContent -notmatch '(?m)^- session_entry_id:\s*') {
        $normalizedLiveContent = $normalizedLiveContent -replace '(?m)^## Meta\s*$', "## Meta`n`n- session_entry_id: $entryId"
    } else {
        $normalizedLiveContent = $normalizedLiveContent -replace '(?m)^- session_entry_id:\s*.*$', "- session_entry_id: $entryId"
    }

    if ($normalizedLiveContent -notmatch '(?m)^- canonical_session_path:\s*') {
        $normalizedLiveContent = $normalizedLiveContent -replace '(?m)^- session_entry_id:\s*.*$', ('$0' + "`n- canonical_session_path: $canonicalPath")
    } else {
        $normalizedLiveContent = $normalizedLiveContent -replace '(?m)^- canonical_session_path:\s*.*$', "- canonical_session_path: $canonicalPath"
    }

    if ($normalizedLiveContent -notmatch '(?m)^- last_consolidated_delta_id:\s*') {
        $normalizedLiveContent = $normalizedLiveContent -replace '(?m)^- canonical_session_path:\s*.*$', ('$0' + "`n- last_consolidated_delta_id:")
    }

    if ($normalizedLiveContent -notmatch '(?m)^- status:\s*') {
        $normalizedLiveContent = $normalizedLiveContent -replace '(?m)^- last_consolidated_delta_id:\s*.*$', ('$0' + "`n- status: active")
    }

    if ($normalizedLiveContent -ne $liveContent) {
        Set-Content -LiteralPath $liveFile.FullName -Value $normalizedLiveContent -Encoding utf8
    }

    $content = @"
# Repaired Session Insight

## Meta

- entry_id: $entryId
- date: $($matches.date)
- session_id: $entryId
- repair_note: Created automatically to restore pairing for an existing live scratchpad.
- linked_live_scratchpad: $($liveFile.FullName)

## Session Summary

- This canonical session file was backfilled to repair an orphan live scratchpad.
"@

    Set-Content -LiteralPath $canonicalPath -Value $content -Encoding utf8
    Write-Output ('Created canonical session: {0}' -f $canonicalPath)
}
