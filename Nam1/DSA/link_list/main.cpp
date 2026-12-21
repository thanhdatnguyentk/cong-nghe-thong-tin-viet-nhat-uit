#include <iostream>
#include <vector>
using namespace std;

struct node
{
    int data;
    node* next;
};

struct List
{
    node* phead;
    node* ptail;
};


void init(List &l)
{
    l.phead = l.ptail = NULL;
}

node* make_node(int x)
{
    node* p =new node;
    p->data = x;
    p->next = NULL;
    return p;
}

void add_tail(List &l, int x)
{
    node* p = make_node(x);
    if(l.phead == NULL)
    {
        l.phead = l.ptail = p;
        return;
    }

    l.ptail ->next = p;
    l.ptail = p;
}

void input_list(List& l, int n)
{
    for(int i = 1; i<=n; i++)
    {
        add_tail(l, i);
    }

}


void output_list(List l)
{
    node* p = l.phead;
    while(p)
    {
        cout<<p->data<< " ";
        p = p ->next;
    }
}


void chuyen(List& l , int x)
{
    int dem;


    node* p = l.phead;
    while(p)
    {
        p = p-> next;
        dem++;
    }
    if(x > dem || x < 0) return;

    p = l.phead;
    while(p->next->data != x && p->next->next != NULL)
        p = p->next;

    if(p->next->next == NULL)
    {
    node* q = p->next;
    p->next = q->next;
    q->next = l.phead;
    l.phead = q;
    l.ptail = p;
    return;
    }
    node* q = p->next;
    p->next = q->next;
    q->next = l.phead;
    l.phead = q;
    //delete q;

}

int main()
{
    List l;
    init(l);
    int n,m;
    cin>> n;
    cin>>m;
    input_list(l, n);
    //output_list(l);
    while(m--)
    {
        int x;
        cin>> x;
        chuyen(l, x);
        //output_list(l);
    }

    output_list(l);

}