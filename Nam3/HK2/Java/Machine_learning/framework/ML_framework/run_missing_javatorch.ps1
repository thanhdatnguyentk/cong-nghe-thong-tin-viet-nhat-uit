param(
    [string]$Device = "cpu"
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "       Running Missing JavaTorch Benchmarks " -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

$summaryCsv = "benchmark_comparison_summary.csv"

$benchmarks = @(
    @{
        Name   = "LeNet (MNIST)"
        Task   = ":examples:runTrainLeNet"
    }
)

foreach ($b in $benchmarks) {
    Write-Host "`n==============================================="
    Write-Host ">>> Starting $($b.Name) in JavaTorch"
    Write-Host "==============================================="
    
    $gradleTask = $b.Task
    
    $stopFile = "$PWD\stop_monitor_$($b.Name.Replace(' ', '')).tmp"
    if (Test-Path $stopFile) { Remove-Item $stopFile }
    $job = Start-Job -ScriptBlock {
        param($stopFile)
        $maxRam = 0
        $maxVram = 0
        while (-not (Test-Path $stopFile)) {
            try {
                $procs = Get-Process -Name "java" -ErrorAction SilentlyContinue
                if ($procs) {
                    $ram = ($procs | Measure-Object -Property WorkingSet64 -Sum).Sum / 1MB
                    if ($ram -gt $maxRam) { $maxRam = $ram }
                }
            } catch {}
            try {
                $vramOutput = & nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>$null
                if ($vramOutput) {
                    $vram = [int]($vramOutput[0].Trim())
                    if ($vram -gt $maxVram) { $maxVram = $vram }
                }
            } catch {}
            Start-Sleep -Milliseconds 500
        }
        return @{ MaxRam = $maxRam; MaxVram = $maxVram }
    } -ArgumentList $stopFile

    $sw = [System.Diagnostics.Stopwatch]::StartNew()

    $cmd = ".\gradlew.bat $gradleTask -PforceEpochs=3 --no-daemon"
    $oldEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    Invoke-Expression $cmd
    $exitCode = $LASTEXITCODE
    $ErrorActionPreference = $oldEap
    
    $sw.Stop()
    Out-File -FilePath $stopFile -InputObject "stop"
    Wait-Job $job | Out-Null
    $jobResult = Receive-Job $job
    Remove-Job $job
    if (Test-Path $stopFile) { Remove-Item $stopFile }

    if ($exitCode -ne 0) {
        Write-Error "Benchmark task $gradleTask failed with exit code $exitCode"
        continue
    }

    $peakRam = [math]::Round($jobResult.MaxRam, 2)
    $peakVram = $jobResult.MaxVram
    $e2eTime = [math]::Round($sw.Elapsed.TotalSeconds, 2)
    
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "$ts,JavaTorch,$($b.Name),$Device,$e2eTime,$peakRam,$peakVram" | Out-File $summaryCsv -Encoding UTF8 -Append

    Write-Host "<<< Finished $($b.Name)"
}
