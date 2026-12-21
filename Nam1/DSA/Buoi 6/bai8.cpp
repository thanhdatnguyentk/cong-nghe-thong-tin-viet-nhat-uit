#include<bits/stdc++.h>

using namespace std;

vector<char> check;

string x;

int main(){
    getline(cin, x);
    for(int i = 0; i < x.size(); i++){
        if (x[i] == '{' || x[i] == '[' || x[i] == '('){
                check.push_back(x[i]);
        }
        if (x[i] == '}'){
            if (check.size() == 0 || check.back() != '{'){
                cout << "0";
                return 0;
            }
            check.pop_back();
        }
        if (x[i] == ']'){
            if (check.size() == 0 || check.back() != '['){
                cout << "0";
                return 0;
            }
            check.pop_back();
        }
        if (x[i] == ')'){
            if (check.size() == 0 || check.back() != '('){
                cout << "0";
                return 0;
            }
            check.pop_back();
        }
    }
    if (check.size() == 0){
        cout << "1";
    } else {
        cout << "0";
    }
}
