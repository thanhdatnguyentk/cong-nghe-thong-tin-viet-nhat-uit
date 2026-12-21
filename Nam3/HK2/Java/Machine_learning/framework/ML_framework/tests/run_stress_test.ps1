$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$root = Resolve-Path (Join-Path $scriptDir '..')
Set-Location $root

Write-Host "============================================================"
Write-Host "       Running GPU vs CPU Stress Test "
Write-Host "============================================================"

# Compile and Run the Benchmark using Gradle
.\gradlew.bat :examples:runStressTest --no-daemon

if ($LASTEXITCODE -ne 0) {
    Write-Error "Stress Test failed!"
    exit 1
}

Write-Host "============================================================"
Write-Host "       Generating Visualizations"
Write-Host "============================================================"

Set-Location visualizations
py -3.10 plot_stress_test.py

if ($LASTEXITCODE -ne 0) {
    Write-Error "Visualization failed!"
    exit 1
}

Write-Host "✅ Stress Test and Visualization Complete!"
