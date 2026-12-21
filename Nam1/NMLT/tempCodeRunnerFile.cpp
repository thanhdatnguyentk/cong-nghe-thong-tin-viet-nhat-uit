/*###Begin banned keyword - each of the following line if appear in code will raise error. regex supported
###End banned keyword*/

#include <iostream>
using namespace std;

//###INSERT CODE HERE -
#include<bits/stdc++.h>

long long Input()
{
	long long a;
	cin >> a;
	return a;
}

long long sum_even_divisor(long long n)
{
	long long res = 0;
	if (n % 2 == 0)
	{
		res += n;
		for (int i = 2; i < sqrt(n); i++)
				if (n % i == 0 && i % 2 == 0)
					res += i + n / i;
		long long b = sqrt(n);
		if (n % b == 0 && b % 2 == 0)
			res += b;
	}
	else	
		return -1;
	return res;
}


int main() {
	int n;
	n=Input();
	cout << sum_even_divisor(n);
}
