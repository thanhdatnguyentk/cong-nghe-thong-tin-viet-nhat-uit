#include <iostream>
using namespace std;
long long gcd(long long a, long long b)
{
    if (b == 0)
        return a;
    return gcd(b, a % b);
}

void rutgonphanso(int n)
{
    while (n--)
    {
        long long a, b;
        cin >> a >> b;
        long long c = gcd(a, b);
        if (b / c == 1)
            cout << a / c;
        else
            cout << a / c << " " << b / c;
    }
}

int main()
{
    int n = 0;
    cin >> n;
    rutgonphanso(n);
    return 0;
}
