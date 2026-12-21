public class baitap3 {
    public static void main(String[] args) {
        int rows = 21;
        int cols = 53;
        int centerX = cols / 2; // Vị trí 26
        int centerY = 10; // Dòng trung tâm (dòng có nhiều dấu chấm nhất)

        for (int y = 0; y < rows; y++) {
            for (int x = 0; x < cols; x++) {
                char c = '*'; // Mặc định là dấu sao

                // Tính toán khoảng cách tới tâm
                int dx = Math.abs(x - centerX);
                int dy = Math.abs(y - centerY);

                // Logic vẽ hình kim cương bằng dấu chấm và ký tự đặc biệt
                if (y == 4 && x == centerX)
                    c = '+';
                else if (y == 5 && dx <= 1 && dy == 5)
                    c = (dx == 0) ? '.' : '+';
                else if (y == 6 && dx <= 1 && dy == 4)
                    c = (dx == 0) ? '.' : ':';
                else if (y == 7 && dx <= 3 && dy == 3) {
                    if (dx == 3)
                        c = '=';
                    else if (dx == 0)
                        c = '.';
                    else if (x > centerX)
                        c = '-';
                    else
                        c = '.';
                } else if (y == 8) {
                    if (dx <= 3)
                        c = (dx == 0) ? '.' : (dx == 1 ? '.' : (dx == 2 ? '.' : ':'));
                    else if (dx >= 4 && dx <= 10)
                        c = '=';
                    else if (dx == 11)
                        c = '+';
                } else if (y == 9 && dx <= 9)
                    c = (dx == 9) ? '+' : '.';
                else if (y == 10 && dx <= 6)
                    c = (dx == 6) ? '-' : '.';
                else if (y == 11 && dx <= 4)
                    c = (dx == 4) ? '.' : '.'; // Đoạn này toàn chấm
                else if (y == 12 && dx <= 5)
                    c = (dx == 5) ? '=' : '.';
                else if (y == 13 && dx <= 5) {
                    if (dx <= 1)
                        c = '*';
                    else if (dx == 2)
                        c = ':';
                    else
                        c = '.';
                } else if (y == 14 && dx <= 6) {
                    if (dx <= 3)
                        c = '*';
                    else if (dx == 4)
                        c = '+';
                    else if (dx == 5)
                        c = ':';
                    else
                        c = ':';
                }

                System.out.print(c);
            }
            System.out.println(); // Xuống dòng
        }
    }
}