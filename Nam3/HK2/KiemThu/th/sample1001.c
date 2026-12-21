#include <stdio.h>

#define MAX_SIZE 10

/**
 * find_min_index - Find the index of the minimum value within a range.
 *
 * Searches array[start] through array[end] and returns the index
 * of the element with the smallest value.
 *
 * @param array   The integer array to search.
 * @param start   The starting index of the search range (inclusive).
 * @param end     The ending index of the search range (inclusive).
 * @return        The index of the minimum value in the specified range.
 */
int find_min_index(int array[], int start, int end) {
    int i;
    int min_pos;

    min_pos = start;
    for (i = start + 1; i <= end; i++) {
        if (array[i] < array[min_pos]) {
            min_pos = i;
        }
    }
    return min_pos;
}

/**
 * selection_sort - Sort an array in ascending order using selection sort.
 *
 * Repeatedly finds the minimum element from the unsorted portion
 * and swaps it into the correct position.
 *
 * @param array   The integer array to sort.
 * @param count   The number of elements in the array.
 */
void selection_sort(int array[], int count) {
    int i, min_pos, temp;

    for (i = 0; i < count; i++) {
        min_pos = find_min_index(array, i, count - 1);
        if (min_pos != i) {
            temp = array[min_pos];
            array[min_pos] = array[i];
            array[i] = temp;
        }
    }
}

/**
 * main - Read integers, display them before and after sorting.
 */
int main(void) {
    int i, count, data[MAX_SIZE];

    scanf("%d", &count);

    if (count <= 0) {
        printf("[ERROR] data count must be positive!\n");
        return 1;
    }
    if (count > MAX_SIZE) {
        printf("[ERRRO] too many data!\n");
        return 1;
    }

    for (i = 0; i < count; i++) {
        scanf("%d", &data[i]);
    }

    printf("before: ");
    for (i = 0; i < count; i++) {
        printf("%d ", data[i]);
    }
    printf("\n");

    selection_sort(data, count);

    printf("after:  ");
    for (i = 0; i < count; i++) {
        printf("%d ", data[i]);
    }
    printf("\n");

    return 0;
}
