#include<bits/stdc++.h>

using namespace std;

int t, n, k, a[100005], pp[100005];

int main(){
    cin >> t;
    while(t--){
        cin >> n >> k;
        int dem = 0 , dem1 = 0 , dem2 = 0 ;
        for (int i = 1; i <= n ; i++){
            cin >> a[i];
            if (pp[a[i]] == 0) {
                dem++;
            }
            pp[a[i]]++;
        }
        if ((dem  < k) || (dem > 2 * k)) {
            cout << "NO" << endl;
            continue;
        }
        for (int i = 1; i <= 100005 ; i++){
            if (pp[i] == 1) dem1++;
            else if (pp[i] > 1) dem2++;
            pp[i] = 0;
        }
        // cout << dem1 <<" " << dem2 << endl;
        if ( 2 * k - dem1 - dem2 >= 0)
            cout << "YES" << endl;
    }
}
/*
2

6 2

1 4 4 6 2 1

4 2

1 1 1 1
*/