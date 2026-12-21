import java.util.Random;

public class gates {
    static float[][] train = {
            { 0, 0 , 0 },
            { 0, 1 , 1},
            { 1, 0 , 1},
            { 1, 1 , 1}
    };    

    static int train_count = train.length;

    public static float random_float() {
        return (float) Math.random();
    }

    public static float sigmoid(float x) {
        return (float) (1 / (1 + Math.exp(-x)));
    }

    public static float cost(float w1, float w2, float b) {
        float result = 0;

        for (int i = 0; i < train_count; i++) {
            float x1 = train[i][0];
            float x2 = train[i][1];
            float y = sigmoid(x1 * w1 + x2 * w2 + b);
            float error = y - train[i][2];

            result += error * error;
        }
        result /= train_count;

        return result;
    }

    public static void main(String[] args) {
        float w1 = random_float() * 10 - 5;
        float w2 = random_float() * 10 - 5;
        float b = random_float() * 10 - 5;
        float eps = 1e-3f;
        float lr = 1e-3f;
        float num_iters = 500000;

        for (int i = 0; i < num_iters; i++) {
            float c = cost(w1, w2, b);
            float dw1 = (cost(w1 + eps, w2, b)  - c) / (eps);
            float dw2 = (cost(w1, w2 + eps, b) - c) / (eps);
            float db = (cost(w1, w2, b + eps) - c) / (eps);
            w1 -= lr * dw1;
            w2 -= lr * dw2;
            b -= lr * db;
            System.out.println("w1 = " + w1 + " w2 = " + w2 + " b = " + b + " cost = " + cost(w1, w2, b));

        }
        System.out.println("===================");
        System.out.println("w1 = " + w1 + " w2 = " + w2 + " b = " + b + " cost = " + cost(w1, w2, b));
        System.out.println("0, 0 -> " + sigmoid(0 * w1 + 0 * w2 + b));
        System.out.println("0, 1 -> " + sigmoid(0 * w1 + 1 * w2 + b));
        System.out.println("1, 0 -> " + sigmoid(1 * w1 + 0 * w2 + b));
        System.out.println("1, 1 -> " + sigmoid(1 * w1 + 1 * w2 + b));
    }
}
