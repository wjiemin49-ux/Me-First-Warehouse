param(
    [Parameter(Mandatory)]
    [string]$SessionPath
)

$resolvedSessionPath = [System.IO.Path]::GetFullPath($SessionPath)
$sessionFileName = [System.IO.Path]::GetFileName($resolvedSessionPath)

if ($sessionFileName -like '*_live.md') {
    throw "SessionPath must point to a canonical session insight file, not a live scratchpad: $SessionPath"
}

if ($sessionFileName -notmatch '^(?<sessionStem>\d{4}-\d{2}-\d{2}_session_\d{3})\.md$') {
    throw "SessionPath must match YYYY-MM-DD_session_NNN.md. Got: $SessionPath"
}

$sessionDirectory = Split-Path -Parent $resolvedSessionPath
$liveFileName = '{0}_live.md' -f $matches.sessionStem

Join-Path $sessionDirectory $liveFileName
