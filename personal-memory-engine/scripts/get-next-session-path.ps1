param(
    [string]$DateString = (Get-Date -Format 'yyyy-MM-dd'),
    [string]$MemoryRoot = "$env:USERPROFILE\memory"
)

$year = $DateString.Substring(0, 4)
$insightsRoot = Join-Path $MemoryRoot '03_conversation_insights'
$insightsDir = Join-Path $insightsRoot $year
New-Item -ItemType Directory -Force -Path $insightsDir | Out-Null

$existingNumbers = @()
Get-ChildItem -LiteralPath $insightsDir -Filter "${DateString}_session_*.md" -ErrorAction SilentlyContinue |
    ForEach-Object {
        if ($_.BaseName -match '_session_(\d{3})$') {
            $existingNumbers += [int]$matches[1]
        }
    }

$nextNumber = if ($existingNumbers.Count -gt 0) {
    ([int](($existingNumbers | Measure-Object -Maximum).Maximum) + 1)
} else {
    1
}

$fileName = '{0}_session_{1:D3}.md' -f $DateString, ([int]$nextNumber)
Join-Path $insightsDir $fileName
