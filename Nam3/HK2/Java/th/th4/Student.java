public class Student {
    private String mssv;
    private String hoTen;
    private String ngaySinh;
    private double toan;
    private double ly;
    private double hoa;
    private double dtb;

    public Student(String mssv, String hoTen, String ngaySinh, double toan, double ly, double hoa) {
        this.mssv = mssv;
        this.hoTen = hoTen;
        this.ngaySinh = ngaySinh;
        this.toan = toan;
        this.ly = ly;
        this.hoa = hoa;
        this.dtb = (toan + ly + hoa) / 3.0;
        this.dtb = Math.round(this.dtb * 10.0) / 10.0;
    }

    public String getMssv() { return mssv; }
    public void setMssv(String mssv) { this.mssv = mssv; }

    public String getHoTen() { return hoTen; }
    public void setHoTen(String hoTen) { this.hoTen = hoTen; }

    public String getNgaySinh() { return ngaySinh; }
    public void setNgaySinh(String ngaySinh) { this.ngaySinh = ngaySinh; }

    public double getToan() { return toan; }
    public void setToan(double toan) { this.toan = toan; updateDtb(); }

    public double getLy() { return ly; }
    public void setLy(double ly) { this.ly = ly; updateDtb(); }

    public double getHoa() { return hoa; }
    public void setHoa(double hoa) { this.hoa = hoa; updateDtb(); }

    public double getDtb() { return dtb; }

    private void updateDtb() {
        this.dtb = Math.round(((toan + ly + hoa) / 3.0) * 10.0) / 10.0;
    }
}
