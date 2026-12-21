
#include <iostream>
#include <string.h>
using namespace std;
#define MAX 300

char s[MAX];
int main()
{
    cin.getline(s, MAX);
    for(int i = 0; i < MAX; i++)
        {
            if (s[i] >='0' && s[i] <= '9')
                {
                    cout << "CHUOI KHONG HOP LE.";
                    return 0;
                }
        }
    for(int i = 0; i < MAX; i++)
        cout <<s[i];
}
