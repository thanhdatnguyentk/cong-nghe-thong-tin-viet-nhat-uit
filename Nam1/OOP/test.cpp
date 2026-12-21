#include<bits/stdc++.h>

using namespace std;

int main(){
    long long n;
    cin >> n;
    long long dem = 0;
    for (int i = 1; i <= n; i++)
        if (i % 3 != 0)
            dem++;
    cout << dem;
}