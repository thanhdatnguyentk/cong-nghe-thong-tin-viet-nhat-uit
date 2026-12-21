#include<bits/stdc++.h>

using namespace std;

struct donthuc{
    long long heso;
    long long somu;
    donthuc nhap(){
        cin >> heso;
        cin >> somu;
    }
    donthuc xuat(){
        cout << heso;
        cout << somu;
    }
    donthuc operator +(const donthuc& a) const{
        donthuc res;
        if (somu == a.somu)
            {
                res.somu = somu;
                res.heso = heso + a.heso;
            }
        else {
            res.heso = 0;
            res.somu = -1;
        }
        return res;
    }
};
donthuc a, b;
int main(){
    a.nhap();
    b.nhap();
    donthuc tong = a + b;
    tong.xuat();
}





