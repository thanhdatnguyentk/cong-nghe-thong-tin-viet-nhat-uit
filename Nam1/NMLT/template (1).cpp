/*###Begin banned keyword - each of the following line if appear in code will raise error. regex supported
###End banned keyword*/

#include <iostream>
using namespace std;

//###INSERT CODE HERE -
#include<bits/stdc++.h>

long long sum_all_square(long long n)
{
    long long res = 0;
    for (int i = 1; i <= n ;i++)
        {
            if ( sqrt(i) * sqrt(i) == i && n % i == 0 )
                res += 1;
        }
    return res;
}


int main() {
    int n;
    cin>>n;
    cout << sum_all_square(n);
}
