#include <stdio.h>
#include <string.h>

#define MAX_BITS      16
#define MAX_BIN_LEN   17   /* MAX_BITS + 1 for '\0' */
#define MAX_DECIMAL   65535 /* 2^16 - 1 */

int main(void) {
    int mode, decimal_value, quotient, converted_decimal, i;
    int binary_digits[MAX_BITS];
    char binary_string[MAX_BIN_LEN];

    /* ── Menu ── */
    printf("[radix conversion]\n");
    printf(" 1) Dec --> Bin\n");
    printf(" 2) Bin --> Dec\n");
    printf("\n");
    printf("Select 1 or 2\n> ");
    scanf("%d", &mode);

    if (mode == 1) {
        /* ── Decimal → Binary conversion ── */
        printf("\n 1) Dec --> Bin\n\n");
        printf("Input decimal number\n> ");
        scanf("%d", &decimal_value);

        if (decimal_value < 0 || decimal_value > MAX_DECIMAL) {
            printf("[ERROR] invalid decimal number\n");
            return 1;
        }

        printf("Convert it to binary number\n\n");

        /* Repeatedly divide by 2; store remainders in binary_digits[] */
        i = 0;
        quotient = decimal_value;
        do {
            binary_digits[i] = quotient % 2;
            quotient /= 2;
            i++;
        } while (quotient > 0);

        /* Print remainders in reverse order to get the binary number */
        printf(" %d --> ", decimal_value);
        do {
            i--;
            printf("%d", binary_digits[i]);
        } while (i > 0);
        printf("\n");
    }
    else if (mode == 2) {
        /* ── Binary → Decimal conversion (Horner's method) ── */
        printf("\n 2) Bin --> Dec\n\n");
        printf("Input binary number\n> ");
        scanf("%s", binary_string);

        if ((int)strlen(binary_string) > MAX_BITS) {
            printf("[ERROR] too long binary number\n");
            return 1;
        }

        printf("Convert it to decimal number\n\n");

        /* Scan each bit from MSB to LSB using Horner's method */
        converted_decimal = 0;
        for (i = 0; i < (int)strlen(binary_string); i++) {
            converted_decimal *= 2;
            if (binary_string[i] == '1') {
                converted_decimal += 1;
            }
            else if (binary_string[i] == '0') {
                converted_decimal += 0;
            }
            else {
                printf("[ERROR] invalid binary number\n");
                return 1;
            }
        }

        printf(" %s --> %d\n", binary_string, converted_decimal);
    }
    else {
        /* ── Invalid mode selected ── */
        printf("[ERROR] invalid number\n");
        return 1;
    }

    return 0;
}
