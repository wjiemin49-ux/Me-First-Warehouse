param(
    [string]$SkillRoot = (Split-Path -Parent $PSScriptRoot),
    [switch]$KeepTemp
)

$ErrorActionPreference = 'Stop'

function New-RequiredFile {
    param(
        [Parameter(Mandatory)]
        [string]$Path,
        [string]$Content = "# placeholder`n"
    )

    $parent = Split-Path -Parent $Path
    if ($parent) {
        New-Item -ItemType Directory -Force -Path $parent | Out-Null
    }
    Set-Content -LiteralPath $Path -Value $Content -Encoding utf8
}

function Invoke-Validator {
    param(
        [Parameter(Mandatory)]
        [string]$MemoryRoot,
        [Parameter(Mandatory)]
        [string]$SkillRoot
    )

    $validatorPath = Join-Path $SkillRoot 'scripts\validate-memory-layout.ps1'
    $output = & powershell.exe -NoProfile -File $validatorPath -MemoryRoot $MemoryRoot -SkillRoot $SkillRoot 2>&1
    [pscustomobject]@{
        ExitCode = $LASTEXITCODE
        Output = ($output | Out-String).Trim()
    }
}

function Invoke-SkillScript {
    param(
        [Parameter(Mandatory)]
        [string]$ScriptName,
        [string[]]$Arguments = @()
    )

    $scriptPath = Join-Path $SkillRoot "scripts\$ScriptName"
    $output = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $scriptPath @Arguments 2>&1
    [pscustomobject]@{
        ExitCode = $LASTEXITCODE
        Output = ($output | Out-String).Trim()
    }
}

$tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("personal-memory-engine-double-layer-" + [guid]::NewGuid().ToString('N'))

try {
    $requiredFiles = @(
        '00_system\memory_protocol.md',
        '00_system\update_rules.md',
        '00_system\dimension_definitions.md',
        '01_profile\master_profile.md',
        '01_profile\life_ledger.md',
        '01_profile\collaboration_preferences.md',
        '04_methodologies\workflow_patterns.md',
        '05_philosophy\abstract_principles.md',
        '06_evidence_index\trait_evidence_index.md',
        '08_workflow_diagnostics\recurring_workflow_issues.md',
        '10_sensitive\finance_sensitive.md',
        '10_sensitive\relationships_sensitive.md',
        '10_sensitive\privacy_sensitive.md',
        '10_sensitive\vulnerability_sensitive.md'
    )

    foreach ($relativePath in $requiredFiles) {
        New-RequiredFile -Path (Join-Path $tempRoot $relativePath)
    }

    $dateString = '2026-04-03'
    $expectedSession1 = Join-Path $tempRoot '03_conversation_insights\2026\2026-04-03_session_001.md'
    $session1 = & (Join-Path $SkillRoot 'scripts\get-next-session-path.ps1') -DateString $dateString -MemoryRoot $tempRoot
    if ($session1 -ne $expectedSession1) {
        throw "Expected first canonical session path '$expectedSession1' but got '$session1'."
    }

    New-RequiredFile -Path $session1 -Content "# Session Insight`n"

    $expectedSession2 = Join-Path $tempRoot '03_conversation_insights\2026\2026-04-03_session_002.md'
    $session2 = & (Join-Path $SkillRoot 'scripts\get-next-session-path.ps1') -DateString $dateString -MemoryRoot $tempRoot
    if ($session2 -ne $expectedSession2) {
        throw "Expected second canonical session path '$expectedSession2' but got '$session2'."
    }

    $expectedLivePath = Join-Path $tempRoot '03_conversation_insights\2026\2026-04-03_session_001_live.md'
    $livePath = & (Join-Path $SkillRoot 'scripts\get-live-scratchpad-path.ps1') -SessionPath $session1
    if ($livePath -ne $expectedLivePath) {
        throw "Expected live scratchpad path '$expectedLivePath' but got '$livePath'."
    }

    $liveTemplatePath = Join-Path $SkillRoot 'assets\templates\live-scratchpad-template.md'
    if (-not (Test-Path -LiteralPath $liveTemplatePath)) {
        throw "Expected live scratchpad template '$liveTemplatePath' to exist."
    }

    $validatorBeforeLive = Invoke-Validator -MemoryRoot $tempRoot -SkillRoot $SkillRoot
    if ($validatorBeforeLive.ExitCode -ne 0) {
        throw "Validator should pass without any live scratchpad files. Output: $($validatorBeforeLive.Output)"
    }

    $baselinePairOutput = Invoke-SkillScript -ScriptName 'ensure-session-pair.ps1' -Arguments @(
        '-SessionPath', $session1,
        '-MemoryRoot', $tempRoot,
        '-SkillRoot', $SkillRoot
    )
    if ($baselinePairOutput.ExitCode -ne 0) {
        throw "ensure-session-pair.ps1 should create the baseline session pair. Output: $($baselinePairOutput.Output)"
    }

    $validatorWithPair = Invoke-Validator -MemoryRoot $tempRoot -SkillRoot $SkillRoot
    if ($validatorWithPair.ExitCode -ne 0) {
        throw "Validator should pass with a paired live scratchpad. Output: $($validatorWithPair.Output)"
    }

    $orphanLivePath = Join-Path $tempRoot '03_conversation_insights\2026\2026-04-03_session_999_live.md'
    New-RequiredFile -Path $orphanLivePath -Content "# Orphan Live Scratchpad`n"

    $validatorWithOrphan = Invoke-Validator -MemoryRoot $tempRoot -SkillRoot $SkillRoot
    if ($validatorWithOrphan.ExitCode -eq 0) {
        throw 'Validator should fail when a live scratchpad has no paired canonical session.'
    }

    $pairOutput = Invoke-SkillScript -ScriptName 'ensure-session-pair.ps1' -Arguments @(
        '-DateString', $dateString,
        '-MemoryRoot', $tempRoot,
        '-SkillRoot', $SkillRoot
    )
    if ($pairOutput.ExitCode -ne 0) {
        throw "ensure-session-pair.ps1 should create a session pair. Output: $($pairOutput.Output)"
    }

    $createdSession = ($pairOutput.Output -split "`r?`n" | Where-Object { $_ -like 'SESSION=*' }) -replace '^SESSION=', ''
    $createdLive = ($pairOutput.Output -split "`r?`n" | Where-Object { $_ -like 'LIVE=*' }) -replace '^LIVE=', ''
    if (-not (Test-Path -LiteralPath $createdSession)) {
        throw "ensure-session-pair.ps1 did not create canonical session '$createdSession'."
    }
    if (-not (Test-Path -LiteralPath $createdLive)) {
        throw "ensure-session-pair.ps1 did not create live scratchpad '$createdLive'."
    }

    $sessionContentBefore = Get-Content -LiteralPath $createdSession -Raw
    $pairOutputAgain = Invoke-SkillScript -ScriptName 'ensure-session-pair.ps1' -Arguments @(
        '-SessionPath', $createdSession,
        '-MemoryRoot', $tempRoot,
        '-SkillRoot', $SkillRoot
    )
    if ($pairOutputAgain.ExitCode -ne 0) {
        throw "ensure-session-pair.ps1 should reuse an explicit session pair. Output: $($pairOutputAgain.Output)"
    }
    $sessionContentAfter = Get-Content -LiteralPath $createdSession -Raw
    if ($sessionContentBefore -ne $sessionContentAfter) {
        throw 'ensure-session-pair.ps1 should not overwrite an existing canonical session.'
    }

    $appendOutput1 = Invoke-SkillScript -ScriptName 'append-live-delta.ps1' -Arguments @(
        '-LivePath', $createdLive,
        '-Trigger', 'test trigger one',
        '-ChangeType', 'test_change',
        '-Summary', 'first summary',
        '-CandidateTargets', 'target-a.md,target-b.md',
        '-Sensitivity', 'non_sensitive',
        '-Timestamp', '2026-04-03T10:00:00'
    )
    if ($appendOutput1.ExitCode -ne 0 -or $appendOutput1.Output -notmatch 'DELTA-20260403-\d{3}-001') {
        throw "append-live-delta.ps1 should append first delta. Output: $($appendOutput1.Output)"
    }

    $appendOutput2 = Invoke-SkillScript -ScriptName 'append-live-delta.ps1' -Arguments @(
        '-LivePath', $createdLive,
        '-Trigger', 'test trigger two',
        '-ChangeType', 'test_change',
        '-Summary', 'second summary',
        '-CandidateTargets', 'target-c.md',
        '-Sensitivity', 'non_sensitive',
        '-Timestamp', '2026-04-03T10:05:00'
    )
    if ($appendOutput2.ExitCode -ne 0 -or $appendOutput2.Output -notmatch 'DELTA-20260403-\d{3}-002') {
        throw "append-live-delta.ps1 should append second delta with incremented id. Output: $($appendOutput2.Output)"
    }

    $inspectOutput = Invoke-SkillScript -ScriptName 'inspect-live-deltas.ps1' -Arguments @(
        '-LivePath', $createdLive
    )
    if ($inspectOutput.ExitCode -ne 0 -or $inspectOutput.Output -notmatch 'Pending deltas: 2') {
        throw "inspect-live-deltas.ps1 should report two pending deltas. Output: $($inspectOutput.Output)"
    }

    $repairDryRun = Invoke-SkillScript -ScriptName 'repair-orphan-live-scratchpads.ps1' -Arguments @(
        '-MemoryRoot', $tempRoot,
        '-DryRun'
    )
    if ($repairDryRun.ExitCode -ne 0 -or $repairDryRun.Output -notmatch 'Would create canonical session') {
        throw "repair-orphan-live-scratchpads.ps1 -DryRun should list repair actions. Output: $($repairDryRun.Output)"
    }
    if (Test-Path -LiteralPath $orphanLivePath.Replace('_live.md', '.md')) {
        throw 'repair-orphan-live-scratchpads.ps1 -DryRun should not create canonical files.'
    }

    $backfillDryRun = Invoke-SkillScript -ScriptName 'backfill-live-scratchpad-meta.ps1' -Arguments @(
        '-MemoryRoot', $tempRoot,
        '-DryRun'
    )
    if ($backfillDryRun.ExitCode -ne 0) {
        throw "backfill-live-scratchpad-meta.ps1 -DryRun should complete successfully. Output: $($backfillDryRun.Output)"
    }

    $repairApply = Invoke-SkillScript -ScriptName 'repair-orphan-live-scratchpads.ps1' -Arguments @(
        '-MemoryRoot', $tempRoot,
        '-Apply'
    )
    if ($repairApply.ExitCode -ne 0 -or $repairApply.Output -notmatch 'Created canonical session') {
        throw "repair-orphan-live-scratchpads.ps1 -Apply should create canonical files. Output: $($repairApply.Output)"
    }
    if (-not (Test-Path -LiteralPath $orphanLivePath.Replace('_live.md', '.md'))) {
        throw 'repair-orphan-live-scratchpads.ps1 -Apply did not create the paired canonical file.'
    }

    $validatorAfterRepair = Invoke-Validator -MemoryRoot $tempRoot -SkillRoot $SkillRoot
    if ($validatorAfterRepair.ExitCode -ne 0) {
        throw "Validator should pass after orphan repair. Output: $($validatorAfterRepair.Output)"
    }

    Write-Output 'Double-layer memory dry-run checks passed.'
}
finally {
    if (-not $KeepTemp -and (Test-Path -LiteralPath $tempRoot)) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force
    }
}
