#ifndef CONG_H
#define CONG_H
#include<bits/stdc++.h>

using namespace std;

class CGiaoThuong{
    private:
        long long donGia, soHang;
    public:
        CGiaoThuong();
        CGiaoThuong(long long donGia, long long soHang);
        ~CGiaoThuong();
        void Nhap();
        void Xuat();
        long long TinhTien();
};

CGiaoThuong:: CGiaoThuong(){
    this->donGia = 0;
    this->soHang = 0;
}
CGiaoThuong:: CGiaoThuong(long long donGia, long long soHang){
    this->donGia = donGia;
    this->soHang = soHang;
}

void CGiaoThuong:: Nhap(){
    cout << "Nhap don gia: ";
    cin >> donGia;
    cout << "Nhap so hang: ";
    cin >> soHang;
}

void CGiaoThuong:: Xuat(){
    cout << "Don gia: " << donGia << endl;
    cout << "So hang: " << soHang << endl;
}

long long CGiaoThuong:: TinhTien(){
    return donGia * soHang;
}


class CHocThuat {
    private:
        long long triTue;
    public:
        CHocThuat();
        CHocThuat(long long triTue);
        long long getTriTue();
        ~CHocThuat();
        void Nhap();
        void Xuat();
};

CHocThuat:: CHocThuat(){
    this->triTue = 0;
}

CHocThuat:: CHocThuat(long long triTue){
    this->triTue = triTue;
}

void CHocThuat:: Nhap(){
    cout << "Nhap tri tue: ";
    cin >> triTue;
}

void CHocThuat:: Xuat(){
    cout << "Tri tue: " << triTue << endl;
}

long long CHocThuat:: getTriTue(){
    return triTue;
}

class CSucManh {
    private:
        long long sucManh;
    public:
        CSucManh();
        CSucManh(long long sucManh);
        ~CSucManh();
        long long getSucManh();
        void Nhap();
        void Xuat();
};

CSucManh:: CSucManh(){
    this->sucManh = 0;
}
CSucManh:: CSucManh(long long sucManh){
    this->sucManh = sucManh;
}
void CSucManh:: Nhap(){
    cout << "Nhap suc manh: ";
    cin >> sucManh;
}
void CSucManh:: Xuat(){
    cout << "Suc manh: " << sucManh << endl;
}
long long CSucManh:: getSucManh(){
    return sucManh;
}

#endif