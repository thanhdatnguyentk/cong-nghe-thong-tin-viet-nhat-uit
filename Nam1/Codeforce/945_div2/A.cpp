#include <bits/stdc++.h>

using namespace std;

long long t, p[4];

int main()
{
    cin >> t;
    while (t--)
    {
        cin >> p[1] >> p[2] >> p[3];
        if ((p[1] + p[2] + p[3]) % 2 == 1)
        {
            cout << "-1" << endl;
        }
        else
        {
            sort(p + 1, p + 4);
            int dem = 0;
            while (p[2] != 0)
            {
                p[3]--;
                p[2]--;
                sort(p + 1, p + 4);
                dem++;
            }
            cout << dem << endl;
        }
    }
    return 0;
}
