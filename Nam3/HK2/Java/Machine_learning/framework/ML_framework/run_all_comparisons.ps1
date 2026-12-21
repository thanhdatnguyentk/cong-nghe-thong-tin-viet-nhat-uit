$ErrorActionPreference = 'Stop'

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptDir

$epochs = 20

Write-Host "============================================================"
Write-Host "       RUNNING COMPARATIVE BENCHMARKS (ALL FRAMEWORKS) "
Write-Host "       TARGET EPOCHS: $epochs "
Write-Host "============================================================"

# 1. Clean old logs
# Write-Host "Cleaning old logs..."
# if (Test-Path "benchmark_results") {
#     Remove-Item -Recurse -Force "benchmark_results/*" -ErrorAction SilentlyContinue
# }
# if (Test-Path "examples/benchmark_results/dl4j") {
#     Remove-Item -Recurse -Force "examples/benchmark_results/dl4j/*" -ErrorAction SilentlyContinue
# }
# if (Test-Path "pytorch_benchmarks/logs") {
#     Remove-Item -Recurse -Force "pytorch_benchmarks/logs/*" -ErrorAction SilentlyContinue
# }

New-Item -ItemType Directory -Force -Path "benchmark_results/javatorch" | Out-Null
New-Item -ItemType Directory -Force -Path "benchmark_results/pytorch" | Out-Null
New-Item -ItemType Directory -Force -Path "benchmark_results/dl4j" | Out-Null
New-Item -ItemType Directory -Force -Path "pytorch_benchmarks/logs" | Out-Null


# 2. RUN PYTORCH BENCHMARKS
Write-Host "`n>>> PyTorch Benchmarks already finished! Skipping..."
# Set-Location "pytorch_benchmarks"
# $pt_scripts = @( ... )
# foreach ($script in $pt_scripts) { ... }
# Set-Location $scriptDir


# 3. RUN DL4J BENCHMARKS
Write-Host "`n>>> Skipping DL4J Benchmarks (No GPU Support - too slow)..."
Out-File -FilePath "benchmark_results\dl4j\skipped_log.txt" -InputObject "Skipped DL4J models because they cannot run on GPU without nd4j-cuda configured, causing them to be too slow on CPU." -Encoding utf8


# 4. RUN JAVATORCH BENCHMARKS
Write-Host "`n>>> Running JavaTorch Benchmarks..."
$jt_tasks = @(
    "runTrainSentiment",
    "runTrainResNet",
    "runTrainIris",
    "runTrainFashionMNIST",
    "runTrainLeNet",
    "runTrainViTCifar10",
    "runTrainUitVsfcMultitask",
    "runTrainCifar10"
)

foreach ($task in $jt_tasks) {
    Write-Host "  -> Running JavaTorch: $task"
    .\gradlew.bat :examples:$task -PforceEpochs=$epochs --no-daemon | Out-File -FilePath "benchmark_results\javatorch\$task.log" -Encoding utf8
}


# 5. VISUALIZATION
Write-Host "`n============================================================"
Write-Host "       GENERATING COMPARATIVE CURVES "
Write-Host "============================================================"
py -3.10 plot_comparative_curves.py

Write-Host "✅ All benchmark runs completed and visualized!"
