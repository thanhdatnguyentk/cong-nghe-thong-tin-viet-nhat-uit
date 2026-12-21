#include<bits/stdc++.h>

using namespace std;

struct Data{
    double x, y, z;

};

int main(){
    long long n;
    cin >> n;
    Data a[n + 1];
    for (long long i = 0; i < n; i++){
        cin >> a[i].x >> a[i].y >> a[i].z;
    }
    long long q;
    cin >> q;
    for (long long i = 0; i < q; i++){
        double x, y, z;
        cin >> x >> y >> z;
        long long dem = 1;
        long long l = 0, r = n - 1;
        bool ktra = false;
        while (l <= r){
            long long mid = (l + r) / 2;
            if (a[mid].x == x && a[mid].y == y && a[mid].z == z){
                cout << dem << endl;
                ktra = true;
                break;
            }
            if (a[mid].x < x || (a[mid].x == x && a[mid].y < y) || (a[mid].x == x && a[mid].y == y && a[mid].z < z)){
                l = mid + 1;
            }
            else{
                r = mid - 1;
            }
            dem++;
        }
        if (ktra == false){
            cout << "KHONG" << endl;
        }
    }
}