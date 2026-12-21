#include"CanBo.h"
#include<iostream>
using namespace std;
int main() {
    vector<CanBo*> danhSachCanBo;

    nhapDanhSachCanBo(danhSachCanBo);
    cout << "\nDanh sach can bo:\n";
    xuatDanhSachCanBo(danhSachCanBo);

    double tongLuong = tinhTongLuong(danhSachCanBo);
    cout << "\nTong tien luong ma cong ty ABC phai tra: " << tongLuong << endl;

    for (CanBo* canBo : danhSachCanBo) {
        delete canBo;
    }

    return 0;
}