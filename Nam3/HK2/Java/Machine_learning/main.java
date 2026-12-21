import java.util.Random;

public class main {

    static float[][] train = {
            { 1, 2 },
            { 2, 4 },
            { 3, 6 },
            { 4, 8 },
            { 5, 10 },
            { 6, 12 }
    };
    static int train_count = train.length;
    public static float random_float() {
        return (float) Math.random();
    }

    public static float cost(float w, float b) {
        float result = 0;
        int train_count = 6;
        for (int i = 0; i < train_count; i++) {
            float x = train[i][0];
            float y = x * w + b;
            float error = y - train[i][1];

            result += error * error;
        }
        result /= train_count;

        return result;
    }
    public static float cost(float w) {
        return cost(w, 0);
    }

    public static void main(String[] args) {
        float w = random_float() * 10;
        float b = random_float() * 10;
        float eps = 1e-3f;
        float lr = 1e-3f;
        float num_iters = 5000;

        for (int i = 0; i < num_iters; i++) {
        float dw = (cost(w + eps) - cost(w - eps)) / (2 * eps);
        float db = (cost(w, b + eps) - cost(w, b - eps)) / (2 * eps);
        b -= lr * db;
        w -= lr * dw;
        System.out.println("w = " + w + " b = " + b + " cost = " + cost(w, b));

        }
        System.out.println("===================");
        System.out.println("w = " + w + " b = " + b + " cost = " + cost(w, b));
    }
}
