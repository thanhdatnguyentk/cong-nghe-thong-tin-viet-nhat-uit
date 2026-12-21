#include <iostream>
#include <vector>
#include <list>

using namespace std;

class HashTable {
public:
    HashTable(int size, double loadFactor) : size(size), loadFactor(loadFactor), elementCount(0) {
        table.resize(size);
    }

    bool insert(int key) {
        if (static_cast<double>(elementCount + 1) / size > loadFactor) {
            return false;  // Cannot insert as it will exceed the load factor
        }
        int hashValue = key % size;
        table[hashValue].push_back(key);
        elementCount++;
        return true;
    }

    int find(int key) const {
        int hashValue = key % size;
        const list<int>& chain = table[hashValue];
        int comparisons = 0;
        for (int k : chain) {
            comparisons++;
            if (k == key) {
                return comparisons;
            }
        }
        return -1;
    }

private:
    int size;
    double loadFactor;
    int elementCount;
    vector<list<int>> table;
};

void run() {
    int M, N, NPrime;
    double LOAD;
    cin >> M >> LOAD >> N;

    HashTable hashTable(M, LOAD);
    vector<int> keys(N);

    for (int i = 0; i < N; ++i) {
        cin >> keys[i];
        if (!hashTable.insert(keys[i])) {
            cout << "KHONG THE THEM KHOA: " << keys[i] << endl;
        }
    }

    cin >> NPrime;
    vector<int> searchKeys(NPrime);
    for (int i = 0; i < NPrime; ++i) {
        cin >> searchKeys[i];
    }

    for (int i = 0; i < NPrime; ++i) {
        int result = hashTable.find(searchKeys[i]);
        if (result == -1) {
            cout << "KHONG" << endl;
        } else {
            cout << result << endl;
        }
    }
}

int main() {
    int *a = new int[256];
    int *b = new int[256];
    delete[] a;
    run();
    delete[] b;
    return 0;
}