#include<bits/stdc++.h>

using namespace std;

class Candidate{
    private:
        string ma;
        string name;
        string birthday;
    public:
        int toan, van, anh;
        void nhap();
        void xuat();
};

void Candidate::nhap(){
    cout << "Moi nhap ma: " << endl;
    cin >> this->ma;
    cout << "Moi nhap ten: " << endl;
    cin.ignore();
    getline(cin,this->name);
    cout << "Moi nhap ngay thang nam sinh: " << endl;
    cin >> this->birthday;
    cout << "Moi nhap diem toan: " << endl;
    cin >> this->toan;
    cout << "Moi nhap diem van: " << endl;
    cin >> this->van;
    cout << "Moi nhap diem anh: " << endl;
    cin >> this->anh;
}

void Candidate::xuat(){
    cout << "ma: " << endl;
    cout << this->ma << endl;
    cout << "ten: " << endl;
    cout << this->name << endl;
    cout << "ngay thang nam sinh: " << endl;
    cout << this->birthday << endl;
    cout << "diem toan: " << endl;
    cout << this->toan << endl;
    cout << "diem van: " << endl;
    cout << this->van << endl;
    cout << "diem anh: " << endl;
    cout << this->anh << endl;
}


class TestCandidate{
    private:
        int SoLuong;
        Candidate *p;
    public:
        void nhap();
        void xuat();
        void ktr();
};

void TestCandidate::nhap(){
    cout <<" Nhap so luong:";
    cin >> this->SoLuong;
    this->p = new Candidate[SoLuong];
    for (int i = 0 ; i < SoLuong; i++)
        {
            cout << " THi sinh thu " << i << endl;
            (p+i)->nhap();
        }
}

void TestCandidate::xuat(){
    for (int i = 0 ; i < SoLuong; i++)
        (p+i)->xuat();
}

void TestCandidate::ktr(){
    for (int i = 0 ; i < SoLuong; i++)
        {
            int sum = (p+i)->toan+(p+i)->van+(p+i)->anh;
            if (sum > 15)   (p+i)->xuat();
        }
}


int main(){
    Candidate a;
    TestCandidate b;
    b.nhap();
    b.ktr();
    
}
