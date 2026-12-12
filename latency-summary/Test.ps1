$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/Measure-LatencySample.ps1"
$r = Measure-LatencySample -Samples @(0)
if ($r.Successes -ne 1 -or $r.LossPercent -ne 0 -or $r.MeanMs -ne 0) { throw 'zero' }
$r = Measure-LatencySample -Samples @()
if ($null -ne $r.LossPercent -or $null -ne $r.MeanMs) { throw 'empty' }
$r = Measure-LatencySample -Samples @() -Failures 2
if ($r.LossPercent -ne 100 -or $null -ne $r.StdDevMs) { throw 'timeouts' }
$r = Measure-LatencySample -Samples @(0, 10) -Failures 2
if ($r.LossPercent -ne 50 -or $r.MeanMs -ne 5 -or $r.StdDevMs -ne 5) { throw 'mixed' }
foreach ($bad in @(-1, [double]::NaN, [double]::PositiveInfinity, '0', $null)) {
    $rejected = $false
    try { Measure-LatencySample -Samples @($bad) | Out-Null } catch { $rejected = $true }
    if (!$rejected) { throw 'invalid value accepted' }
}
'9 cases passed'
