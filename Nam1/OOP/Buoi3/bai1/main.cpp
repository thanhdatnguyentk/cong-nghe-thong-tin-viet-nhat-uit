#include<bits/stdc++.h>

using namespace std;

class PhanSo
{
private:
    int mau, tu;
public:
    void Nhap();
    void Xuat();
    void GiaTri();
    PhanSo operator + (const PhanSo a){
        PhanSo result;
        result.mau = (this->mau * a.mau) ;
        result.tu = this->tu * a.mau + a.tu * this->mau;
        return result;
    }
    PhanSo operator - (const PhanSo a){
        PhanSo result;
        result.mau = (mau * a.mau) ;
        result.tu = tu * a.mau - a.tu * mau;
        return result;
    }
    PhanSo operator * ( const PhanSo a){
        PhanSo result;
        result.mau = mau * a.mau;
        result.tu = tu * a.tu;
        return result;
    }
    PhanSo operator / ( const PhanSo a){
        PhanSo result;
        result.mau = mau * a.tu;
        result.tu = tu * a.mau;
        return result;
    }
};

void PhanSo::Nhap(){
    cin >> tu >> mau;
}

void PhanSo::Xuat(){
    cout << tu <<"/" << mau << endl;
}

void PhanSo::GiaTri(){
    double giatri = mau / tu;
    cout << giatri;   
}

int main(){
    PhanSo a, b, c;
    a.Nhap();
    b.Nhap();

    c = a + b;
    cout << " + :" << endl;
    c.Xuat();

    c = a - b;
    cout << " - :" << endl;
    c.Xuat();
    
    c = a * b;
    cout << " * :" << endl;
    c.Xuat();

    c = a / b;
    cout << " / :" << endl;
    c.Xuat();

    
}
