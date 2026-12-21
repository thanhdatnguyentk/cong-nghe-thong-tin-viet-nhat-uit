#include<bits/stdc++.h>

using namespace std;

int n, a[32001], dem, k;

int main(){
    cin >> n;
    for (int i = 1; i <= n ; i++ ){
        cin >> a[i];
    }
    cin >> k;
    int l = 1, r = n , m;
    while( l <= r){
        dem++;
        m = floor((l + r) / 2);
        if (a[m] <  k) {
            l = m + 1;
        }
        else if (a[m] > k){
            r = m - 1;
        }
        else {
            cout << m - 1 << endl << dem;
            return 0;
        }

    }
    cout << -1;
}