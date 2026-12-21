public class xor {

    static float train[][] = {
            { 0, 0, 0 },
            { 0, 1, 0 },
            { 1, 0, 1 },
            { 1, 1, 0 }
    };
    static float eps = 1e-3f;

    static int train_count = train.length;

    static class Xor {
        float or_w1 = (float) Math.random() * 10 - 5;
        float or_w2 = (float) Math.random() * 10 - 5;
        float or_b = (float) Math.random() * 10 - 5;

        float nand_w1 = (float) Math.random() * 10 - 5;
        float nand_w2 = (float) Math.random() * 10 - 5;
        float nand_b = (float) Math.random() * 10 - 5;

        float and_w1 = (float) Math.random() * 10 - 5;
        float and_w2 = (float) Math.random() * 10 - 5;
        float and_b = (float) Math.random() * 10 - 5;

    };

    public static float sigmoid(float x) {
        return (float) (1 / (1 + Math.exp(-x)));
    }

    public static float forward(Xor m, float x1, float x2) {
        float a = sigmoid(m.or_w1 * x1 + m.or_w2 * x2 + m.or_b);
        float b = sigmoid(m.nand_w1 * x1 + m.nand_w2 * x2 + m.nand_b);
        return sigmoid(m.and_w1 * a + m.and_w2 * b + m.and_b);
    }

    public static void print(Xor m) {
        System.err.println("or_w1 = " + m.or_w1 + " or_w2 = " + m.or_w2 + " or_b = " + m.or_b);
        System.err.println("nand_w1 = " + m.nand_w1 + " nand_w2 = " + m.nand_w2 + " nand_b = " + m.nand_b);
        System.err.println("and_w1 = " + m.and_w1 + " and_w2 = " + m.and_w2 + " and_b = " + m.and_b);
    }

    public static float cost(Xor m) {
        float result = 0;

        for (int i = 0; i < train_count; i++) {
            float x1 = train[i][0];
            float x2 = train[i][1];
            float y = forward(m, x1, x2);
            float error = y - train[i][2];

            result += error * error;
        }
        result /= train_count;

        return result;
    }

    public static Xor finite_diff(Xor m) {
        Xor g = new Xor();
        float c = cost(m);
        float saved;

        saved = m.or_w1;
        m.or_w1 += eps;
        g.or_w1 = (cost(m) - c) / eps;
        m.or_w1 = saved;

        saved = m.or_w2;
        m.or_w2 += eps;
        g.or_w2 = (cost(m) - c) / eps;
        m.or_w2 = saved;

        saved = m.or_b;
        m.or_b += eps;
        g.or_b = (cost(m) - c) / eps;
        m.or_b = saved;

        saved = m.nand_w1;
        m.nand_w1 += eps;
        g.nand_w1 = (cost(m) - c) / eps;
        m.nand_w1 = saved;

        saved = m.nand_w2;
        m.nand_w2 += eps;
        g.nand_w2 = (cost(m) - c) / eps;
        m.nand_w2 = saved;

        saved = m.nand_b;
        m.nand_b += eps;
        g.nand_b = (cost(m) - c) / eps;
        m.nand_b = saved;

        saved = m.and_w1;
        m.and_w1 += eps;
        g.and_w1 = (cost(m) - c) / eps;
        m.and_w1 = saved;

        saved = m.and_w2;
        m.and_w2 += eps;
        g.and_w2 = (cost(m) - c) / eps;
        m.and_w2 = saved;

        saved = m.and_b;
        m.and_b += eps;
        g.and_b = (cost(m) - c) / eps;
        m.and_b = saved;

        return g;

    }

    public static Xor train(Xor m, float lr, float num_iters) {
        for (int i = 0; i < num_iters; i++) {
            Xor g = finite_diff(m);
            m.or_w1 -= lr * g.or_w1;
            m.or_w2 -= lr * g.or_w2;
            m.or_b -= lr * g.or_b;

            m.nand_w1 -= lr * g.nand_w1;
            m.nand_w2 -= lr * g.nand_w2;
            m.nand_b -= lr * g.nand_b;

            m.and_w1 -= lr * g.and_w1;
            m.and_w2 -= lr * g.and_w2;
            m.and_b -= lr * g.and_b;

            if (i % 1000 == 0) {
                System.out.println("iter = " + i + " cost = " + cost(m));
            }
        }
        return m;
    }

    public static void main(String[] args) {
        Xor m = new Xor();

        float lr = 1e-1f;
        float num_iters = 500000;
        m = train(m, lr, num_iters);
        System.out.println("===================");
        System.out.println("cost = " + cost(m));
        print(m);
        System.out.println("0, 0 -> " + forward(m, 0, 0));
        System.out.println("0, 1 -> " + forward(m, 0, 1));
        System.out.println("1, 0 -> " + forward(m, 1, 0));
        System.out.println("1, 1 -> " + forward(m, 1, 1));

    }

}
