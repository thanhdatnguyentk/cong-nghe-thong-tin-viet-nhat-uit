#include<bits/stdc++.h>

using namespace std;

class SoPhuc
{
private:
    int pthuc, pao;
public:
    void Nhap();
    void Xuat();
    void GiaTri();
    SoPhuc operator + (const SoPhuc a){
        SoPhuc result;
        result.pthuc = (this->pthuc + a.pthuc) ;
        result.pao = this->pao + a.pao;
        return result;
    }
    SoPhuc operator - (const SoPhuc a){
        SoPhuc result;
        result.pthuc = (pthuc - a.pthuc) ;
        result.pao = this->pao - a.pao;
        return result;
    }
    SoPhuc operator * ( const SoPhuc a){
        SoPhuc result;
        result.pthuc = this->pthuc * a.pthuc - this->pao * a.pao;
        result.pao = this->pthuc * a.pao + this->pao * a.pthuc;
        return result;
    }
    SoPhuc operator / ( const SoPhuc a){
        SoPhuc result;
        result.pthuc = (pthuc * a.pthuc + pao * a.pao)/(a.pthuc* a.pthuc + a.pao * a.pao);
        result.pao = (pao * a.pthuc - pthuc * a.pao)/(a.pthuc* a.pthuc + a.pao * a.pao);
        return result;
    }
};

void SoPhuc::Nhap(){
    cin >> pao >> pthuc;
}

void SoPhuc::Xuat(){
    cout << pao <<" + " << pthuc << "i" << endl;
}

void SoPhuc::GiaTri(){
    double giatri = pthuc / pao;
    cout << giatri;   
}

int main(){
    SoPhuc a, b, c;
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
