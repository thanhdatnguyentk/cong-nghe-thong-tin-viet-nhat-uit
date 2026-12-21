#include<bits/stdc++.h>

using namespace std;

int n, a[200001], mi = 0, pp[200001], dem = 0;

int main(){
    cin >> n;
    for (int i = 1; i <= n; i++)
        cin >> a[i];
    for (int i = 1; i <= n; i++)
        {
            if (a[i] == mi){
                pp[a[i]] = 1;
                dem++;
                while(pp[dem] != 0)
                    {
                        dem++;
                    }
                mi = dem;
            }
            else pp[a[i]] = 1;
            cout << mi << " ";
        }
}