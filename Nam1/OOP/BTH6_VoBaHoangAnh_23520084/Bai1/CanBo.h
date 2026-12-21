#ifndef CANBO_H
#define CANBO_H

#include <iostream>
#include <vector>
#include <string>

using namespace std;

class CanBo {
protected:
    string maSo;
    string hoTen;
    string ngaySinh;

public:
    double luong;
    CanBo(string maSo, string hoTen, string ngaySinh);

    virtual void tinhLuong() = 0;

    virtual void nhapThongTin();

    virtual void xuatThongTin() const;

    virtual ~CanBo() {}
};

class CanBoBienChe : public CanBo {
private:
    double luongCoBan;
    double heSoLuong;
    double heSoPhuCap;

public:
    CanBoBienChe(string maSo, string hoTen, string ngaySinh, double luongCoBan, double heSoLuong, double heSoPhuCap);

    void tinhLuong() override;

    void nhapThongTin() override;

    void xuatThongTin() const override;
};

class CanBoHopDong : public CanBo {
private:
    double tienCong;
    int soNgayCong;
    double heSoVuotGio;

public:
    CanBoHopDong(string maSo, string hoTen, string ngaySinh, double tienCong, int soNgayCong, double heSoVuotGio);

    void tinhLuong() override;

    void nhapThongTin() override;

    void xuatThongTin() const override;
};

void nhapDanhSachCanBo(vector<CanBo*> &danhSach);

void xuatDanhSachCanBo(const vector<CanBo*> &danhSach);

double tinhTongLuong(const vector<CanBo*> &danhSach);

CanBo::CanBo(string maSo, string hoTen, string ngaySinh)
    : maSo(maSo), hoTen(hoTen), ngaySinh(ngaySinh), luong(0) {}

void CanBo::nhapThongTin() {
    cout << "Nhap ma so: ";
    cin >> maSo;
    cout << "Nhap ho ten: ";
    cin.ignore();
    getline(cin, hoTen);
    cout << "Nhap ngay sinh: ";
    cin >> ngaySinh;
}

void CanBo::xuatThongTin() const {
    cout << "Ma so: " << maSo << ", Ho ten: " << hoTen
         << ", Ngay sinh: " << ngaySinh << ", Luong: " << luong << endl;
}

CanBoBienChe::CanBoBienChe(string maSo, string hoTen, string ngaySinh, double luongCoBan, double heSoLuong, double heSoPhuCap)
    : CanBo(maSo, hoTen, ngaySinh), luongCoBan(luongCoBan), heSoLuong(heSoLuong), heSoPhuCap(heSoPhuCap) {}

void CanBoBienChe::tinhLuong() {
    luong = luongCoBan * heSoLuong * heSoPhuCap;
}

void CanBoBienChe::nhapThongTin() {
    CanBo::nhapThongTin();
    cout << "Nhap luong co ban: ";
    cin >> luongCoBan;
    cout << "Nhap he so luong: ";
    cin >> heSoLuong;
    cout << "Nhap he so phu cap: ";
    cin >> heSoPhuCap;
}

void CanBoBienChe::xuatThongTin() const {
    CanBo::xuatThongTin();
    cout << "Luong co ban: " << luongCoBan << ", He so luong: " << heSoLuong << ", He so phu cap: " << heSoPhuCap << endl;
}

CanBoHopDong::CanBoHopDong(string maSo, string hoTen, string ngaySinh, double tienCong, int soNgayCong, double heSoVuotGio)
    : CanBo(maSo, hoTen, ngaySinh), tienCong(tienCong), soNgayCong(soNgayCong), heSoVuotGio(heSoVuotGio) {}

void CanBoHopDong::tinhLuong() {
    luong = tienCong * soNgayCong * heSoVuotGio;
}

void CanBoHopDong::nhapThongTin() {
    CanBo::nhapThongTin();
    cout << "Nhap tien cong: ";
    cin >> tienCong;
    cout << "Nhap so ngay cong: ";
    cin >> soNgayCong;
    cout << "Nhap he so vuot gio: ";
    cin >> heSoVuotGio;
}

void CanBoHopDong::xuatThongTin() const {
    CanBo::xuatThongTin();
    cout << "Tien cong: " << tienCong << ", So ngay cong: " << soNgayCong << ", He so vuot gio: " << heSoVuotGio << endl;
}

void nhapDanhSachCanBo(vector<CanBo*> &danhSach) {
    int loai;
    cout << "Nhap so luong can bo: ";
    int n;
    cin >> n;

    for (int i = 0; i < n; ++i) {
        cout << "Chon loai can bo (1. Can bo bien che, 2. Can bo hop dong): ";
        cin >> loai;
        CanBo* canBo = nullptr;

        if (loai == 1) {
            canBo = new CanBoBienChe("", "", "", 0, 0, 0);
        } else if (loai == 2) {
            canBo = new CanBoHopDong("", "", "", 0, 0, 0);
        } else {
            cout << "Loai can bo khong hop le!" << endl;
            --i;
            continue;
        }

        canBo->nhapThongTin();
        canBo->tinhLuong();
        danhSach.push_back(canBo);
    }
}

void xuatDanhSachCanBo(const vector<CanBo*> &danhSach) {
    for (const CanBo* canBo : danhSach) {
        canBo->xuatThongTin();
    }
}

double tinhTongLuong(const vector<CanBo*> &danhSach) {
    double tongLuong = 0;
    for (const CanBo* canBo : danhSach) {
        tongLuong += canBo->luong;
    }
    return tongLuong;
}
#endif //
