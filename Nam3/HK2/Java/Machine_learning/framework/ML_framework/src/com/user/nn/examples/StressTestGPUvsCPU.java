package com.user.nn.examples;

import com.user.nn.core.Tensor;
import com.user.nn.core.Torch;
import com.user.nn.layers.Conv2d;
import com.user.nn.layers.Linear;
import java.io.FileWriter;
import java.io.PrintWriter;
import java.io.File;

/**
 * Benchmark Script for GPU vs CPU Performance.
 * Outputs results directly to CSV for visualization.
 */
public class StressTestGPUvsCPU {
    
    private static PrintWriter csvWriter;
    private static final int WARMUP_RUNS = 2;
    private static final int BENCHMARK_RUNS = 10;

    public static void main(String[] args) throws Exception {
        System.out.println("====== JavaTorch GPU vs CPU Stress Test ======");
        
        if (!Torch.hasGPU()) {
            System.err.println("CRITICAL: No GPU detected! Benchmark will not yield meaningful CPU vs GPU comparisons.");
            // Still run to generate CSV with CPU metrics? Let's just run.
        } else {
            System.out.println("CUDA GPU Detected. Proceeding with benchmark.");
        }

        File outDir = new File("benchmark_results");
        if (!outDir.exists()) outDir.mkdirs();
        File csvFile = new File(outDir, "stress_test_results.csv");
        
        csvWriter = new PrintWriter(new FileWriter(csvFile));
        csvWriter.println("Operation,ScaleType,ScaleValue,CPU_Time_ms,GPU_Time_ms,Speedup");
        
        boolean previousGradConfig = Torch.is_grad_enabled();
        Torch.set_grad_enabled(false); // Evaluate forward pass only

        try {
            // 1. Matrix Multiplication (Scale Dimensions)
            int[] matSizes = {256, 512, 1024, 2048, 4096};
            for (int size : matSizes) {
                benchmarkMatmul(size);
            }

            // 2. Linear Layer (Scale Batch Size)
            int[] batchSizes = {1, 16, 64, 256, 1024, 4096};
            for (int bs : batchSizes) {
                benchmarkLinear(bs, 1024, 1024); // Fixed input/output features
            }

            // 3. Convolution 2D (Scale Batch Size)
            int[] convBatchSizes = {1, 8, 32, 128, 256};
            for (int bs : convBatchSizes) {
                benchmarkConv2d(bs, 64, 64, 32); // Fixed channels, image size (32x32)
            }

        } finally {
            Torch.set_grad_enabled(previousGradConfig);
            csvWriter.close();
            System.out.println("\n✅ Benchmark completed. Results saved to: " + csvFile.getAbsolutePath());
        }
    }

    private static void benchmarkMatmul(int size) {
        System.out.printf("\n--- Matmul (Size: %dx%d) ---\n", size, size);
        Tensor a = Torch.randn(new int[]{size, size});
        Tensor b = Torch.randn(new int[]{size, size});
        
        // CPU Warmup
        for (int i = 0; i < WARMUP_RUNS; i++) Torch.matmul(a, b);
        
        // CPU Run
        long startCPU = System.currentTimeMillis();
        for (int i = 0; i < BENCHMARK_RUNS; i++) Torch.matmul(a, b);
        long cpuTime = System.currentTimeMillis() - startCPU;
        
        long gpuTime = -1;
        if (Torch.hasGPU()) {
            a.toGPU();
            b.toGPU();
            // GPU Warmup
            for (int i = 0; i < WARMUP_RUNS; i++) Torch.matmul(a, b);
            
            // GPU Run
            long startGPU = System.currentTimeMillis();
            for (int i = 0; i < BENCHMARK_RUNS; i++) Torch.matmul(a, b);
            gpuTime = System.currentTimeMillis() - startGPU;
        }

        recordResult("Matmul", "Dimension", size, cpuTime, gpuTime);
        a.close(); b.close();
    }

    private static void benchmarkLinear(int batchSize, int inFeatures, int outFeatures) {
        System.out.printf("\n--- Linear (Batch: %d, In: %d, Out: %d) ---\n", batchSize, inFeatures, outFeatures);
        Tensor x = Torch.randn(new int[]{batchSize, inFeatures});
        Linear linear = new Linear(inFeatures, outFeatures, true);
        
        // CPU Warmup
        for (int i = 0; i < WARMUP_RUNS; i++) linear.forward(x);
        
        // CPU Run
        long startCPU = System.currentTimeMillis();
        for (int i = 0; i < BENCHMARK_RUNS; i++) linear.forward(x);
        long cpuTime = System.currentTimeMillis() - startCPU;
        
        long gpuTime = -1;
        if (Torch.hasGPU()) {
            x.toGPU();
            linear.weight.getTensor().toGPU();
            linear.bias.getTensor().toGPU();
            
            // GPU Warmup
            for (int i = 0; i < WARMUP_RUNS; i++) linear.forward(x);
            
            // GPU Run
            long startGPU = System.currentTimeMillis();
            for (int i = 0; i < BENCHMARK_RUNS; i++) linear.forward(x);
            gpuTime = System.currentTimeMillis() - startGPU;
        }

        recordResult("Linear", "BatchSize", batchSize, cpuTime, gpuTime);
        x.close();
    }

    private static void benchmarkConv2d(int batchSize, int inChannels, int outChannels, int imgSize) {
        System.out.printf("\n--- Conv2d (Batch: %d, C_in: %d, C_out: %d, Img: %dx%d) ---\n", 
            batchSize, inChannels, outChannels, imgSize, imgSize);
        Tensor x = Torch.randn(new int[]{batchSize, inChannels, imgSize, imgSize});
        Conv2d conv = new Conv2d(inChannels, outChannels, 3, 3, imgSize, imgSize, 1, 1, true);
        
        // CPU Warmup
        for (int i = 0; i < WARMUP_RUNS; i++) conv.forward(x);
        
        // CPU Run
        long startCPU = System.currentTimeMillis();
        for (int i = 0; i < BENCHMARK_RUNS; i++) conv.forward(x);
        long cpuTime = System.currentTimeMillis() - startCPU;
        
        long gpuTime = -1;
        if (Torch.hasGPU()) {
            x.toGPU();
            conv.weight.getTensor().toGPU();
            if (conv.bias != null) conv.bias.getTensor().toGPU();
            
            // GPU Warmup
            for (int i = 0; i < WARMUP_RUNS; i++) conv.forward(x);
            
            // GPU Run
            long startGPU = System.currentTimeMillis();
            for (int i = 0; i < BENCHMARK_RUNS; i++) conv.forward(x);
            gpuTime = System.currentTimeMillis() - startGPU;
        }

        recordResult("Conv2d", "BatchSize", batchSize, cpuTime, gpuTime);
        x.close();
    }

    private static void recordResult(String opName, String scaleType, int scaleVal, long cpuTime, long gpuTime) {
        float cpuAvg = cpuTime / (float) BENCHMARK_RUNS;
        float gpuAvg = gpuTime > 0 ? gpuTime / (float) BENCHMARK_RUNS : -1f;
        float speedup = gpuAvg > 0 ? cpuAvg / gpuAvg : 0f;

        System.out.printf("  => CPU Avg: %.2f ms | GPU Avg: %.2f ms | Speedup: %.2fx\n", 
            cpuAvg, gpuAvg, speedup);
            
        csvWriter.printf("%s,%s,%d,%.2f,%.2f,%.2f\n", 
            opName, scaleType, scaleVal, cpuAvg, gpuAvg, speedup);
        csvWriter.flush();
    }
}
