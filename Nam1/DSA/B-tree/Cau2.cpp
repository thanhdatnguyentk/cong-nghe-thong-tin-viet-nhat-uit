#include<bits/stdc++.h>

#define MAX 3
#define MIN 2

using namespace std;    

struct BTreeNode {
    int val[MAX + 1], count;
    BTreeNode *link[MAX + 1];
};

BTreeNode *root;
BTreeNode *createNode(int val, BTreeNode *child) {
    BTreeNode *newNode = new BTreeNode;
    newNode->val[1] = val;
    newNode->count = 1;
    newNode->link[0] = root;
    newNode->link[1] = child;
    return newNode;
};

void add_node(int val, int pos, BTreeNode *node, BTreeNode *child) {
    int j = node->count;
    while (j > pos) {
        node->val[j + 1] = node->val[j];
        node->link[j + 1] = node->link[j];
        j--;
    }
    node->val[j + 1] = val;
    node->link[j + 1] = child;
    node->count++;
};

void divide_node(int val, int *pval, int pos, BTreeNode *node, BTreeNode *child, BTreeNode **newNode) {
    int median, j;
    if (pos > MIN) {
        median = MIN + 1;
    } else {
        median = MIN;
    }
    *newNode = new BTreeNode;
    j = median + 1;
    while (j <= MAX) {
        (*newNode)->val[j - median] = node->val[j];
        (*newNode)->link[j - median] = node->link[j];
        j++;
    }
    node->count = median;
    (*newNode)->count = MAX - median;
    if (pos <= MIN) {
        add_node(val, pos, node, child);
    } else {
        add_node(val, pos - median, *newNode, child);
    }
    *pval = node->val[node->count];
    (*newNode)->link[0] = node->link[node->count];
    node->count--;
};

int set_value(int val, int *pval, BTreeNode *node, BTreeNode **child) {
    int pos;
    if (!node) {
        *pval = val;
        *child = NULL;
        return 1;
    }
    if (val < node->val[1]) {
        pos = 0;
    } else {
        for (pos = node->count; (val < node->val[pos] && pos > 1); pos--);
        if (val == node->val[pos]) {
            cout << "Gia tri da ton tai\n";
            return 0;
        }
    }
    if (set_value(val, pval, node->link[pos], child)) {
        if (node->count < MAX) {
            add_node(*pval, pos, node, *child);
        } else {
            divide_node(*pval, pval, pos, node, *child, child);
            return 1;
        }
    }
    return 0;
};

void insert(int val) {
    int flag, i;
    BTreeNode *child;
    flag = set_value(val, &i, root, &child);
    if (flag) {
        root = createNode(i, child);
    }
};

void search(int val, int *pos, BTreeNode *node) {
    if (!node) {
        return;
    }
    if (val < node->val[1]) {
        *pos = 0;
    } else {
        for (*pos = node->count; (val < node->val[*pos] && *pos > 1); (*pos)--);
        if (val == node->val[*pos]) {
            cout << "Gia tri " << val << " da ton tai trong cay\n";
            return;
        }
    }
    search(val, pos, node->link[*pos]);
    return;
};

void display(BTreeNode *root) {
    int i;
    if (root) {
        for (i = 0; i < root->count; i++) {
            display(root->link[i]);
            cout << root->val[i + 1] << " ";
        }
        display(root->link[i]);
    }
};

void delete_val(int val, BTreeNode *root) {
    int pos;
    if (!root) {
        cout << " Khong co node nao trong cay de xoa\n";
        return;
    }
    search(val, &pos, root);
    if (!root->link[pos]) {
        cout << " Khong co gia tri can xoa trong cay\n";
        return;
    }
    if (root->link[pos]) {
        BTreeNode *q = root->link[pos];
        while (q->link[0]) {
            q = q->link[0];
        }
        root->val[pos] = q->val[1];
        delete_val(q->val[1], root->link[pos]);
    }
};

int main(){
    int val, ch;
    while (1) {
        cout << "1. Chen\n2. Tim\n3. Xoa\n4. Hien thi\n5. Thoat\n";
        cout << "Nhap lua chon: ";
        cin >> ch;
        switch (ch) {
            case 1:
                cout << "Nhap gia tri can chen: ";
                cin >> val;
                insert(val);
                break;
            case 2:
                cout << "Nhap gia tri can tim: ";
                cin >> val;
                search(val, &ch, root);
                break;
            case 3:
                cout << "Nhap gia tri can xoa: ";
                cin >> val;
                delete_val(val, root);
                break;
            case 4:
                cout << "Cay B-Tree la: ";
                display(root);
                cout << endl;
                break;
            case 5:
                exit(0);
            default:
                cout << "Lua chon khong hop le\n";
                break;
        }
    }
    return 0;
}

