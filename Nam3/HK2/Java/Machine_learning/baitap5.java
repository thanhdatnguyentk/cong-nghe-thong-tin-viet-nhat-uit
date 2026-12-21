import java.util.*;

public class baitap5 {

    static Scanner reader = new Scanner(System.in);

    // Ham ho tro thiet lap gia tri cho mang hai chieu
    static double[][] initializeArray(int r, int c) {
        double[][] data = new double[r][c];

        for (int i = 0; i < r; i++) {
            for (int j = 0; j < c; j++) {
                System.out.print("V[" + i + "][" + j + "] = ");
                data[i][j] = reader.nextDouble();
            }
        }
        return data;
    }

    // Xuat thong tin mang ra man hinh
    static void showDetails(double[][] matrix) {
        for (double[] sub : matrix) {
            for (double val : sub)
                System.out.printf("%8.2f", val);
            System.out.println();
        }
    }

    // Tim so nguyen duong chan co gia tri thap nhat
    static double findMinEven(double[][] src) {
        double result = Double.MAX_VALUE;
        boolean isExist = false;

        for (double[] row : src)
            for (double element : row)
                if (element > 0 && element % 2 == 0 && element < result) {
                    result = element;
                    isExist = true;
                }

        return isExist ? result : -1;
    }

    // Tinh toan gia tri trung binh cua cac phan tu nho nhat tren moi cot
    static double calcMinColumnAvg(double[][] arr) {
        int rows = arr.length, cols = arr[0].length;
        double totalSum = 0;

        for (int j = 0; j < cols; j++) {
            double tempMin = arr[0][j];
            for (int i = 1; i < rows; i++)
                if (arr[i][j] < tempMin)
                    tempMin = arr[i][j];

            totalSum += tempMin;
        }

        return totalSum / cols;
    }

    // Thuc hien thao tac loai bo hang co tong gia tri cao nhat
    static double[][] dropHighestRow(double[][] target) {
        int rCount = target.length, cCount = target[0].length;

        int targetIdx = 0;
        double currentMax = Double.NEGATIVE_INFINITY;

        for (int i = 0; i < rCount; i++) {
            double lineSum = 0;
            for (int j = 0; j < cCount; j++)
                lineSum += target[i][j];

            if (lineSum > currentMax) {
                currentMax = lineSum;
                targetIdx = i;
            }
        }

        double[][] output = new double[rCount - 1][cCount];
        int pointer = 0;

        for (int i = 0; i < rCount; i++) {
            if (i == targetIdx)
                continue;
            output[pointer++] = target[i].clone();
        }

        return output;
    }

    // Xac dinh tinh chat hinh hoc cua ma tran vuong
    static void evaluateForm(double[][] grid) {
        int dim = grid.length;

        if (dim != grid[0].length) {
            System.out.println("Day khong phai la ma tran vuong!");
            return;
        }

        boolean isTop = true, isBottom = true;

        for (int i = 0; i < dim; i++)
            for (int j = 0; j < dim; j++) {
                if (i > j && grid[i][j] != 0)
                    isTop = false;
                if (i < j && grid[i][j] != 0)
                    isBottom = false;
            }

        if (isTop)
            System.out.println("Phat hien ma tran tam giac phia tren");
        else if (isBottom)
            System.out.println("Phat hien ma tran tam giac phia duoi");
        else
            System.out.println("Ma tran vuong thong thuong");
    }

    // Thuc hien tich cua hai doi tuong ma tran
    static double[][] processMultiplication(double[][] mat1, double[][] mat2) {
        int h1 = mat1.length, w1 = mat1[0].length, w2 = mat2[0].length;

        double[][] res = new double[h1][w2];

        for (int i = 0; i < h1; i++)
            for (int j = 0; j < w2; j++)
                for (int k = 0; k < w1; k++)
                    res[i][j] += mat1[i][k] * mat2[k][j];

        return res;
    }

    // Dao nguoc thu tu hang va cot
    static double[][] rotateAxis(double[][] base) {
        int rowLen = base.length, colLen = base[0].length;
        double[][] flipped = new double[colLen][rowLen];

        for (int i = 0; i < rowLen; i++)
            for (int j = 0; j < colLen; j++)
                flipped[j][i] = base[i][j];

        return flipped;
    }

    public static void main(String[] args) {

        System.out.print("Hay nhap so dong va so cot: ");
        int d = reader.nextInt();
        int c = reader.nextInt();

        System.out.println("Bat dau nhap lieu cho khoi du lieu thu nhat:");
        double[][] blockA = initializeArray(d, c);

        System.out.println("\nNoi dung khoi du lieu A:");
        showDetails(blockA);

        // Kiem tra phan tu thoa dieu kien
        double specialVal = findMinEven(blockA);
        if (specialVal == -1)
            System.out.println("Khong tim thay gia tri chan duong hop le");
        else
            System.out.println("Gia tri chan duong nho nhat: " + specialVal);

        // Xu ly trung binh
        System.out.println("Ket qua trung binh cac cot: " + calcMinColumnAvg(blockA));

        // Bo dong
        System.out.println("\nKet qua sau khi loc bo dong co tong dat dinh:");
        double[][] filtered = dropHighestRow(blockA);
        showDetails(filtered);

        // Kiem tra hinh dang
        evaluateForm(blockA);

        // Phep nhan
        System.out.println("\nNhap du lieu cho khoi tiep theo (kich thuoc dao nguoc):");
        double[][] blockB = initializeArray(c, d);

        double[][] finalResult = processMultiplication(blockA, blockB);

        System.out.println("\nKet qua phep tinh lien hop:");
        showDetails(finalResult);

        // Chuyen doi truc
        System.out.println("\nMa tran sau khi dao truc:");
        double[][] rotated = rotateAxis(finalResult);
        showDetails(rotated);
    }
}
