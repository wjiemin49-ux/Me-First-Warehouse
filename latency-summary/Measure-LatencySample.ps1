#requires -Version 7.0
function Measure-LatencySample {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Samples,
        [ValidateRange(0, 2147483647)][int]$Failures = 0
    )
    $count = 0
    $mean = 0.0
    $m2 = 0.0
    foreach ($sample in $Samples) {
        if ($sample -isnot [int] -and $sample -isnot [long] -and
            $sample -isnot [double] -and $sample -isnot [single] -and
            $sample -isnot [decimal]) { throw 'Expected numeric milliseconds.' }
        $x = [double]$sample
        if (-not [double]::IsFinite($x) -or $x -lt 0) { throw 'Invalid latency.' }
        $count++
        $delta = $x - $mean
        $mean += $delta / $count
        $m2 += $delta * ($x - $mean)
    }
    $total = [long]$count + $Failures
    [pscustomobject]@{
        Successes = $count
        Failures = $Failures
        LossPercent = if ($total -gt 0) { 100.0 * $Failures / $total }
        MeanMs = if ($count -gt 0) { $mean }
        StdDevMs = if ($count -gt 0) { [Math]::Sqrt($m2 / $count) }
    }
}
