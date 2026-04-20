#include <iostream>
using namespace std;

int main() {
    int x = 1;
    switch (x) {
        case 1:
            cout << "One";
        case 2:
            cout << "Two";
            break;
        default:
            cout << "Default";
    }
    return 0;
}