package com.user.nn.examples;

public class SmokeTest {
    public static boolean isEnabled() {
        return System.getProperty("smokeTest") != null;
    }
    
    public static int getEpochs(int defaultEpochs) {
        if (isEnabled()) return 1;
        String forceStr = System.getProperty("forceEpochs");
        if (forceStr != null) {
            try { return Integer.parseInt(forceStr); } catch (Exception e) {}
        }
        return defaultEpochs;
    }

    public static int getBatches(int defaultBatches) {
        return isEnabled() ? 1 : defaultBatches;
    }
}
