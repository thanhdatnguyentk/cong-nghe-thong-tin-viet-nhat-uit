#include<bits/stdc++.h>

using namespace std;

long long t;

void solve(){
    cin >> t;
    while(t--){
        long long n;
        cin >> n;
        long long a[n+1];
        memset(a, 0, n+1);
        for (int i = 1; i <= n; i++)
            cin >> a[i];
        long long res = 0;
        for (int i = 1; i <= n - 2; i++){
            for (int j = i + 1; j <= n - 2; j++){
                if (a[i] == a[j] && a[i+1] == a[j+1] && a[i+2] != a[j+2])
                    res++;
                if (a[i] == a[j] && a[i+1] != a[j+1] && a[i+2] == a[j+2])
                    res++;
                if (a[i] != a[j] && a[i+1] == a[j+1] && a[i+2] == a[j+2])
                    res++;
            }
        }
        cout << res << endl;
    }
}

int main(){
    solve();
}