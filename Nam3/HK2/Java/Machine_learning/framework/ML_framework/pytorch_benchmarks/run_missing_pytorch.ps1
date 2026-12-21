param(
    [string]$Device = "cpu",
    [int]$Epochs = 10
)

$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "       Running Missing PyTorch Benchmarks " -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

if (-not (Test-Path "logs")) {
    New-Item -ItemType Directory -Path "logs" | Out-Null
}

$summaryCsv = "..\benchmark_comparison_summary.csv"

$benchmarks = @(
    @{
        Name   = "CNN (CIFAR-10)"
        Script = "simple_cnn_cifar10.py"
        Epochs = 10
    },
    @{
        Name   = "UIT-VSFC (Singletask LSTM)"
        Script = "uit_vsfc_singletask.py"
        Epochs = 10
    }
)

foreach ($b in $benchmarks) {
    Write-Host "`n==============================================="
    Write-Host ">>> Starting $($b.Name) in PyTorch"
    Write-Host "==============================================="
    
    $scriptName = $b.Script
    $epochsToRun = $b.Epochs
    $logFile = "logs\$scriptName.log"
    
    $stopFile = "$PWD\stop_monitor.tmp"
    if (Test-Path $stopFile) { Remove-Item $stopFile }
    $job = Start-Job -ScriptBlock {
        param($stopFile)
        $maxRam = 0
        $maxVram = 0
        while (-not (Test-Path $stopFile)) {
            try {
                $procs = Get-Process -Name "python" -ErrorAction SilentlyContinue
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

    $cmd = "py -3.10 $scriptName --device $Device --epochs $epochsToRun"
    $oldEap = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    Invoke-Expression "$cmd 2>&1 | Tee-Object -FilePath $logFile"
    $exitCode = $LASTEXITCODE
    $ErrorActionPreference = $oldEap
    
    $sw.Stop()
    Out-File -FilePath $stopFile -InputObject "stop"
    Wait-Job $job | Out-Null
    $jobResult = Receive-Job $job
    Remove-Job $job
    if (Test-Path $stopFile) { Remove-Item $stopFile }

    if ($exitCode -ne 0) {
        Write-Error "Benchmark script $scriptName failed with exit code $exitCode"
        break
    }

    $peakRam = [math]::Round($jobResult.MaxRam, 2)
    $peakVram = $jobResult.MaxVram
    $e2eTime = [math]::Round($sw.Elapsed.TotalSeconds, 2)
    
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "$ts,PyTorch,$($b.Name),$Device,$e2eTime,$peakRam,$peakVram" | Out-File $summaryCsv -Encoding UTF8 -Append

    Write-Host "<<< Finished $($b.Name)"
}
