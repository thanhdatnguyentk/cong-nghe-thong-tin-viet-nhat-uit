package com.user.nn.examples;

import com.user.nn.benchmark.BenchmarkArgs;
import com.user.nn.benchmark.BenchmarkCsv;
import com.user.nn.dataloaders.Data;
import com.user.nn.dataloaders.UitVsfcLoader;
import org.deeplearning4j.nn.conf.ComputationGraphConfiguration;
import org.deeplearning4j.nn.conf.NeuralNetConfiguration;
import org.deeplearning4j.nn.conf.layers.DenseLayer;
import org.deeplearning4j.nn.conf.layers.OutputLayer;
import org.deeplearning4j.nn.graph.ComputationGraph;
import org.deeplearning4j.nn.weights.WeightInit;
import org.nd4j.linalg.activations.Activation;
import org.nd4j.linalg.api.ndarray.INDArray;
import org.nd4j.linalg.dataset.MultiDataSet;
import org.nd4j.linalg.factory.Nd4j;
import org.nd4j.linalg.lossfunctions.LossFunctions;

import java.nio.file.Path;
import java.nio.file.Paths;
import java.text.SimpleDateFormat;
import java.util.*;

public class BenchmarkDl4jUitVsfcMultitask {

    public static void main(String[] args) throws Exception {
        Map<String, String> cli = BenchmarkArgs.parse(args);

        String device = BenchmarkArgs.getString(cli, "device", "cpu").toLowerCase(Locale.ROOT);
        int epochs = BenchmarkArgs.getInt(cli, "epochs", 10);
        int batchSize = BenchmarkArgs.getInt(cli, "batchSize", 32);
        int maxLen = BenchmarkArgs.getInt(cli, "maxLen", 64);
        long seed = BenchmarkArgs.getLong(cli, "seed", 42L);
        String dataDir = BenchmarkArgs.getString(cli, "dataDir", "examples/data/uit-vsfc");
        String outputDir = BenchmarkArgs.getString(cli, "outputDir", "benchmark/results");
        String runId = BenchmarkArgs.getString(cli, "runId", "uit_vsfc_multitask_dl4j_" + timestamp() + "_" + device);

        System.out.println("[DL4J][UIT-VSFC] Loading data from " + dataDir);
        UitVsfcLoader.DatasetSplits splits;
        try {
            splits = UitVsfcLoader.load(dataDir);
        } catch (Exception e) {
            System.err.println("Failed to load UIT-VSFC data. Skipping. " + e.getMessage());
            return;
        }

        int trainN = splits.train.size();
        int testN = splits.test.size();
        System.out.printf(Locale.US, "[DL4J][UIT-VSFC] dataset loaded train=%d test=%d%n", trainN, testN);

        int sentClasses = splits.sentimentEncoder.size();
        int topClasses = splits.topicEncoder.size();

        UitVsfcLoader.VietnameseTokenizer tokenizer = new UitVsfcLoader.VietnameseTokenizer();
        Data.Vocabulary vocab = new Data.Vocabulary();
        for (UitVsfcLoader.Entry e : splits.train) {
            for (String t : tokenizer.tokenize(e.text)) vocab.addWord(t);
        }
        int vocabSize = vocab.size();
        System.out.printf(Locale.US, "[DL4J][UIT-VSFC] vocabulary size=%d%n", vocabSize);

        System.out.println("[DL4J][UIT-VSFC] Building Multitask ComputationGraph...");
        ComputationGraphConfiguration conf = new NeuralNetConfiguration.Builder()
                .seed(seed)
                .weightInit(WeightInit.XAVIER)
                .updater(new org.nd4j.linalg.learning.config.Adam(0.001))
                .graphBuilder()
                .addInputs("input")
                .addLayer("dense1", new DenseLayer.Builder().nIn(vocabSize).nOut(256).activation(Activation.RELU).dropOut(0.8).build(), "input")
                .addLayer("dense2", new DenseLayer.Builder().nIn(256).nOut(128).activation(Activation.RELU).dropOut(0.8).build(), "dense1")
                .addLayer("sentimentOut", new OutputLayer.Builder(LossFunctions.LossFunction.NEGATIVELOGLIKELIHOOD)
                        .nIn(128).nOut(sentClasses).activation(Activation.SOFTMAX).build(), "dense2")
                .addLayer("topicOut", new OutputLayer.Builder(LossFunctions.LossFunction.NEGATIVELOGLIKELIHOOD)
                        .nIn(128).nOut(topClasses).activation(Activation.SOFTMAX).build(), "dense2")
                .setOutputs("sentimentOut", "topicOut")
                .build();

        ComputationGraph model = new ComputationGraph(conf);
        model.init();
        System.out.println("[DL4J][UIT-VSFC] Model initialized with " + model.numParams() + " parameters");

        Path runDir = Paths.get(outputDir, "dl4j", "uit_vsfc_multitask", runId);
        runDir.toFile().mkdirs();
        Path epochCsv = runDir.resolve("epoch_metrics.csv");
        Path summaryCsv = runDir.resolve("run_summary.csv");

        long wallStart = System.nanoTime();
        double bestSentAcc = Double.NEGATIVE_INFINITY;
        int bestEpoch = -1;
        long peakHeapBytes = 0L;

        for (int epoch = 0; epoch < epochs; epoch++) {
            long epochStart = System.nanoTime();

            float totalLoss = 0f;
            int numBatches = (trainN + batchSize - 1) / batchSize;
            int correctSentTrain = 0;
            int correctTopTrain = 0;

            for (int b = 0; b < numBatches; b++) {
                int start = b * batchSize;
                int end = Math.min(start + batchSize, trainN);
                int currentBs = end - start;

                INDArray xBatch = Nd4j.zeros(currentBs, vocabSize);
                INDArray ySentBatch = Nd4j.zeros(currentBs, sentClasses);
                INDArray yTopBatch = Nd4j.zeros(currentBs, topClasses);

                for (int i = 0; i < currentBs; i++) {
                    UitVsfcLoader.Entry entry = splits.train.get(start + i);
                    List<String> tokens = tokenizer.tokenize(entry.text);
                    for (int j = 0; j < Math.min(maxLen, tokens.size()); j++) {
                        int wordIdx = vocab.getId(tokens.get(j));
                        if(wordIdx != -1) {
                            xBatch.putScalar(i, wordIdx, 1.0f);
                        }
                    }
                    ySentBatch.putScalar(i, entry.sentimentId, 1.0f);
                    yTopBatch.putScalar(i, entry.topicId, 1.0f);
                }

                MultiDataSet mds = new org.nd4j.linalg.dataset.MultiDataSet(
                        new INDArray[]{xBatch},
                        new INDArray[]{ySentBatch, yTopBatch});
                
                double loss = model.score(mds);
                model.fit(mds);
                totalLoss += loss;

                INDArray[] predictions = model.output(xBatch);
                INDArray predSent = predictions[0];
                INDArray predTop = predictions[1];

                for (int i = 0; i < currentBs; i++) {
                    int ps = Nd4j.argMax(predSent.getRow(i)).getInt(0);
                    int pt = Nd4j.argMax(predTop.getRow(i)).getInt(0);
                    UitVsfcLoader.Entry entry = splits.train.get(start + i);
                    if (ps == entry.sentimentId) correctSentTrain++;
                    if (pt == entry.topicId) correctTopTrain++;
                }

                peakHeapBytes = Math.max(peakHeapBytes, usedHeapBytes());
            }

            double trainSentAcc = (double) correctSentTrain / trainN;
            double trainTopAcc = (double) correctTopTrain / trainN;
            double avgLoss = totalLoss / Math.max(1, numBatches);
            
            int correctSentTest = 0;
            int correctTopTest = 0;
            int numTestBatches = (testN + batchSize - 1) / batchSize;

            for (int b = 0; b < numTestBatches; b++) {
                int start = b * batchSize;
                int end = Math.min(start + batchSize, testN);
                int currentBs = end - start;
                INDArray xBatch = Nd4j.zeros(currentBs, vocabSize);
                for (int i = 0; i < currentBs; i++) {
                    UitVsfcLoader.Entry entry = splits.test.get(start + i);
                    List<String> tokens = tokenizer.tokenize(entry.text);
                    for (int j = 0; j < Math.min(maxLen, tokens.size()); j++) {
                        int wordIdx = vocab.getId(tokens.get(j));
                        if(wordIdx != -1) {
                            xBatch.putScalar(i, wordIdx, 1.0f);
                        }
                    }
                }
                INDArray[] predictions = model.output(xBatch);
                INDArray predSent = predictions[0];
                INDArray predTop = predictions[1];
                for (int i = 0; i < currentBs; i++) {
                    int ps = Nd4j.argMax(predSent.getRow(i)).getInt(0);
                    int pt = Nd4j.argMax(predTop.getRow(i)).getInt(0);
                    UitVsfcLoader.Entry entry = splits.test.get(start + i);
                    if (ps == entry.sentimentId) correctSentTest++;
                    if (pt == entry.topicId) correctTopTest++;
                }
            }
            double testSentAcc = (double) correctSentTest / testN;
            double testTopAcc = (double) correctTopTest / testN;

            long epochMs = (System.nanoTime() - epochStart) / 1_000_000L;

            if (testSentAcc > bestSentAcc) {
                bestSentAcc = testSentAcc;
                bestEpoch = epoch;
            }

            LinkedHashMap<String, String> row = baseRow(runId, device, seed, batchSize, epochs);
            row.put("framework", "dl4j");
            row.put("task", "uit_vsfc_multitask");
            row.put("epoch", String.valueOf(epoch + 1));
            row.put("train_loss", fmt(avgLoss));
            row.put("train_acc", fmt(trainSentAcc));
            row.put("val_acc", fmt(testSentAcc));
            row.put("epoch_time_ms", String.valueOf(epochMs));
            row.put("peak_heap_mb", fmt(bytesToMb(peakHeapBytes)));
            row.put("peak_vram_mb", "0.0");
            BenchmarkCsv.appendRow(epochCsv, row);

            System.out.printf(Locale.US,
                    "[DL4J][UIT-VSFC] epoch=%d/%d loss=%.5f train_sent=%.4f val_sent=%.4f val_top=%.4f time_ms=%d%n",
                    epoch + 1, epochs, avgLoss, trainSentAcc, testSentAcc, testTopAcc, epochMs);
        }

        long totalMs = (System.nanoTime() - wallStart) / 1_000_000L;
        LinkedHashMap<String, String> summary = baseRow(runId, device, seed, batchSize, epochs);
        summary.put("framework", "dl4j");
        summary.put("task", "uit_vsfc_multitask");
        summary.put("best_val_acc", fmt(bestSentAcc));
        summary.put("best_epoch", String.valueOf(bestEpoch + 1));
        summary.put("total_train_time_ms", String.valueOf(totalMs));
        summary.put("peak_heap_mb", fmt(bytesToMb(peakHeapBytes)));
        summary.put("peak_vram_mb", "0.0");
        BenchmarkCsv.appendRow(summaryCsv, summary);

        System.out.println("[DL4J][UIT-VSFC] Finished. Artifacts in: " + runDir.toAbsolutePath());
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
