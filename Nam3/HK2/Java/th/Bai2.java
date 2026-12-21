import java.util.ArrayList;
import java.util.List;
import java.util.Scanner;

class Diem {
    double x, y;
    public Diem() {}
    public Diem(double x, double y) { this.x = x; this.y = y; }
    
    public void nhap(Scanner sc, String tenDinh) {
        System.out.print("Nhập x cho " + tenDinh + ": "); x = sc.nextDouble();
        System.out.print("Nhập y cho " + tenDinh + ": "); y = sc.nextDouble();
    }
    
    public void xuat() { System.out.printf("(%.2f, %.2f) ", x, y); }
    
    public double khoangCach(Diem d) {
        return Math.sqrt(Math.pow(x - d.x, 2) + Math.pow(y - d.y, 2));
    }
    
    public void tinhTien(double dx, double dy) { x += dx; y += dy; }
    public void thuPhong(double k) { x *= k; y *= k; }
    public void quay(double rad) {
        double nx = x * Math.cos(rad) - y * Math.sin(rad);
        double ny = x * Math.sin(rad) + y * Math.cos(rad);
        x = nx; y = ny;
    }
}

abstract class DaGiac {
    protected List<Diem> dsDinh = new ArrayList<>();
    
    public abstract void nhap(Scanner sc);
    
    public void xuat() {
        for (Diem d : dsDinh) d.xuat();
        System.out.println();
    }
    
    public void tinhTien(double dx, double dy) {
        for (Diem d : dsDinh) d.tinhTien(dx, dy);
    }
    public void thuPhong(double k) {
        for (Diem d : dsDinh) d.thuPhong(k);
    }
    public void quay(double rad) {
        for (Diem d : dsDinh) d.quay(rad);
    }
    
    public double tinhChuVi() {
        double cv = 0;
        int n = dsDinh.size();
        for (int i = 0; i < n; i++) {
            cv += dsDinh.get(i).khoangCach(dsDinh.get((i + 1) % n));
        }
        return cv;
    }
    
    // Sử dụng công thức Shoelace để tính diện tích đa giác qua tọa độ
    public double tinhDienTich() {
        double dt = 0;
        int n = dsDinh.size();
        for (int i = 0; i < n; i++) {
            Diem d1 = dsDinh.get(i);
            Diem d2 = dsDinh.get((i + 1) % n);
            dt += (d1.x * d2.y - d2.x * d1.y);
        }
        return Math.abs(dt) / 2.0;
    }
}

// CÁC LỚP ĐA GIÁC CỤ THỂ
class TamGiac extends DaGiac {
    public void nhap(Scanner sc) {
        System.out.println("Nhập 3 đỉnh của tam giác:");
        for(int i=1; i<=3; i++) { Diem d = new Diem(); d.nhap(sc, "đỉnh " + i); dsDinh.add(d); }
    }
}

class TuGiac extends DaGiac {
    public void nhap(Scanner sc) {
        System.out.println("Nhập 4 đỉnh của tứ giác (theo thứ tự vòng quanh):");
        for(int i=1; i<=4; i++) { Diem d = new Diem(); d.nhap(sc, "đỉnh " + i); dsDinh.add(d); }
    }
}

class HinhBinhHanh extends DaGiac {
    public void nhap(Scanner sc) {
        System.out.println("Nhập 3 đỉnh liên tiếp của hình bình hành:");
        Diem d1 = new Diem(); d1.nhap(sc, "đỉnh 1"); dsDinh.add(d1);
        Diem d2 = new Diem(); d2.nhap(sc, "đỉnh 2"); dsDinh.add(d2);
        Diem d3 = new Diem(); d3.nhap(sc, "đỉnh 3"); dsDinh.add(d3);
        Diem d4 = new Diem(d1.x + d3.x - d2.x, d1.y + d3.y - d2.y);
        dsDinh.add(d4);
        System.out.print("Đỉnh 4 được nội suy tự động: "); d4.xuat(); System.out.println();
    }
}

class HinhChuNhat extends DaGiac {
    public void nhap(Scanner sc) {
        System.out.println("Nhập tọa độ đỉnh góc trái dưới:");
        Diem d1 = new Diem(); d1.nhap(sc, "đỉnh");
        System.out.print("Nhập chiều dài: "); double w = sc.nextDouble();
        System.out.print("Nhập chiều rộng: "); double h = sc.nextDouble();
        dsDinh.add(new Diem(d1.x, d1.y));
        dsDinh.add(new Diem(d1.x + w, d1.y));
        dsDinh.add(new Diem(d1.x + w, d1.y + h));
        dsDinh.add(new Diem(d1.x, d1.y + h));
    }
}

class HinhVuong extends DaGiac {
    public void nhap(Scanner sc) {
        System.out.println("Nhập tọa độ đỉnh góc trái dưới:");
        Diem d1 = new Diem(); d1.nhap(sc, "đỉnh");
        System.out.print("Nhập độ dài cạnh: "); double a = sc.nextDouble();
        dsDinh.add(new Diem(d1.x, d1.y));
        dsDinh.add(new Diem(d1.x + a, d1.y));
        dsDinh.add(new Diem(d1.x + a, d1.y + a));
        dsDinh.add(new Diem(d1.x, d1.y + a));
    }
}

public class Bai2 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.println("--- 1. TÍNH KHOẢNG CÁCH 2 ĐIỂM ---");
        Diem A = new Diem(); A.nhap(sc, "A");
        Diem B = new Diem(); B.nhap(sc, "B");
        System.out.printf("Khoảng cách AB = %.2f\n", A.khoangCach(B));

        System.out.println("\n--- 2. THAO TÁC ĐA GIÁC ---");
        System.out.println("Chọn loại hình: 1.Tam giác | 2.Tứ giác | 3.Hình bình hành | 4.HCN | 5.Hình vuông");
        System.out.print("Lựa chọn: ");
        int chon = sc.nextInt();
        DaGiac hinh = null;
        switch (chon) {
            case 1: hinh = new TamGiac(); break;
            case 2: hinh = new TuGiac(); break;
            case 3: hinh = new HinhBinhHanh(); break;
            case 4: hinh = new HinhChuNhat(); break;
            case 5: hinh = new HinhVuong(); break;
            default: System.out.println("Không hợp lệ. Mặc định chọn Tam giác."); hinh = new TamGiac();
        }
        
        hinh.nhap(sc);
        System.out.print("\nCác đỉnh của hình: "); hinh.xuat();
        System.out.printf("Chu vi: %.2f | Diện tích: %.2f\n", hinh.tinhChuVi(), hinh.tinhDienTich());

        System.out.print("\nNhập vector tịnh tiến (dx dy): ");
        hinh.tinhTien(sc.nextDouble(), sc.nextDouble());
        System.out.print("Sau khi tịnh tiến: "); hinh.xuat();

        System.out.print("\nNhập hệ số thu phóng (k): ");
        hinh.thuPhong(sc.nextDouble());
        System.out.print("Sau khi thu phóng: "); hinh.xuat();

        System.out.print("\nNhập góc quay (đơn vị độ): ");
        double goc = sc.nextDouble();
        hinh.quay(Math.toRadians(goc));
        System.out.print("Sau khi quay: "); hinh.xuat();
        
        sc.close();
    }
}