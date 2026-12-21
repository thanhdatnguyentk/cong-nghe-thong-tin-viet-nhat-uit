import java.util.Scanner;

public class BT1_23520261 {
    public static void main(String[] args) {
        Scanner scanner = new Scanner(System.in);

        System.out.print("Nhập vào số giây (số nguyên): ");
        int tongGiay = scanner.nextInt();

        int soGio = tongGiay / 3600;    

        int giayConLai = tongGiay % 3600;

        int soPhut = giayConLai / 60;

        int soGiay = giayConLai % 60;

        System.out.println("--- Kết quả ---");
        System.out.println("Số Giờ : " + soGio);
        System.out.println("Số Phút : " + soPhut);
        System.out.println("Số Giây : " + soGiay);

        scanner.close();
    }
}