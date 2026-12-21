#include<bits/stdc++.h>

using namespace std;

void solve(){
    long long t;
    cin >> t;
    while(t--){
        long long n;
        cin >> n;
        long long a[n+1];
        memset(a, 0, n+1);
        for (int i = 0; i < n; i++)
            cin >> a[i];
        
        sort(a, a + n);
        long long m1 = a[0] , m2;
        for (int i = 0; i < n; i++)
            if (a[i] % m1 != 0)
                {
                    m2 = a[i];
                    break; 
                }
        bool ktr = true;
        for (int i = 0; i < n; i++)
        {
            

            if (a[i] % m1 != 0 && a[i] % m2 != 0)
            {
                cout << "No" << endl;
                ktr = false;
                break;
            }
        }
        if (ktr) cout << "Yes" << endl;
    }
}

int main(){
    solve();
}