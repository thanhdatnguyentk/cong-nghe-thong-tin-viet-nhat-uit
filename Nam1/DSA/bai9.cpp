#include<bits/stdc++.h>

using namespace std;

bool ktr(long long x){
    while (x > 0){
        if ( (x % 10) & 1 != 0) return false;
        x /= 10;
    }
    return true;
}
long long n;
int main(){
    cin >> n;
    (ktr(n))?cout << "true" : cout <<"false";
}




