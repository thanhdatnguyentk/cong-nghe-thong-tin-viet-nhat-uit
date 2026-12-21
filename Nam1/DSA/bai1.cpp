#include<bits/stdc++.h>

using namespace std;

int n, a[100001], d, e, res = -1;

int main(){
    cin >> n;
    for (int i = 1; i <= n; i++)
        cin >> a[i];
    cin >> e;
    d = 0;
    for (int i = 1; i <= n ; i++)
        {
            d++;
            if (a[i] == e)
                {
                    res = d-1;
                    break;
                }
        }
    if (res == -1) {
        cout << -1;
        return 0;
    }
    cout << res << endl;
    cout << d << endl;
    d = 0;
    res = -1;
    for (int i = n; i >= 1 ; i--)
        {
            d++;
            if (a[i] == e)
                {
                    res = d-1;
                    break;
                }
        }
    cout << res << endl;
    cout << d << endl;
}