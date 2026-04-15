param(
    [string]$MemoryRoot = "$env:USERPROFILE\\memory",
    [string]$SkillRoot = "$env:USERPROFILE\\.agents\\skills\\personal-memory-engine",
    [switch]$Strict
)

$ErrorActionPreference = 'Stop'

function Get-NormalizedContent {
    param(
        [Parameter(Mandatory)]
        [string]$Path
    )

    (Get-Content -LiteralPath $Path -Raw -Encoding utf8) -replace "`r`n", "`n"
}

function Get-LiveSessionMetadata {
    param(
        [Parameter(Mandatory)]
        [string]$LivePath,
        [Parameter(Mandatory)]
        [string]$LiveContent,
        [Parameter(Mandatory)]
        [string]$CanonicalPath
    )

    $metadata = [ordered]@{
        SessionEntryId = $null
        CanonicalSessionPath = $null
    }

    if ($LiveContent -match '(?m)^- session_entry_id:\s*`?(SESSION-\d{8}-\d{3})`?\s*$') {
        $metadata.SessionEntryId = $matches[1]
    } elseif ($LiveContent -match '(?m)^- session_id:\s*`?(SESSION-\d{8}-\d{3})`?\s*$') {
        $metadata.SessionEntryId = $matches[1]
    } elseif ($LivePath -match '(?<date>\d{4}-\d{2}-\d{2})_session_(?<number>\d{3})_live\.md$') {
        $metadata.SessionEntryId = 'SESSION-{0}-{1}' -f ($matches.date -replace '-', ''), $matches.number
    }

    if ($LiveContent -match '(?m)^- canonical_session_path:\s*`?(.+?)`?\s*$') {
        $metadata.CanonicalSessionPath = $matches[1]
    } elseif ($LiveContent -match '(?m)^- session_path:\s*`?(.+?)`?\s*$') {
        $metadata.CanonicalSessionPath = $matches[1]
    } else {
        $metadata.CanonicalSessionPath = $CanonicalPath
    }

    [pscustomobject]$metadata
}

function Get-DeltaBlocks {
    param(
        [Parameter(Mandatory)]
        [string]$LiveContent
    )

    $lines = $LiveContent -split "`n"
    $blocks = @()
    $currentFormat = $null
    $currentDeltaId = $null
    $currentLines = @()

    function Flush-Block {
        if ($currentFormat) {
            $script:blocks += [pscustomobject]@{
                Format = $currentFormat
                DeltaId = $currentDeltaId
                Body = ($currentLines -join "`n").Trim()
            }
        }
        $script:currentFormat = $null
        $script:currentDeltaId = $null
        $script:currentLines = @()
    }

    foreach ($line in $lines) {
        $trimmed = $line.TrimEnd()
        $clean = $trimmed.Trim()

        $newFormat = $null
        $newDeltaId = $null
        if ($clean -match '^###\s+(DELTA-[^\s`]+)\s*$') {
            $newFormat = 'header_delta_id'
            $newDeltaId = $matches[1]
        } elseif ($clean -match '^###\s+Delta\s+\d+\s*$') {
            $newFormat = 'numbered_header'
        } elseif ($clean -match '^(?:##|-)\s*delta_id:\s*`?([^`]+?)`?\s*$') {
            $newFormat = 'inline_delta_id'
            $newDeltaId = $matches[1].Trim()
        }

        if ($newFormat) {
            Flush-Block
            $script:currentFormat = $newFormat
            $script:currentDeltaId = $newDeltaId
            if ($newFormat -eq 'inline_delta_id') {
                $script:currentLines += $clean
            }
            continue
        }

        if ($currentFormat) {
            $script:currentLines += $trimmed
        }
    }

    Flush-Block
    return @($blocks)
}

function Get-DeltaFieldValue {
    param(
        [Parameter(Mandatory)]
        [string]$Body,
        [Parameter(Mandatory)]
        [string]$Field
    )

    if ($Body -match ("(?mi)^\s*-?\s*{0}:\s*`?([^`].*?)`?\s*$" -f [regex]::Escape($Field))) {
        return $matches[1].Trim()
    }

    return $null
}

function Add-Warning {
    param(
        [Parameter(Mandatory)]
        [string]$Message
    )

    $script:warnings += $Message
}

function Add-Error {
    param(
        [Parameter(Mandatory)]
        [string]$Message
    )

    $script:errors += $Message
}

$errors = @()
$warnings = @()

$requiredPaths = @(
    (Join-Path $MemoryRoot '00_system\\memory_protocol.md'),
    (Join-Path $MemoryRoot '00_system\\update_rules.md'),
    (Join-Path $MemoryRoot '00_system\\dimension_definitions.md'),
    (Join-Path $MemoryRoot '01_profile\\master_profile.md'),
    (Join-Path $MemoryRoot '01_profile\\life_ledger.md'),
    (Join-Path $MemoryRoot '01_profile\\collaboration_preferences.md'),
    (Join-Path $MemoryRoot '04_methodologies\\workflow_patterns.md'),
    (Join-Path $MemoryRoot '05_philosophy\\abstract_principles.md'),
    (Join-Path $MemoryRoot '06_evidence_index\\trait_evidence_index.md'),
    (Join-Path $MemoryRoot '08_workflow_diagnostics\\recurring_workflow_issues.md'),
    (Join-Path $MemoryRoot '10_sensitive\\finance_sensitive.md'),
    (Join-Path $MemoryRoot '10_sensitive\\relationships_sensitive.md'),
    (Join-Path $MemoryRoot '10_sensitive\\privacy_sensitive.md'),
    (Join-Path $MemoryRoot '10_sensitive\\vulnerability_sensitive.md'),
    (Join-Path $SkillRoot 'SKILL.md'),
    (Join-Path $SkillRoot 'references\\protocol.md'),
    (Join-Path $SkillRoot 'references\\file-layout.md'),
    (Join-Path $SkillRoot 'references\\update-rules.md'),
    (Join-Path $SkillRoot 'scripts\\ensure-session-pair.ps1'),
    (Join-Path $SkillRoot 'scripts\\append-live-delta.ps1'),
    (Join-Path $SkillRoot 'scripts\\repair-orphan-live-scratchpads.ps1'),
    (Join-Path $SkillRoot 'scripts\\inspect-live-deltas.ps1'),
    (Join-Path $SkillRoot 'scripts\\backfill-live-scratchpad-meta.ps1'),
    (Join-Path $SkillRoot 'scripts\\get-live-scratchpad-path.ps1'),
    (Join-Path $SkillRoot 'assets\\templates\\session-insight-template.md'),
    (Join-Path $SkillRoot 'assets\\templates\\live-scratchpad-template.md'),
    (Join-Path $SkillRoot 'assets\\templates\\phase-sampler-template.md')
)

foreach ($path in $requiredPaths) {
    if (-not (Test-Path -LiteralPath $path)) {
        Add-Error "Missing path: $path"
    }
}

$conversationInsightsRoot = Join-Path $MemoryRoot '03_conversation_insights'

if (Test-Path -LiteralPath $conversationInsightsRoot) {
    Get-ChildItem -LiteralPath $conversationInsightsRoot -Recurse -Filter '*_live.md' -File -ErrorAction SilentlyContinue |
        ForEach-Object {
            $canonicalFileName = ('{0}.md' -f ($_.BaseName -replace '_live$', ''))
            $canonicalPath = Join-Path $_.DirectoryName $canonicalFileName

            if (-not (Test-Path -LiteralPath $canonicalPath)) {
                Add-Error "Orphan live scratchpad: $($_.FullName)"
                return
            }

            $liveContent = Get-NormalizedContent -Path $_.FullName
            $canonicalContent = Get-NormalizedContent -Path $canonicalPath
            $liveMetadata = Get-LiveSessionMetadata -LivePath $_.FullName -LiveContent $liveContent -CanonicalPath $canonicalPath

            if (-not $liveMetadata.CanonicalSessionPath) {
                Add-Error "Missing canonical_session_path in live scratchpad: $($_.FullName)"
            } else {
                $declaredCanonicalPath = $liveMetadata.CanonicalSessionPath.Trim('`')
                if ([System.IO.Path]::GetFullPath($declaredCanonicalPath) -ne [System.IO.Path]::GetFullPath($canonicalPath)) {
                    Add-Error "Live scratchpad canonical_session_path mismatch: $($_.FullName)"
                }
            }

            if (-not $liveMetadata.SessionEntryId) {
                Add-Error "Missing or invalid session_entry_id in live scratchpad: $($_.FullName)"
            } else {
                $liveEntryId = $liveMetadata.SessionEntryId
                if ($canonicalContent -match '(?m)^- entry_id:\s*(SESSION-\d{8}-\d{3})\s*$') {
                    if ($matches[1] -ne $liveEntryId) {
                        Add-Error "Session entry mismatch between canonical and live file: $($_.FullName)"
                    }
                } else {
                    Add-Warning "Canonical session missing entry_id: $canonicalPath"
                }
            }

            $liveSections = Get-DeltaBlocks -LiveContent $liveContent
            $requiredFields = @('delta_id', 'timestamp', 'trigger', 'change_type', 'summary', 'candidate_targets', 'sensitivity', 'merge_status')
            $seenDeltaOrdinals = @()
            $hasOnlyStandardDeltaIds = $true
            foreach ($section in $liveSections) {
                $sectionBody = $section.Body
                $deltaId = if ($section.DeltaId) { $section.DeltaId } else { Get-DeltaFieldValue -Body $sectionBody -Field 'delta_id' }
                if (-not $deltaId) {
                    Add-Error "Missing delta_id in live scratchpad: $($_.FullName)"
                    continue
                }

                foreach ($field in $requiredFields) {
                    if ($field -eq 'delta_id') {
                        continue
                    }

                    if (-not (Get-DeltaFieldValue -Body $sectionBody -Field $field)) {
                        Add-Error "Live scratchpad missing field '$field': $($_.FullName)"
                    }
                }

                if ($deltaId -match '^DELTA-\d{8}-\d{3}-(\d{3})$') {
                    $seenDeltaOrdinals += [int]$matches[1]
                } else {
                    $hasOnlyStandardDeltaIds = $false
                }

                $mergeStatus = Get-DeltaFieldValue -Body $sectionBody -Field 'merge_status'
                $timestampValue = Get-DeltaFieldValue -Body $sectionBody -Field 'timestamp'
                if ($mergeStatus -and $mergeStatus -match '^pending') {
                    if ($timestampValue) {
                        try {
                            $deltaTimestamp = [datetime]::Parse($timestampValue.Trim('`'))
                            if ($deltaTimestamp -lt (Get-Date).AddDays(-30)) {
                                Add-Warning "Pending delta older than 30 days: $($_.FullName)"
                            }
                        } catch {
                            Add-Warning "Could not parse delta timestamp in live scratchpad: $($_.FullName)"
                        }
                    }
                }
            }

            if ($seenDeltaOrdinals.Count -gt 0 -and $hasOnlyStandardDeltaIds) {
                $expectedOrdinals = 1..($seenDeltaOrdinals | Measure-Object -Maximum).Maximum
                $expectedOrdinalString = (@($expectedOrdinals) -join ',')
                $actualOrdinalString = (@($seenDeltaOrdinals | Sort-Object) -join ',')
                if ($expectedOrdinalString -ne $actualOrdinalString) {
                    Add-Error "Non-sequential delta ids in live scratchpad: $($_.FullName)"
                }
            } elseif ($liveSections.Count -gt 0 -and -not $hasOnlyStandardDeltaIds) {
                Add-Warning "Legacy delta_id format detected in live scratchpad: $($_.FullName)"
            }

            $sensitivePatterns = @('password', 'secret', 'finance', 'relationship', 'relationships', 'privacy', 'vulnerability')
            foreach ($pattern in $sensitivePatterns) {
                if ($liveContent -match [regex]::Escape($pattern) -and $liveContent -notmatch 'SENS-') {
                    Add-Warning "Potential sensitive content without SENS backlink in live scratchpad: $($_.FullName)"
                    break
                }
            }

            if ($canonicalContent -match '(?i)(password|secret|finance|relationship|privacy|vulnerability)' -and $canonicalContent -notmatch 'SENS-') {
                Add-Warning "Potential sensitive content without SENS backlink in canonical session: $canonicalPath"
            }
        }
}

if ($errors.Count -gt 0) {
    Write-Output 'Validation errors:'
    $errors | ForEach-Object { Write-Output $_ }
    exit 1
}

if ($warnings.Count -gt 0) {
    Write-Output 'Validation warnings:'
    $warnings | ForEach-Object { Write-Output $_ }
    if ($Strict) {
        exit 1
    }
}

Write-Output 'Memory layout validation passed.'
