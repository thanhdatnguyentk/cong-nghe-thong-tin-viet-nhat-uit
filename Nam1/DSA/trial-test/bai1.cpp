#include <iostream>
#include <cmath>

using namespace std;

struct Node{
    double x, y, z;
    Node *next;
};
typedef Node *List;

void createList(List &l){
    l = NULL;
}

Node *createNode(double x, double y, double z){
    Node *p = new Node;
    if(p == NULL){
        return NULL;
    }
    p->x = x;
    p->y = y;
    p->z = z;
    p->next = NULL;
    return p;
}
void search(List l, double x, double y, double z){
    Node *p = l;
    long long dem = 0;
    while(p != NULL){
        if(p->x == x && p->y == y && p->z == z){
            cout << dem << endl;
            return;
        }
        dem++;
        p = p->next;
    }
    cout << "KHONG" << endl;
}
void pushBack(List &l, Node *p){
    if(l == NULL){
        l = p;
        return;
    }
    Node *q = l;
    while(q->next != NULL){
        q = q->next;
    }
    q->next = p;
}
void run(){
    long long n;
    cin >> n;
    List l;
    createList(l);
    for(long long i = 0; i < n; i++){
        double x, y, z;
        cin >> x >> y >> z;
        Node *p = createNode(x, y, z);
        pushBack(l, p);
    }
    long long q;
    cin >> q;
    for(long long i = 0; i < q; i++){
        double x, y, z;
        cin >> x >> y >> z;
        search(l, x, y, z);
    }
}

int main() {

	int * a = new int[256];
	int * b = new int[256];
	delete [] a;
	run();
	delete [] b;
}