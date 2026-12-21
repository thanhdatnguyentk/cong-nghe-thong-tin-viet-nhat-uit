#ifndef HOANGTU_H
#define HOANGTU_H
#include<bits/stdc++.h>

using namespace std;

class HoangTu{
    private:
        long long tien, tritue, sucmanh;
    public:
        HoangTu();
        HoangTu(long long tien, long long tritue, long long sucmanh);
        // ~HoangTu();
        long long getTien();
        long long getTritue();
        long long getSucmanh();
        void setTien(long long tien);
        void setTritue(long long tritue);
        void setSucmanh(long long sucmanh);
        void Nhap();
        void Xuat();
};

HoangTu:: HoangTu(){
    this->tien = 0;
    this->tritue = 0;
    this->sucmanh = 0;
}

HoangTu:: HoangTu(long long tien, long long tritue, long long sucmanh){
    this->tien = tien;
    this->tritue = tritue;
    this->sucmanh = sucmanh;
}

void HoangTu:: Nhap(){
    cout << "Nhap tien: ";
    cin >> tien;
    cout << "Nhap tri tue: ";
    cin >> tritue;
    cout << "Nhap suc manh: ";
    cin >> sucmanh;
}

void HoangTu:: Xuat(){
    cout << "Tien: " << tien << endl;
    cout << "Tri tue: " << tritue << endl;
    cout << "Suc manh: " << sucmanh << endl;
}
long long HoangTu:: getTien(){
    return tien;
}
long long HoangTu:: getTritue(){
    return tritue;
}
long long HoangTu:: getSucmanh(){
    return sucmanh;
}
void HoangTu:: setTien(long long tien){
    this->tien = tien;
}
void HoangTu:: setTritue(long long tritue){
    this->tritue = tritue;
}
void HoangTu:: setSucmanh(long long sucmanh){
    this->sucmanh = sucmanh;
}

#endif