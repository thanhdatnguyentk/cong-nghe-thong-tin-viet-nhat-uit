#include <bits/stdc++.h>

using namespace std;

long long t, n, a[100005], g[100005], f[21][100005];

void solve()
{
    cin >> n;
    for (int i = 1; i <= n; i++)
        cin >> a[i];
    int trong = 0;
    for (int i = 1; i <= n; i++)
        trong |= a[i];
    for (int i = 0; i < 21; i++)
    {
        g[i] = 0;
        for (int j = 1; j <= n; j++)
            f[i][j] = 0;
    }

    for (int i = 0; i < 21; i++)
    {
        if (trong & (1LL << i))
        {
            g[i] = 1;
        }
        for (int j = 1; j <= n; j++)
        {
            if (a[j] & (1LL << i))
                f[i][j] = 1;
        }
    }
    for (int i = 0; i < 21; i++)
        for (int j = 1; j <= n; j++)
            f[i][j] += f[i][j - 1];
    long long l = 1, r = n, mid = l + (r - l) / 2, res = n;
    while (l <= r)
    {
        mid = l + (r - l) / 2;
        bool ok = true;
        for (int i = 1; i <= n - mid + 1; i++)
        {
            for (int j = 0; j < 21; j++)
            {
                int getbi = f[j][i + mid - 1] - f[j][i - 1];
                if ((getbi > 0 && g[j] > 0) || (getbi == 0 && g[j] == 0))
                {
                }
                else
                {
                    ok = false;
                    break;
                }
            }
        }
        if (ok)
        {
            r = mid - 1;
            res = mid;
        }
        else
        {
            l = mid + 1;
        }
    }
    cout << res << endl;
}

int main()
{
    cin >> t;
    while (t--)
    {
        solve();
    }
}
