Write-Host "Running simple_cnn_cifar10.py..."
py -3.10 pytorch_benchmarks\simple_cnn_cifar10.py
Write-Host "Done simple_cnn_cifar10.py"

Write-Host "Running uit_vsfc_singletask.py..."
py -3.10 pytorch_benchmarks\uit_vsfc_singletask.py
Write-Host "Done uit_vsfc_singletask.py"

Write-Host "Running DL4J Iris..."
.\gradlew.bat :examples:benchmarkDl4jIris --no-daemon
Write-Host "Done DL4J Iris"

Write-Host "Running DL4J FashionMnist..."
.\gradlew.bat :examples:benchmarkDl4jFashionMnist --no-daemon
Write-Host "Done DL4J FashionMnist"

Write-Host "Running DL4J LeNet..."
.\gradlew.bat :examples:benchmarkDl4jLeNet --no-daemon
Write-Host "Done DL4J LeNet"

Write-Host "Running DL4J UIT-VSFC Multitask..."
.\gradlew.bat :examples:benchmarkDl4jUitVsfcMultitask --no-daemon
Write-Host "Done DL4J UIT-VSFC Multitask"

Write-Host "ALL DONE"
