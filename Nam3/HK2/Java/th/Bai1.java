import java.util.ArrayList;
import java.util.Scanner;

class SinhVien {
    private int mssv;
    private String hoTen;
    private double diemGiaiTich, diemVatLy, diemNMLT, diemTB;

    public void nhap(Scanner sc) {
        System.out.print("Nhập mã số sinh viên: ");
        mssv = sc.nextInt();
        sc.nextLine(); // Xóa bộ đệm sau khi nhập số
        System.out.print("Nhập họ tên sinh viên: ");
        hoTen = sc.nextLine();
        System.out.print("Nhập điểm Giải tích: ");
        diemGiaiTich = sc.nextDouble();
        System.out.print("Nhập điểm Vật lý: ");
        diemVatLy = sc.nextDouble();
        System.out.print("Nhập điểm Nhập môn lập trình: ");
        diemNMLT = sc.nextDouble();
        
        // Tính điểm trung bình
        diemTB = (diemGiaiTich + diemVatLy + diemNMLT) / 3.0;
    }

    public void xuat() {
        System.out.printf("MSSV: %d - Họ tên: %-15s - GT: %.2f - VL: %.2f - NMLT: %.2f - ĐTB: %.2f\n", 
            mssv, hoTen, diemGiaiTich, diemVatLy, diemNMLT, diemTB);
    }

    public double getDiemTB() { return diemTB; }
    public double getDiemNMLT() { return diemNMLT; }
}

public class Bai1 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        ArrayList<SinhVien> ds = new ArrayList<>();
        
        System.out.print("Nhập số lượng sinh viên: ");
        int n = sc.nextInt();
        for (int i = 0; i < n; i++) {
            System.out.println("--- Sinh viên thứ " + (i + 1) + " ---");
            SinhVien sv = new SinhVien();
            sv.nhap(sc);
            ds.add(sv);
        }

        // 3. Danh sách sinh viên nhận học bổng
        System.out.println("\n--- DANH SÁCH SINH VIÊN NHẬN HỌC BỔNG ---");
        boolean coHocBong = false;
        for (SinhVien sv : ds) {
            if (sv.getDiemTB() >= 8.0 && sv.getDiemNMLT() >= 9.0) {
                sv.xuat();
                coHocBong = true;
            }
        }
        if (!coHocBong) System.out.println("Không có sinh viên nào thỏa điều kiện.");

        // 4. Sinh viên có điểm TB cao nhất
        System.out.println("\n--- SINH VIÊN CÓ ĐIỂM TRUNG BÌNH CAO NHẤT ---");
        if (!ds.isEmpty()) {
            double maxDTB = ds.get(0).getDiemTB();
            for (SinhVien sv : ds) {
                if (sv.getDiemTB() > maxDTB) maxDTB = sv.getDiemTB();
            }
            // In ra những SV có điểm bằng với max (Sử dụng Math.abs để xử lý sai số cho số thực double)
            for (SinhVien sv : ds) {
                if (Math.abs(sv.getDiemTB() - maxDTB) < 1e-5) {
                    sv.xuat();
                }
            }
        }

        // 5. Sắp xếp giảm dần theo điểm TB và in top 10
        System.out.println("\n--- TOP 10 SINH VIÊN CÓ ĐIỂM TRUNG BÌNH CAO NHẤT ---");
        ds.sort((sv1, sv2) -> Double.compare(sv2.getDiemTB(), sv1.getDiemTB()));
        int limit = Math.min(10, ds.size());
        for (int i = 0; i < limit; i++) {
            ds.get(i).xuat();
        }
        
        sc.close();
    }
}