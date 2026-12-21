#include<bits/stdc++.h>

using namespace std;

long long  sorted(long long a[], long long n){
    long long dem = 0;
    for (long long i = 1; i < n; i++){
        if(a[i] < a[i-1])
        {
            dem++;
        }
            
    }
    return dem;
}

bool canSort(long long a[], long long n){
    long long x = sorted(a, n);
    if(x == 0)
        return true;
    if (x > 1)
        return false;
    
    if (a[0] < a[n - 1]) return false;

    return true;
}

void solve(){
    long long t;
    cin >> t;
    while(t--){
        long long n;
        cin >> n;
        long long a[n];
        memset(a, 0, sizeof(a));
        for(long long i = 0; i < n; i++){
            cin >> a[i];
        }
        if(canSort(a ,n))
            cout << "Yes" << endl;
        else
            cout << "No" << endl;
    }

}

int main(){
    solve();
}