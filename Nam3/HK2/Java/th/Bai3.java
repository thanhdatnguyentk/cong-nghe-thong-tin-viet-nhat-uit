import java.util.ArrayList;
import java.util.List;
import java.util.Scanner;

// --- Giao diện (Interface) đặc điểm riêng ---
interface IChay { void chay(); }
interface IGam { void gam(); }
interface IBoi { void boi(); }
interface IBo { void bo(); }
interface IBay { void bay(); }

// --- Lớp Trừu Tượng Động Vật ---
abstract class DongVat {
    protected String ten;
    protected String moTa;

    public DongVat(String ten, String moTa) {
        this.ten = ten;
        this.moTa = moTa;
    }

    public String getTen() { return ten; }
    public abstract void tiengKeu();

    public void hienThiThongTin() {
        System.out.printf("- Tên: %-15s | Mô tả: %s\n", ten, moTa);
        System.out.print("  + Tiếng kêu: "); tiengKeu();
        System.out.print("  + Khả năng riêng: ");
        // Đa hình: Lấy đúng hành động dựa vào interface loài vật kế thừa
        if (this instanceof IChay) ((IChay) this).chay();
        if (this instanceof IGam) ((IGam) this).gam();
        if (this instanceof IBoi) ((IBoi) this).boi();
        if (this instanceof IBo) ((IBo) this).bo();
        if (this instanceof IBay) ((IBay) this).bay();
        System.out.println();
    }
}

// --- CÁC LOÀI VẬT CỤ THỂ ---
class Cho extends DongVat implements IChay {
    public Cho(String ten, String moTa) { super(ten, moTa); }
    public void tiengKeu() { System.out.println("Gâu gâu"); }
    public void chay() { System.out.print("[Chạy] "); }
}
class Meo extends DongVat implements IChay {
    public Meo(String ten, String moTa) { super(ten, moTa); }
    public void tiengKeu() { System.out.println("Meo meo"); }
    public void chay() { System.out.print("[Chạy] "); }
}
class Ho extends DongVat implements IChay, IGam {
    public Ho(String ten, String moTa) { super(ten, moTa); }
    public void tiengKeu() { System.out.println("Grào grào"); }
    public void chay() { System.out.print("[Chạy] "); }
    public void gam() { System.out.print("[Gầm] "); }
}
class CaHeo extends DongVat implements IBoi {
    public CaHeo(String ten, String moTa) { super(ten, moTa); }
    public void tiengKeu() { System.out.println("Éc éc"); }
    public void boi() { System.out.print("[Bơi] "); }
}
class CaSau extends DongVat implements IBoi, IBo {
    public CaSau(String ten, String moTa) { super(ten, moTa); }
    public void tiengKeu() { System.out.println("Khẹc khẹc"); }
    public void boi() { System.out.print("[Bơi] "); }
    public void bo() { System.out.print("[Bò] "); }
}
class ChimCuMeo extends DongVat implements IBay {
    public ChimCuMeo(String ten, String moTa) { super(ten, moTa); }
    public void tiengKeu() { System.out.println("Cú cú"); }
    public void bay() { System.out.print("[Bay] "); }
}
class ChimBoNong extends DongVat implements IBoi, IChay, IBay {
    public ChimBoNong(String ten, String moTa) { super(ten, moTa); }
    public void tiengKeu() { System.out.println("Quạc quạc"); }
    public void boi() { System.out.print("[Bơi] "); }
    public void chay() { System.out.print("[Chạy] "); }
    public void bay() { System.out.print("[Bay] "); }
}

// --- LỚP CHUỒNG ---
class Chuong {
    private String maChuong;
    private List<DongVat> dsDongVat;

    public Chuong(String maChuong) {
        this.maChuong = maChuong;
        dsDongVat = new ArrayList<>();
    }

    public String getMaChuong() { return maChuong; }

    public void themConVat(DongVat dv) {
        dsDongVat.add(dv);
        System.out.println("-> Thêm " + dv.getTen() + " vào chuồng " + maChuong + " thành công.");
    }

    public void xoaConVat(String ten) {
        boolean kq = dsDongVat.removeIf(dv -> dv.getTen().equalsIgnoreCase(ten));
        if (kq) System.out.println("-> Xóa thú " + ten + " thành công.");
        else System.out.println("-> Không tìm thấy con vật tên: " + ten);
    }

    public void hienThi() {
        System.out.println("=== CHUỒNG MÃ: " + maChuong + " ===");
        if (dsDongVat.isEmpty()) System.out.println(" (Chuồng trống)");
        for (DongVat dv : dsDongVat) dv.hienThiThongTin();
    }
}

// --- LỚP VƯỜN THÚ ---
class VuonThu {
    private List<Chuong> dsChuong = new ArrayList<>();

    public void themChuong(String ma) {
        for (Chuong c : dsChuong) {
            if (c.getMaChuong().equalsIgnoreCase(ma)) {
                System.out.println("-> Mã chuồng đã tồn tại."); return;
            }
        }
        dsChuong.add(new Chuong(ma));
        System.out.println("-> Đã thêm chuồng " + ma);
    }

    public void xoaChuong(String ma) {
        boolean kq = dsChuong.removeIf(c -> c.getMaChuong().equalsIgnoreCase(ma));
        if (kq) System.out.println("-> Đã xóa chuồng " + ma);
        else System.out.println("-> Không tìm thấy chuồng " + ma);
    }

    public Chuong timChuong(String ma) {
        for (Chuong c : dsChuong) {
            if (c.getMaChuong().equalsIgnoreCase(ma)) return c;
        }
        return null;
    }

    public void hienThi() {
        System.out.println("\n========== DANH SÁCH VƯỜN THÚ ==========");
        if (dsChuong.isEmpty()) System.out.println("Vườn thú hiện không có chuồng nào.");
        for (Chuong c : dsChuong) c.hienThi();
        System.out.println("========================================");
    }
}

public class Bai3 {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        VuonThu vuonThu = new VuonThu();
        
        // Thêm dữ liệu mẫu sẵn
        vuonThu.themChuong("C01");
        Chuong c1 = vuonThu.timChuong("C01");
        c1.themConVat(new Ho("Hổ Bengal", "Lông vằn cảm"));
        c1.themConVat(new CaHeo("Cá Heo Xanh", "Thông minh"));

        int chon;
        do {
            System.out.println("\n--- MENU QUẢN LÝ VƯỜN THÚ ---");
            System.out.println("1. Thêm chuồng");
            System.out.println("2. Xóa chuồng");
            System.out.println("3. Thêm con vật vào chuồng");
            System.out.println("4. Xóa con vật khỏi chuồng");
            System.out.println("5. Hiển thị toàn bộ vườn thú");
            System.out.println("0. Thoát");
            System.out.print("Chọn chức năng: ");
            chon = sc.nextInt();
            sc.nextLine(); // Xóa bộ đệm

            switch (chon) {
                case 1:
                    System.out.print("Nhập mã chuồng mới: ");
                    vuonThu.themChuong(sc.nextLine());
                    break;
                case 2:
                    System.out.print("Nhập mã chuồng cần xóa: ");
                    vuonThu.xoaChuong(sc.nextLine());
                    break;
                case 3:
                    System.out.print("Nhập mã chuồng cần thêm thú: ");
                    Chuong cThem = vuonThu.timChuong(sc.nextLine());
                    if (cThem != null) {
                        System.out.println("Chọn loài: 1.Chó, 2.Mèo, 3.Hổ, 4.Cá heo, 5.Cá sấu, 6.Cú mèo, 7.Bồ nông");
                        System.out.print("Nhập số của loài: "); int loai = sc.nextInt(); sc.nextLine();
                        System.out.print("Nhập tên gọi: "); String ten = sc.nextLine();
                        System.out.print("Nhập mô tả: "); String moTa = sc.nextLine();
                        DongVat dv = null;
                        switch (loai) {
                            case 1: dv = new Cho(ten, moTa); break;
                            case 2: dv = new Meo(ten, moTa); break;
                            case 3: dv = new Ho(ten, moTa); break;
                            case 4: dv = new CaHeo(ten, moTa); break;
                            case 5: dv = new CaSau(ten, moTa); break;
                            case 6: dv = new ChimCuMeo(ten, moTa); break;
                            case 7: dv = new ChimBoNong(ten, moTa); break;
                            default: System.out.println("Lựa chọn không hợp lệ.");
                        }
                        if (dv != null) cThem.themConVat(dv);
                    } else {
                        System.out.println("-> Mã chuồng không tồn tại.");
                    }
                    break;
                case 4:
                    System.out.print("Nhập mã chuồng đang chứa con vật: ");
                    Chuong cXoa = vuonThu.timChuong(sc.nextLine());
                    if (cXoa != null) {
                        System.out.print("Nhập TÊN con vật cần xóa: ");
                        cXoa.xoaConVat(sc.nextLine());
                    } else {
                        System.out.println("-> Mã chuồng không tồn tại.");
                    }
                    break;
                case 5:
                    vuonThu.hienThi();
                    break;
            }
        } while (chon != 0);
        sc.close();
    }
}