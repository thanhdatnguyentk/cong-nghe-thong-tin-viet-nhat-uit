#include "Cong.h"
#include "HoangTu.h"
#include <bits/stdc++.h>

using namespace std;

int main()
{
    vector<Cong *> ds;
    int n;
    cout << "Nhap so luong cong: ";
    cin >> n;
    for (int i = 0; i < n; i++)
    {
        int loai;
        cout << "Nhap loai cong (1: Giao thuong, 2: Hoc thuat, 3: Suc manh):";
        cin >> loai;
        while (loai < 1 || loai > 3)
        {
            cout << "Nhap lai loai cong (1: Giao thuong, 2: Hoc thuat, 3: Suc manh):";
            cin >> loai;
        }
        if (loai == 1)
        {
            CGiaoThuong *a = new CGiaoThuong();
            a->Nhap();
            ds.push_back(a);
        }
        else if (loai == 2)
        {
            CHocThuat *a = new CHocThuat();
            a->Nhap();
            ds.push_back(a);
        }
        else
        {
            CSucManh *a = new CSucManh();
            a->Nhap();
            ds.push_back(a);
        }
    }
    HoangTu a;
    cout << "Nhap thong so cua hoang tu: " << endl;
    a.Nhap();
    bool c1 = false, c2 = false, c3 = false;
    long long tien = a.getTien(), tritue = a.getTritue(), sucmanh = a.getSucmanh();
    for (auto i : ds)
    {
        if (i->TenCong() == "Giao thuong")
        {
            if (i <= tien)
            {
                c1 = true;
                tien -= i->TinhTien();
                break;
            }
        }
        else if (i->TenCong() == "Hoc thuat")
        {

            if (i->getTriTue() <= tritue)
            {
                c2 = true;
                break;
            }
        }
        else
        {
            if (i->getSucManh() <= sucmanh)
            {
                c3 = true;
                break;
            }
        
        }
    }
    freopen("RESULT.OUT", "w", stdout);
    if (c1 && c2 && c3)
    {
        cout << "Hoang tu co the cuu duoc cong chua. Thong so cua hoang tu sau khi vuot cong:" << endl;
        cout << "Tien: " << tien << endl;
        cout << "Tri tue: " << tritue << endl;
        cout << "Suc manh: " << sucmanh << endl;
        a.setTien(tien);
        a.setTritue(tritue);
        a.setSucmanh(sucmanh);
    }
    else
    {
        cout << "Hoang tu khong the chien dau";
    }
    return 0;
}