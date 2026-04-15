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

    (Get-Content -LiteralPath $Path -Raw -Encoding utf8) -replace "`r`n", "`n"
}

function Build-MetaHeader {
    param(
        [Parameter(Mandatory)]
        [string]$EntryId,
        [Parameter(Mandatory)]
        [string]$CanonicalPath
    )

@"
# Live Scratchpad

## Meta

- session_entry_id: $EntryId
- canonical_session_path: $CanonicalPath
- last_consolidated_delta_id:
- status: active

"@
}

$insightsRoot = Join-Path $MemoryRoot '03_conversation_insights'
if (-not (Test-Path -LiteralPath $insightsRoot)) {
    throw "Conversation insights root does not exist: $insightsRoot"
}

$liveFiles = Get-ChildItem -LiteralPath $insightsRoot -Recurse -Filter '*_live.md' -File -ErrorAction SilentlyContinue | Sort-Object FullName
foreach ($liveFile in $liveFiles) {
    $canonicalPath = Join-Path $liveFile.DirectoryName (('{0}.md' -f ($liveFile.BaseName -replace '_live$', '')))
    if ($liveFile.BaseName -notmatch '^(?<date>\d{4}-\d{2}-\d{2})_session_(?<number>\d{3})_live$') {
        continue
    }

    $entryId = 'SESSION-{0}-{1}' -f ($matches.date -replace '-', ''), $matches.number
    $content = Get-NormalizedContent -Path $liveFile.FullName
    $updated = $content

    $needsSessionEntryId = $content -notmatch '(?m)^- session_entry_id:\s*' -and $content -notmatch '(?m)^- session_id:\s*`?SESSION-\d{8}-\d{3}`?\s*$'
    $needsCanonical = $content -notmatch '(?m)^- canonical_session_path:\s*' -and $content -notmatch '(?m)^- session_path:\s*'
    $needsMetaHeader = $content -notmatch '(?m)^## Meta\s*$'

    if (-not ($needsSessionEntryId -or $needsCanonical -or $needsMetaHeader)) {
        continue
    }

    if ($needsMetaHeader) {
        $updated = (Build-MetaHeader -EntryId $entryId -CanonicalPath $canonicalPath) + $content
    }

    if ($updated -match '(?m)^- session_id:\s*`?SESSION-\d{8}-\d{3}`?\s*$') {
        $updated = $updated -replace '(?m)^- session_id:\s*`?SESSION-\d{8}-\d{3}`?\s*$', "- session_entry_id: $entryId"
    } elseif ($updated -notmatch '(?m)^- session_entry_id:\s*') {
        $updated = $updated -replace '(?m)^## Meta\s*$', "## Meta`n`n- session_entry_id: $entryId"
    }

    if ($updated -match '(?m)^- session_path:\s*`?.+?`?\s*$') {
        $updated = $updated -replace '(?m)^- session_path:\s*`?.+?`?\s*$', "- canonical_session_path: $canonicalPath"
    } elseif ($updated -notmatch '(?m)^- canonical_session_path:\s*') {
        $updated = $updated -replace '(?m)^- session_entry_id:\s*.*$', ('$0' + "`n- canonical_session_path: $canonicalPath")
    }

    if ($updated -notmatch '(?m)^- last_consolidated_delta_id:\s*') {
        $updated = $updated -replace '(?m)^- canonical_session_path:\s*.*$', ('$0' + "`n- last_consolidated_delta_id:")
    }

    if ($updated -notmatch '(?m)^- status:\s*') {
        $updated = $updated -replace '(?m)^- last_consolidated_delta_id:\s*.*$', ('$0' + "`n- status: active")
    }

    if ($DryRun) {
        Write-Output ('Would backfill live scratchpad meta: {0}' -f $liveFile.FullName)
        continue
    }

    Set-Content -LiteralPath $liveFile.FullName -Value $updated -Encoding utf8
    Write-Output ('Backfilled live scratchpad meta: {0}' -f $liveFile.FullName)
}
