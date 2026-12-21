#include<bits/stdc++.h>

using namespace std;

long long t;

void solve(){
    cin >> t;
    while(t--){
        long long x, y;
        cin >> x >> y;
        long long res = y/2, du = res * 7;
        if (y % 2 == 1) res++, du += 11 ;
        x = x - du;
        if (x > 0) 
        {   
            res += x / 15;
            if ( x % 15 != 0) res++;
        }
        cout << res << endl;
    }
}

int main(){
    solve();
}