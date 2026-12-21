package com.user.nn.examples;

import com.user.nn.benchmark.BenchmarkArgs;
import com.user.nn.benchmark.BenchmarkCsv;
import com.user.nn.dataloaders.MnistLoader;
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

import java.io.File;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.text.SimpleDateFormat;
import java.util.*;

public class BenchmarkDl4jFashionMnist {

    public static void main(String[] args) throws Exception {
        Map<String, String> cli = BenchmarkArgs.parse(args);

        String device = BenchmarkArgs.getString(cli, "device", "cpu").toLowerCase(Locale.ROOT);
        int epochs = BenchmarkArgs.getInt(cli, "epochs", 15);
        int batchSize = BenchmarkArgs.getInt(cli, "batchSize", 128);
        long seed = BenchmarkArgs.getLong(cli, "seed", 42L);
        String outputDir = BenchmarkArgs.getString(cli, "outputDir", "benchmark/results");
        String runId = BenchmarkArgs.getString(cli, "runId", "fashion_mnist_dl4j_" + timestamp() + "_" + device);

        System.out.println("[DL4J][FashionMnist] Downloading and Loading FashionMNIST...");
        File trainImgF = new File("tests/fashion-train-images-idx3-ubyte.gz");
        File trainLblF = new File("tests/fashion-train-labels-idx1-ubyte.gz");
        File testImgF = new File("tests/fashion-t10k-images-idx3-ubyte.gz");
        File testLblF = new File("tests/fashion-t10k-labels-idx1-ubyte.gz");

        MnistLoader.downloadIfMissing("http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/train-images-idx3-ubyte.gz", trainImgF);
        MnistLoader.downloadIfMissing("http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/train-labels-idx1-ubyte.gz", trainLblF);
        MnistLoader.downloadIfMissing("http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/t10k-images-idx3-ubyte.gz", testImgF);
        MnistLoader.downloadIfMissing("http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/t10k-labels-idx1-ubyte.gz", testLblF);

        float[][] trainImages = MnistLoader.loadImages(trainImgF);
        int[] trainLabels = MnistLoader.loadLabels(trainLblF);
        float[][] testImages = MnistLoader.loadImages(testImgF);
        int[] testLabels = MnistLoader.loadLabels(testLblF);

        int trainN = trainImages.length;
        int testN = testImages.length;
        System.out.printf(Locale.US, "[DL4J][FashionMnist] dataset loaded train=%d test=%d%n", trainN, testN);

        System.out.println("[DL4J][FashionMnist] Building MLP model...");
        MultiLayerConfiguration conf = new NeuralNetConfiguration.Builder()
                .seed(seed)
                .weightInit(WeightInit.XAVIER)
                .updater(new org.nd4j.linalg.learning.config.Adam(0.001))
                .l2(0.0001)
                .list()
                .layer(0, new DenseLayer.Builder().nIn(784).nOut(256).activation(Activation.RELU).dropOut(0.8).build())
                .layer(1, new DenseLayer.Builder().nIn(256).nOut(128).activation(Activation.RELU).dropOut(0.8).build())
                .layer(2, new OutputLayer.Builder(LossFunctions.LossFunction.NEGATIVELOGLIKELIHOOD)
                        .nIn(128).nOut(10)
                        .activation(Activation.SOFTMAX)
                        .build())
                .build();

        MultiLayerNetwork model = new MultiLayerNetwork(conf);
        model.init();
        System.out.println("[DL4J][FashionMnist] Model initialized with " + model.numParams() + " parameters");

        Path runDir = Paths.get(outputDir, "dl4j", "fashion_mnist", runId);
        runDir.toFile().mkdirs();
        Path epochCsv = runDir.resolve("epoch_metrics.csv");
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

                INDArray xBatch = Nd4j.zeros(currentBs, 784);
                INDArray yBatch = Nd4j.zeros(currentBs, 10);

                for (int i = 0; i < currentBs; i++) {
                    float[] img = trainImages[start + i];
                    for (int j = 0; j < 784; j++) {
                        xBatch.putScalar(i, j, img[j]);
                    }
                    yBatch.putScalar(i, trainLabels[start + i], 1.0f);
                }

                DataSet ds = new DataSet(xBatch, yBatch);
                double loss = model.score(ds);
                model.fit(ds);
                totalLoss += loss;

                INDArray predictions = model.output(xBatch);
                for (int i = 0; i < currentBs; i++) {
                    int predicted = Nd4j.argMax(predictions.getRow(i)).getInt(0);
                    int actual = trainLabels[start + i];
                    if (predicted == actual) {
                        correctTrain++;
                    }
                }

                peakHeapBytes = Math.max(peakHeapBytes, usedHeapBytes());
            }

            double trainAcc = (double) correctTrain / trainN;
            double avgLoss = totalLoss / Math.max(1, numBatches);
            
            int correctTest = 0;
            int numTestBatches = (testN + batchSize - 1) / batchSize;
            for (int b = 0; b < numTestBatches; b++) {
                int start = b * batchSize;
                int end = Math.min(start + batchSize, testN);
                int currentBs = end - start;
                INDArray xBatch = Nd4j.zeros(currentBs, 784);
                for (int i = 0; i < currentBs; i++) {
                    float[] img = testImages[start + i];
                    for (int j = 0; j < 784; j++) {
                        xBatch.putScalar(i, j, img[j]);
                    }
                }
                INDArray predictions = model.output(xBatch);
                for (int i = 0; i < currentBs; i++) {
                    int predicted = Nd4j.argMax(predictions.getRow(i)).getInt(0);
                    int actual = testLabels[start + i];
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
            row.put("task", "fashion_mnist");
            row.put("epoch", String.valueOf(epoch + 1));
            row.put("train_loss", fmt(avgLoss));
            row.put("train_acc", fmt(trainAcc));
            row.put("val_acc", fmt(testAcc));
            row.put("epoch_time_ms", String.valueOf(epochMs));
            row.put("peak_heap_mb", fmt(bytesToMb(peakHeapBytes)));
            row.put("peak_vram_mb", "0.0");
            BenchmarkCsv.appendRow(epochCsv, row);

            System.out.printf(Locale.US,
                    "[DL4J][FashionMnist] epoch=%d/%d loss=%.5f train_acc=%.4f val_acc=%.4f time_ms=%d%n",
                    epoch + 1, epochs, avgLoss, trainAcc, testAcc, epochMs);
        }

        long totalMs = (System.nanoTime() - wallStart) / 1_000_000L;
        LinkedHashMap<String, String> summary = baseRow(runId, device, seed, batchSize, epochs);
        summary.put("framework", "dl4j");
        summary.put("task", "fashion_mnist");
        summary.put("best_val_acc", fmt(bestAcc));
        summary.put("best_epoch", String.valueOf(bestEpoch + 1));
        summary.put("total_train_time_ms", String.valueOf(totalMs));
        summary.put("peak_heap_mb", fmt(bytesToMb(peakHeapBytes)));
        summary.put("peak_vram_mb", "0.0");
        BenchmarkCsv.appendRow(summaryCsv, summary);

        System.out.println("[DL4J][FashionMnist] Finished. Artifacts in: " + runDir.toAbsolutePath());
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
