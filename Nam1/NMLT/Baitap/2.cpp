#include <bits/stdc++.h>

using namespace std;

struct diem
{
    double x, y;
    void nhap()
    {
        cout << "X: ";
        cin >> x;
        cout << "Y: ";
        cin >> y;
    }
    void xuat()
    {
        cout << "X: ";
        cout << x;
        cout << " Y: ";
        cout << y;
        cout << endl;
    }
};

double khoang_cach(diem a, diem b)
{
    return sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y));
}

const diem O = {0, 0};
diem a[10001], mi, ma;
int n, nho = INT16_MAX, lon = INT16_MIN;
int main()
{
    cout << " Nhap so luong diem: " << endl;
    cin >> n;
    for (auto i = 1; i <= n; i++)
    {
        cout << endl
             << "Moi nhap diem thu " << i << " :";
        a[i].nhap();
        if (nho > khoang_cach(a[i], O))
        {
            mi = a[i];
            nho = khoang_cach(a[i], O);
        }
        if (lon < khoang_cach(a[i], O))
        {
            ma = a[i];
            lon = khoang_cach(a[i], O);
        }
    }
    cout << " Diem lon nhat: " << endl;
    ma.xuat();
    cout << " Diem nho nhat: " << endl;
    mi.xuat();
}
