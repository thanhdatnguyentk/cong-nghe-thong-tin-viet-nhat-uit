#include <bits/stdc++.h>

using namespace std;

struct tinh
{
    long long matinh;
    string tentinh;
    long long danso;
    long long dientich;
    void nhap()
    {
        cout << "Ma tinh: " << endl;
        cin >> matinh;
        cout << "Ten tinh (khong chua dau khoang trang): " << endl;
        cin >> tentinh;
        cout << "Dan so: " << endl;
        cin >> danso;
        cout << "Dien tich: " << endl;
        cin >> dientich;
    }
    void xuat()
    {
        cout << "Ma tinh: " << endl;
        cout << matinh << endl;
        cout << "Ten tinh: " << endl;
        cout << tentinh << endl;
        cout << "Dan so: " << endl;
        cout << danso << endl;
        cout << "Dien tich: " << endl;
        cout << dientich << endl;
    }
};
tinh a[101], ma;
vector<tinh> lon_hon_1_trieu;
long long n, m = LONG_LONG_MIN;
int main()
{
    cin >> n;
    for (auto i = 1; i <= n; i++)
    {
        cout << "Nhap tinh thu " << i <<" :" << endl;
        a[i].nhap();
        if (a[i].danso > 1000000)
            lon_hon_1_trieu.push_back(a[i]);
        if (a[i].dientich > m) {m = a[i].dientich; ma = a[i];}
    }
    cout << " Tinh co dien tich lon nhat: " << endl;
    ma.xuat();
    cout<< endl;
    cout << "Cac tinh co dan so lon hon 1 trieu : " << endl;
    for (auto i : lon_hon_1_trieu)
        i.xuat();
}
