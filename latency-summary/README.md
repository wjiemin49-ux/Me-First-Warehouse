# Latency summary for PowerShell 7

A one-element array containing 0 evaluates to false in a PowerShell condition. A session probe used that condition to detect missing samples and reported 100% loss for a successful zero-millisecond result. Count the successes explicitly.

    . ./Measure-LatencySample.ps1
    Measure-LatencySample -Samples @(0, 10) -Failures 2
    ./Test.ps1

The example returns 50% loss, a mean of 5 ms and a population standard deviation of 5 ms. Dispersion measures variation around the mean, independent of sample order. Pass only successful numeric round-trip times in milliseconds. Count failures separately. An empty run has undefined loss. Failed attempts with no successes yield 100% loss. Both cases leave latency statistics null.

The function processes supplied data offline. It sends no probes and does not change network settings.
