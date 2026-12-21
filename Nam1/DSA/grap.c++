#include<iostream>
using namespace std;

void inputGraph(bool* g[] , int e) //-> mảng g chứa các con trỏ
{

    int x, y;
    for(int i = 0; i< e; i++)
    {
        cin>>x>>y;
        g[x][y] = 1;
    }

}

void outputGraph(bool* g[], int v)
{
    for (int i = 1; i <= v; i++)
    {
        for (int j = 1; j <= v; j++)
        {
            cout << g[i][j] << " ";
        }
        cout << endl;
    }
}



void process(bool*g[], int  v,  int n)
{
    int ops;
    int x, y;
    for(int i = 0; i<n; i++)
    {
        cin>>ops;
        if(ops == 1)

        {
            cin>> x>> y;
            // ktra tính kề của 2 đỉnh
            if(g[x][y] == 1) cout<<"TRUE";
            else cout<<"FALSE";

            cout<<endl;

        }
        else
        {
            int flag = 0;
            cin>>x;
            for(int j = 1; j<=v; j++)
            {
                if (g[x][j] == 1)
                {
                    cout<< j<<" ";
                    flag++;
                }

            }
            if(flag == 0) cout<< "NONE";
            cout<<endl;
        }

    }
}


int main()
{
	int v, e, n; //v: số đỉnh, e: số cạnh, n: số thao tác
	cin >> v >> e >> n;
    cout << "Input graph: " << endl;
	bool **G; // ma trận toàn số 0, 1 nên kiểu bool hay int đều được
	G=new bool*[v + 1]; //cap phát mảng chứa các con tro -1 > g[i] là 1 con trỏ quản lý dòng

	for(int i = 0; i< v + 1; i++)
    {
        G[i] = new bool [v + 1]{0}; // khởi tạo dòn toàn 0

    }

    inputGraph(G,e);
    process(G, v, n);

}
