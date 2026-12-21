#include <bits/stdc++.h>

using namespace std;

struct ToaDo
{
    long long x = 0, y = 0;

public:
    ToaDo operator+(ToaDo b)
    {
        ToaDo tmp;
        tmp.x = b.x + this->x;
        tmp.y = b.y + this->y;
        return tmp;
    }
    ToaDo operator-(ToaDo b)
    {
        ToaDo tmp;
        tmp.x = b.x - this->x;
        tmp.y = b.y - this->y;
        return tmp;
    }
    bool operator!=(ToaDo b)
    {
        return (this->x != b.x) || (this->y != b.y);
    }
    long long distance(ToaDo b)
    {
        return abs(b.x - this->x) + abs(b.y - this->y);
    }
};

long long t;
ToaDo N, S, E, W;
void solve()
{
    cin >> t;
    N.x = 0;
    N.y = 1;

    S.x = 0;
    S.y = -1;

    E.x = 1;
    E.y = 0;

    W.x = -1;
    W.y = 0;

    while (t--)
    {
        long long n;
        string a;
        cin >> n;
        cin >> a;
        ToaDo R, tong;
        for (int i = 0; i < a.length(); i++)
        {
            if (a[i] == 'N')
                tong = tong + N;
            if (a[i] == 'W')
                tong = tong + W;
            if (a[i] == 'E')
                tong = tong + E;
            if (a[i] == 'S')
                tong = tong + S;
        }
        // cout << tong.x << " " << tong.y << " ! " << endl;
        if (abs(tong.x) % 2 == 1 || abs(tong.y) % 2 == 1)
        {
            cout << "NO" ;
        }
        else
        {
            if (n == 2)
            {
                if (a[0] == a[1])
                    cout << "RH" ;
                else
                    cout << "NO" ;
            }
            else
            {
                long long i = 1;
                ToaDo aim;
                aim.x = tong.x / 2;
                aim.y = tong.y / 2;
                cout << 'R';
                if (a[0] == 'N')
                    R = R + N;
                if (a[0] == 'W')
                    R = R + W;
                if (a[0] == 'E')
                    R = R + E;
                if (a[0] == 'S')
                    R = R + S;
                while (i < n)
                {
                    ToaDo temp;
                    temp.x = R.x;
                    temp.y = R.y;
                    if (a[i] == 'N')
                        temp = temp + N;
                    if (a[i] == 'W')
                        temp = temp + W;
                    if (a[i] == 'E')
                        temp = temp + E;
                    if (a[i] == 'S')
                        temp = temp + S;
                    if (temp.distance(aim) < R.distance(aim))
                    {
                        R = temp;
                        cout << "R";
                    }
                    else
                        cout << "H";
                    i++;
                }
            }
        }
        cout << endl;
    }
}

int main()
{
    solve();
}