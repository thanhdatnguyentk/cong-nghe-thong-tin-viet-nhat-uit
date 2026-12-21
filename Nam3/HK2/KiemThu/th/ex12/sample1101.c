#include <stdio.h>
#include <assert.h>
#define ERROR -1

/**
 * get_digit_number - Return the number of digits of a positive integer.
 *
 * @param x  The integer to count digits for.
 *           Must satisfy 0 < x < 1000000.
 * @return   The number of digits, or ERROR (-1) if x is out of range.
 */
int get_digit_number(int x) {
    int count;

    if (x <= 0 || x >= 1000000) {
        return ERROR;
    }

    count = 0;
    while (x > 0) {
        x /= 10;
        count++;
    }
    return count;
}

int main(void) {
    /* ── 1-digit numbers ── */
    assert(get_digit_number(1) == 1);
    assert(get_digit_number(5) == 1);
    assert(get_digit_number(9) == 1);

    /* ── 2-digit numbers ── */
    assert(get_digit_number(10) == 2);
    assert(get_digit_number(42) == 2);
    assert(get_digit_number(99) == 2);

    /* ── 3-digit numbers ── */
    assert(get_digit_number(100) == 3);
    assert(get_digit_number(256) == 3);
    assert(get_digit_number(999) == 3);

    /* ── 4-digit numbers ── */
    assert(get_digit_number(1000) == 4);
    assert(get_digit_number(5678) == 4);
    assert(get_digit_number(9999) == 4);

    /* ── 5-digit numbers ── */
    assert(get_digit_number(10000) == 5);
    assert(get_digit_number(54321) == 5);
    assert(get_digit_number(99999) == 5);

    /* ── 6-digit numbers ── */
    assert(get_digit_number(100000) == 6);
    assert(get_digit_number(500000) == 6);
    assert(get_digit_number(999999) == 6);

    /* ── Error cases: out of range ── */
    assert(get_digit_number(0) == ERROR);        /* x == 0 */
    assert(get_digit_number(-1) == ERROR);       /* x < 0 */
    assert(get_digit_number(-100) == ERROR);     /* x < 0 */
    assert(get_digit_number(1000000) == ERROR);  /* x == 10^6 */
    assert(get_digit_number(1000001) == ERROR);  /* x > 10^6 */

    printf("All tests passed!\n");
    return 0;
}
