#include<bits/stdc++.h>

using namespace std;

int n, m, a[20001], res, dp[20001];

int main(){
    cin >> n >> m;
    for (int i = 1; i <= m ; i++)
        cin >> a[i];
    dp[0] = 1;
    for (int i = 1; i <= m; i++) {
        for (int j = a[i]; j <= n; j++) {
            dp[j] += dp[j - a[i]];
        }
    }
    cout << dp[n];
}