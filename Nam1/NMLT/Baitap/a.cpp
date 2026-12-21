
#include <bits/stdc++.h>

using namespace std;

double res, m, n, mang[101][101];

string check(double a[101][101])
{
    int cotdb = 0;
    bool ktr = false;
    for (int i = 0; i < m; i++)
        for (int j = 0; j < n; j++)
        {
            if (i == j && a[i][j] != 1)
                return "No";
            // if (i < j && a[i][j] != 0)
            //     return "No";
            // if (a[i][j] != 0)
            // {

            //     if (ktr == false)
            //     {
            //         ktr = true;
            //         cotdb = j;
            //     }
            //     else if (j != cotdb)
            //         return "No";
            // }
        }
    
    return "Yes";
}

int main()
{
    cin >> m >> n;
    for (int i = 0; i < m; i++)
        for (int j = 0; j < n; j++)
            cin >> mang[i][j];
    cout << check(mang);
}
