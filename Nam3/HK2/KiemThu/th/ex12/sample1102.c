#include <stdio.h>
#include <assert.h>
#define ERROR -1

/**
 * charge - Compute the billing amount at an online store.
 *
 * @param order   Order total in yen (must be 0 < order < 1000000).
 * @param member  Membership type: 0 = regular, 1 = premium.
 * @param sale    Sale condition: 0 = none, 1 = 10% off, 2 = 30% off.
 * @return        Total billing amount including delivery, or ERROR (-1).
 *
 * Delivery charge rules:
 *   - Premium member: always free.
 *   - Regular member: 410 yen if discounted order < 2000; else free.
 *
 * Discount rules:
 *   - 10% off: order = order * 90 / 100
 *   - 30% off: order = order * 70 / 100
 */
int charge(int order, int member, int sale) {
    int delivery;

    /* Validate inputs */
    if (order <= 0 || order >= 1000000) {
        return ERROR;
    }
    if (member != 0 && member != 1) {
        return ERROR;
    }
    if (sale != 0 && sale != 1 && sale != 2) {
        return ERROR;
    }

    /* Apply discount */
    if (sale == 1) {
        order = order * 90 / 100;
    }
    else if (sale == 2) {
        order = order * 70 / 100;
    }

    /* Calculate delivery charge */
    if (member == 1) {
        delivery = 0;  /* premium: always free */
    }
    else {
        if (order < 2000) {
            delivery = 410;
        }
        else {
            delivery = 0;
        }
    }

    return order + delivery;
}

int main(void) {
    /* ── Spec examples ── */
    assert(charge(1100, 1, 0) == 1100);   /* premium, no discount, no delivery */
    assert(charge(0, 0, 0) == ERROR);      /* order=0 → error */
    assert(charge(2178, 0, 2) == 1934);    /* regular, 30%off: 2178*70/100=1524, <2000 → +410 = 1934 */

    /* ── Error: invalid order ── */
    assert(charge(-1, 0, 0) == ERROR);       /* negative order */
    assert(charge(0, 0, 0) == ERROR);        /* zero order */
    assert(charge(1000000, 0, 0) == ERROR);  /* order == 10^6 */
    assert(charge(1000001, 0, 0) == ERROR);  /* order > 10^6 */

    /* ── Error: invalid member ── */
    assert(charge(1000, 2, 0) == ERROR);     /* member=2 */
    assert(charge(1000, -1, 0) == ERROR);    /* member=-1 */

    /* ── Error: invalid sale ── */
    assert(charge(1000, 0, 3) == ERROR);     /* sale=3 */
    assert(charge(1000, 0, -1) == ERROR);    /* sale=-1 */

    /* ── Regular member, no discount, order < 2000 → +410 delivery ── */
    assert(charge(500, 0, 0) == 910);        /* 500 + 410 = 910 */
    assert(charge(1999, 0, 0) == 2409);      /* 1999 + 410 = 2409 */

    /* ── Regular member, no discount, order >= 2000 → free delivery ── */
    assert(charge(2000, 0, 0) == 2000);      /* 2000 + 0 = 2000 */
    assert(charge(5000, 0, 0) == 5000);      /* 5000 + 0 = 5000 */

    /* ── Premium member, no discount → always free delivery ── */
    assert(charge(500, 1, 0) == 500);        /* premium, <2000, still free */
    assert(charge(3000, 1, 0) == 3000);      /* premium, >=2000, free */

    /* ── Regular member, 10% off ── */
    assert(charge(1000, 0, 1) == 1310);      /* 1000*90/100=900, <2000 → 900+410=1310 */
    assert(charge(3000, 0, 1) == 2700);      /* 3000*90/100=2700, >=2000 → 2700+0=2700 */

    /* ── Regular member, 30% off ── */
    assert(charge(1000, 0, 2) == 1110);      /* 1000*70/100=700, <2000 → 700+410=1110 */
    assert(charge(5000, 0, 2) == 3500);      /* 5000*70/100=3500, >=2000 → 3500+0=3500 */

    /* ── Premium member, 10% off ── */
    assert(charge(1000, 1, 1) == 900);       /* 1000*90/100=900, premium → 0 delivery */
    assert(charge(3000, 1, 1) == 2700);      /* 3000*90/100=2700, premium → 0 delivery */

    /* ── Premium member, 30% off ── */
    assert(charge(1000, 1, 2) == 700);       /* 1000*70/100=700, premium → 0 delivery */
    assert(charge(5000, 1, 2) == 3500);      /* 5000*70/100=3500, premium → 0 delivery */

    /* ── Boundary: order=1 (minimum valid) ── */
    assert(charge(1, 0, 0) == 411);          /* 1 + 410 = 411 */
    assert(charge(1, 1, 0) == 1);            /* premium, 1 + 0 = 1 */

    /* ── Boundary: order=999999 (maximum valid) ── */
    assert(charge(999999, 0, 0) == 999999);  /* >=2000 → free delivery */
    assert(charge(999999, 1, 2) == 699999);  /* 999999*70/100=699999 */

    /* ── Discount making order cross the 2000 threshold ── */
    assert(charge(2222, 0, 1) == 1999 + 410); /* 2222*90/100=1999, <2000 → +410 */
    assert(charge(2223, 0, 1) == 2000);        /* 2223*90/100=2000, >=2000 → free */

    printf("All tests passed!\n");
    return 0;
}
