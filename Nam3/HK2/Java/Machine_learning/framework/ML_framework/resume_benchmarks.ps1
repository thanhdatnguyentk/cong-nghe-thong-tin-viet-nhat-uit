$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptDir

Write-Host "============================================================"
Write-Host "       RESUMING JAVATORCH BENCHMARKS "
Write-Host "============================================================"

$epochs = 20

$jt_tasks = @(
    "runTrainUitVsfcMultitask",
    "runTrainCifar10"
)

foreach ($task in $jt_tasks) {
    Write-Host "  -> Running JavaTorch: $task"
    # Ensure any stuck logs are cleared
    if (Test-Path "benchmark_results\javatorch\$task.log") {
        Remove-Item -Force "benchmark_results\javatorch\$task.log" -ErrorAction SilentlyContinue
    }
    
    .\gradlew.bat :examples:$task -PforceEpochs=$epochs --no-daemon | Out-File -FilePath "benchmark_results\javatorch\$task.log" -Encoding utf8
}

Write-Host "`n============================================================"
Write-Host "       GENERATING COMPARATIVE CURVES "
Write-Host "============================================================"
py -3.10 visualizations/plot_comparative_curves.py

Write-Host "✅ All resumed benchmark runs completed and visualized!"
