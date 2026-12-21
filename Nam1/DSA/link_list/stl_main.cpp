
#include <iostream>
#include <stack>

using namespace std;

void DecimaltoBinary(int n)
{
    if (n == 0)
    {
        cout << 0;
        return;
    }
    stack<int> S;
    while (n > 0)
    {
        S.push(n % 2);
        n /= 2;
    }
    while (!S.empty())
    {
        cout << S.top();
        S.pop();
    }
}

int main()
{

    int n;
    cin>>n;
    DecimaltoBinary(n);
    return 0;
}



