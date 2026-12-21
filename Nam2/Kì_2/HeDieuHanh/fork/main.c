#include <stdio.h>
#include <unistd.h>
int x=15;
int main()
{
    int i;
    printf("hi\n");
    int f=fork();
    if (f>0)
    printf("  %d \n", f); //in ra một số nguyên
    for(i=0;i<2; i++){ 
        int k = fork();
        printf("in k : %d \n", k);
        if(i == 0)
            fork();
        printf("hello\n");
    }
printf("bye\n");
return 0;
}

