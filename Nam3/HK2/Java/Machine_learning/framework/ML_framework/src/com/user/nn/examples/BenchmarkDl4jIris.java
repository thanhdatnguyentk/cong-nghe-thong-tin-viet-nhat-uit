package com.user.nn.examples;

import com.user.nn.benchmark.BenchmarkArgs;
import com.user.nn.benchmark.BenchmarkCsv;
import com.user.nn.benchmark.BenchmarkStats;
import org.deeplearning4j.nn.conf.MultiLayerConfiguration;
import org.deeplearning4j.nn.conf.NeuralNetConfiguration;
import org.deeplearning4j.nn.conf.layers.DenseLayer;
import org.deeplearning4j.nn.conf.layers.OutputLayer;
import org.deeplearning4j.nn.multilayer.MultiLayerNetwork;
import org.deeplearning4j.nn.weights.WeightInit;
import org.nd4j.linalg.activations.Activation;
import org.nd4j.linalg.api.ndarray.INDArray;
import org.nd4j.linalg.dataset.DataSet;
import org.nd4j.linalg.factory.Nd4j;
import org.nd4j.linalg.lossfunctions.LossFunctions;

import java.io.*;
import java.net.URL;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.text.SimpleDateFormat;
import java.util.*;

public class BenchmarkDl4jIris {

    public static void main(String[] args) throws Exception {
        Map<String, String> cli = BenchmarkArgs.parse(args);

        String device = BenchmarkArgs.getString(cli, "device", "cpu").toLowerCase(Locale.ROOT);
        int epochs = BenchmarkArgs.getInt(cli, "epochs", 500);
        int batchSize = BenchmarkArgs.getInt(cli, "batchSize", 16);
        int inferWarmup = BenchmarkArgs.getInt(cli, "inferWarmup", 10);
        int inferSteps = BenchmarkArgs.getInt(cli, "inferSteps", 100);
        long seed = BenchmarkArgs.getLong(cli, "seed", 42L);
        String outputDir = BenchmarkArgs.getString(cli, "outputDir", "benchmark/results");
        String runId = BenchmarkArgs.getString(cli, "runId", "iris_mlp_dl4j_" + timestamp() + "_" + device);

        System.out.println("[DL4J][Iris] Loading Iris data...");
        String url = "https://archive.ics.uci.edu/ml/machine-learning-databases/iris/iris.data";
        File csv = new File("tests/iris.csv");
        downloadIfMissing(url, csv);

        List<float[]> features = new ArrayList<>();
        List<Integer> labels = new ArrayList<>();
        try (BufferedReader br = new BufferedReader(new FileReader(csv))) {
            String line;
            while ((line = br.readLine()) != null) {
                line = line.trim();
                if (line.isEmpty()) continue;
                String[] parts = line.split(",");
                if (parts.length < 5) continue;
                float[] f = new float[4];
                for (int i = 0; i < 4; i++) f[i] = Float.parseFloat(parts[i]);
                int lab = speciesToIndex(parts[4]);
                features.add(f);
                labels.add(lab);
            }
        }

        int N = features.size();
        float[][] Xarr = new float[N][];
        int[] Y = new int[N];
        for (int i = 0; i < N; i++) {
            Xarr[i] = features.get(i);
            Y[i] = labels.get(i);
        }

        int dim = 4;
        float[] mean = new float[dim];
        float[] std = new float[dim];
        for (int j = 0; j < dim; j++) {
            double s = 0;
            for (int i = 0; i < N; i++) s += Xarr[i][j];
            mean[j] = (float) (s / N);
            double ss = 0;
            for (int i = 0; i < N; i++) {
                double d = Xarr[i][j] - mean[j];
                ss += d * d;
            }
            std[j] = (float) Math.sqrt(ss / N + 1e-8);
            for (int i = 0; i < N; i++) Xarr[i][j] = (Xarr[i][j] - mean[j]) / std[j];
        }

        Random r = new Random(seed);
        Integer[] idx = new Integer[N];
        for (int i = 0; i < N; i++) idx[i] = i;
        List<Integer> idxList = Arrays.asList(idx);
        Collections.shuffle(idxList, r);
        idx = idxList.toArray(new Integer[0]);
        int trainN = (int) (N * 0.8);
        int testN = N - trainN;

        System.out.printf(Locale.US, "[DL4J][Iris] dataset loaded train=%d test=%d%n", trainN, testN);

        System.out.println("[DL4J][Iris] Building MLP model...");
        MultiLayerConfiguration conf = new NeuralNetConfiguration.Builder()
                .seed(seed)
                .weightInit(WeightInit.XAVIER)
                .updater(new org.nd4j.linalg.learning.config.Adam(0.001))
                .list()
                .layer(0, new DenseLayer.Builder().nIn(4).nOut(64).activation(Activation.RELU).dropOut(0.9).build())
                .layer(1, new DenseLayer.Builder().nIn(64).nOut(32).activation(Activation.RELU).dropOut(0.9).build())
                .layer(2, new OutputLayer.Builder(LossFunctions.LossFunction.MCXENT).nIn(32).nOut(3).activation(Activation.SOFTMAX).build())
                .build();
                
        MultiLayerNetwork model = new MultiLayerNetwork(conf);
        model.init();
        System.out.println("[DL4J][Iris] Model initialized with " + model.numParams() + " parameters");

        Path runDir = Paths.get(outputDir, "dl4j", "iris_mlp", runId);
        runDir.toFile().mkdirs();
        Path epochCsv = runDir.resolve("epoch_metrics.csv");
        Path inferCsv = runDir.resolve("inference_samples.csv");
        Path summaryCsv = runDir.resolve("run_summary.csv");

        long wallStart = System.nanoTime();
        double bestAcc = Double.NEGATIVE_INFINITY;
        int bestEpoch = -1;
        long peakHeapBytes = 0L;

        for (int epoch = 0; epoch < epochs; epoch++) {
            long epochStart = System.nanoTime();

            float totalLoss = 0f;
            int numBatches = (trainN + batchSize - 1) / batchSize;
            int correctTrain = 0;

            for (int b = 0; b < numBatches; b++) {
                int start = b * batchSize;
                int end = Math.min(start + batchSize, trainN);
                int currentBs = end - start;

                INDArray xBatch = Nd4j.zeros(currentBs, dim);
                INDArray yBatch = Nd4j.zeros(currentBs, 3);

                for (int i = 0; i < currentBs; i++) {
                    int id = idx[start + i];
                    for (int j = 0; j < dim; j++) {
                        xBatch.putScalar(i, j, Xarr[id][j]);
                    }
                    yBatch.putScalar(i, Y[id], 1.0f);
                }

                DataSet ds = new DataSet(xBatch, yBatch);
                double loss = model.score(ds);
                model.fit(ds);
                totalLoss += loss;

                INDArray predictions = model.output(xBatch);
                for (int i = 0; i < currentBs; i++) {
                    int predicted = Nd4j.argMax(predictions.getRow(i)).getInt(0);
                    int actual = Y[idx[start + i]];
                    if (predicted == actual) {
                        correctTrain++;
                    }
                }

                peakHeapBytes = Math.max(peakHeapBytes, usedHeapBytes());
            }

            double trainAcc = (double) correctTrain / trainN;
            double avgLoss = totalLoss / Math.max(1, numBatches);
            
            // Eval
            int correctTest = 0;
            int numTestBatches = (testN + batchSize - 1) / batchSize;
            for (int b = 0; b < numTestBatches; b++) {
                int start = b * batchSize;
                int end = Math.min(start + batchSize, testN);
                int currentBs = end - start;
                INDArray xBatch = Nd4j.zeros(currentBs, dim);
                for (int i = 0; i < currentBs; i++) {
                    int id = idx[trainN + start + i];
                    for (int j = 0; j < dim; j++) xBatch.putScalar(i, j, Xarr[id][j]);
                }
                INDArray predictions = model.output(xBatch);
                for (int i = 0; i < currentBs; i++) {
                    int predicted = Nd4j.argMax(predictions.getRow(i)).getInt(0);
                    int actual = Y[idx[trainN + start + i]];
                    if (predicted == actual) correctTest++;
                }
            }
            double testAcc = (double) correctTest / testN;
            long epochMs = (System.nanoTime() - epochStart) / 1_000_000L;

            if (testAcc > bestAcc) {
                bestAcc = testAcc;
                bestEpoch = epoch;
            }

            LinkedHashMap<String, String> row = baseRow(runId, device, seed, batchSize, epochs);
            row.put("framework", "dl4j");
            row.put("task", "iris_mlp");
            row.put("epoch", String.valueOf(epoch + 1));
            row.put("train_loss", fmt(avgLoss));
            row.put("train_acc", fmt(trainAcc));
            row.put("val_acc", fmt(testAcc));
            row.put("epoch_time_ms", String.valueOf(epochMs));
            row.put("peak_heap_mb", fmt(bytesToMb(peakHeapBytes)));
            row.put("peak_vram_mb", "0.0");
            BenchmarkCsv.appendRow(epochCsv, row);

            if ((epoch + 1) % 50 == 0 || epoch == 0) {
                System.out.printf(Locale.US,
                        "[DL4J][Iris] epoch=%d/%d loss=%.5f train_acc=%.4f val_acc=%.4f time_ms=%d%n",
                        epoch + 1, epochs, avgLoss, trainAcc, testAcc, epochMs);
            }
        }

        long totalMs = (System.nanoTime() - wallStart) / 1_000_000L;
        LinkedHashMap<String, String> summary = baseRow(runId, device, seed, batchSize, epochs);
        summary.put("framework", "dl4j");
        summary.put("task", "iris_mlp");
        summary.put("best_val_acc", fmt(bestAcc));
        summary.put("best_epoch", String.valueOf(bestEpoch + 1));
        summary.put("total_train_time_ms", String.valueOf(totalMs));
        summary.put("inference_p50_ms", "0.0");
        summary.put("inference_p95_ms", "0.0");
        summary.put("inference_throughput_sps", "0.0");
        summary.put("peak_heap_mb", fmt(bytesToMb(peakHeapBytes)));
        summary.put("peak_vram_mb", "0.0");
        BenchmarkCsv.appendRow(summaryCsv, summary);

        System.out.println("[DL4J][Iris] Finished. Artifacts in: " + runDir.toAbsolutePath());
    }

    static void downloadIfMissing(String urlStr, File dest) throws IOException {
        if (dest.exists() && dest.length() > 0) return;
        dest.getParentFile().mkdirs();
        try (InputStream in = new URL(urlStr).openStream(); FileOutputStream out = new FileOutputStream(dest)) {
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) > 0) out.write(buf, 0, n);
        }
    }

    static int speciesToIndex(String s) {
        s = s.trim();
        if (s.startsWith("Iris-setosa")) return 0;
        if (s.startsWith("Iris-versicolor")) return 1;
        return 2;
    }

    private static LinkedHashMap<String, String> baseRow(String runId, String device, long seed, int batchSize, int epochs) {
        LinkedHashMap<String, String> row = new LinkedHashMap<>();
        row.put("run_id", runId);
        row.put("timestamp", timestamp());
        row.put("device", device);
        row.put("seed", String.valueOf(seed));
        row.put("train_batch_size", String.valueOf(batchSize));
        row.put("epochs", String.valueOf(epochs));
        row.put("mixed_precision", "false");
        return row;
    }

    private static long usedHeapBytes() {
        Runtime rt = Runtime.getRuntime();
        return rt.totalMemory() - rt.freeMemory();
    }

    private static double bytesToMb(long bytes) {
        return bytes / (1024.0 * 1024.0);
    }

    private static String fmt(double v) {
        if (Double.isNaN(v) || Double.isInfinite(v)) return "nan";
        return String.format(Locale.US, "%.6f", v);
    }

    private static String timestamp() {
        return new SimpleDateFormat("yyyyMMdd_HHmmss").format(new Date());
    }
}
