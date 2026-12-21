#include<bits/stdc++.h>

using namespace std;

int n, a[100001], d, e, res = -1, dem;

int main(){
    cin >> n;
    for (int i = 1; i <= n; i++)
        cin >> a[i];
    cin >> e;
    d = 0;
    for (int i = 1; i <= n ; i++)
         if (a[i] == e)
                {
                    dem++;
                }
        
    if (dem == 0) {
        cout << 0;
        return 0;
    }
    cout << dem << endl;
    for (int i = 1; i <= n ; i++)
        {
            d++;
            if (a[i] == e)
                {
                    res = d-1;
                    cout << res << " ";
                    cout << d << endl;
                }
        }
}