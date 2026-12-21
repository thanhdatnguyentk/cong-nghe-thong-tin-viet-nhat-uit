#include "tddStringTest.h"
#include <string>
#include <sstream>
#include <vector>
#include <iostream>
using namespace std;

int add(const string &numbers) {
    if (numbers.empty()) return 0;

    string delim = ",\\n"; // default delimiters
    string nums = numbers;

    if (numbers.substr(0, 2) == "//") {
        size_t newline = numbers.find('\\n');
        if (newline == string::npos) return -1;
        delim = numbers.substr(2, newline - 2);
        nums = numbers.substr(newline + 1);
    }

    vector<int> values;
    string token;
    size_t i = 0;

    while (i < nums.length()) {
        if (delim.find(nums[i]) != string::npos && 
            (i == nums.length() - 1 || delim.find(nums[i + 1]) != string::npos)) {
            return -1;
        }

        size_t j = i;
        while (j < nums.length() && delim.find(nums[j]) == string::npos) j++;

        token = nums.substr(i, j - i);
        if (!token.empty()) {
            try {
                values.push_back(stoi(token));
            } catch (...) {
                return -1;
            }
        }

        i = j + 1;
    }

    int sum = 0;
    for (int n : values) {
        sum += n;
    }
    return sum;
}

int main() {
    tdd_run_test(1, add(""), 0);
    tdd_run_test(2, add("1"), 1);
    tdd_run_test(3, add("1,2"), 3);
    tdd_run_test(4, add("1\\n2"), 3);
    tdd_run_test(5, add("1\\n2,3"), 6);
    tdd_run_test(6, add("1,\\n"), -1);
    tdd_run_test(7, add("//;\\n1;2"), 3);
    tdd_run_test(8, add("//sep\\n2sep5"), 7);
    tdd_run_test(9, add("//|\\n1|2|3"), 6);
    tdd_run_test(10, add("//|\\n1|2,3"), -1);

    return 0;
}
