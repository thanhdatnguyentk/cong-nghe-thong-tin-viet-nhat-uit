#include<bits/stdc++.h>

using namespace std;

long long t;

void solve(){
    cin >> t;
    while(t--){
        long long n;
        string a;
        char in[400], out[400];
        memset(in, 0, 399); 
        memset(out, 0, 399); 

        cin >> n;
        cin >> a;
        for(int i = 0 ; i <a.length(); i++)
            if (in[a[i]] == 0) in[a[i]] = 1;
        for (int i = 1; i < 400; i++)
        {
            
            if (in[i] != 0) {
                for (int j = 399; j > 1; j--){
                    if (in[j] != 0 && out[j] == 0) 
                        {
                            out[j] = (char)i;
                        break;
                        }
                }
            }
        }
        for (int i = 0; i <a.length(); i++){
            cout<<out[a[i]];
        }
        cout << endl;
    }
}

int main(){
    solve();
}