#include <bits/stdc++.h>

using namespace std;

struct donthuc
{
	double heso;
	long long somu;


	void nhap()
	{
		cout << "Nhap he so ";
		cin >> heso;
		cout << "Nhap so mu ";
		cin >> somu;
	}
	void xuat()
	{
		cout << heso;
		cout << "x^";
		cout << somu;
		cout << endl;
	}
	donthuc operator+(const donthuc &a) const
	{
		donthuc res;
		if (somu == a.somu)
		{
			res.somu = somu;
			res.heso = heso + a.heso;
		}
		else
		{
			res.heso = 0;
			res.somu = -1;
		}
		return res;
	}
	donthuc operator-(const donthuc &a) const
	{
		donthuc res;
		if (somu == a.somu)
		{
			res.somu = somu;
			res.heso = heso - a.heso;
		}
		else
		{
			res.heso = 0;
			res.somu = -1;
		}
		return res;
	}
	donthuc operator*(const donthuc &a) const
	{
		donthuc res;
		res.somu = somu + a.somu;
		res.heso = heso * a.heso;
		return res;
	}
	donthuc operator/(const donthuc &a) const
	{
		donthuc res;
		res.somu = somu - a.somu;
		res.heso = heso / a.heso;
		return res;
	}
};

// void nhap(donthuc* a){

// 	cin >> a->heso >> a->somu;

// }
int n;
donthuc c[100];
donthuc *nhap(int n)
{
	for (int i = 0; i < n; i++)
	{
		(c + i)->nhap();
		// cout << &((c+i)->heso) << " "<< &((c+i)->somu) << endl;
	}
	donthuc *a = c;
	return a;
}

void xuat(donthuc *c, int n)
{
	for (int i = 0; i < n; i++)
	{
		cout << (c+i)->heso << " "<< (c+i)->somu << endl;
		// cout << &((c+i)->heso) << " "<< &((c+i)->somu) << endl;
	}
}
donthuc* nhap(){
	donthuc *b = new donthuc;
	b->nhap();
	return b;
}
donthuc *a = new donthuc, *b;

int main()
{
	donthuc *c;
	c = nhap();
	c->xuat();
	// a->nhap();

	// cout << a->heso << " " << a->somu;
	// b.nhap();
	// donthuc tong = a + b, hieu = a - b, tich = a * b, thuong = a / b;
	// cout << "Tong cua don thu la :";
	// tong.xuat();
	// cout << endl
	// 	 << "Hieu cua don thu la :";
	// hieu.xuat();
	// cout << endl
	// 	 << "Tich cua don thu la :";
	// tich.xuat();
	// cout << endl
	// 	 << "Thuong cua don thu la :";
	// thuong.xuat();
}
