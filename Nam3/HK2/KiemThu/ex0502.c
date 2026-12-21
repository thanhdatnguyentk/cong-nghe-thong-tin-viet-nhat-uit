#include <stdio.h>

int main() {
    int n;
    int scores[10];
    int i, passed = 0, sum = 0, count = 0;
    int max = -1, min = 101;

    // Prompt for number of students
    printf("Enter the number of students (1-9): ");
    if (scanf("%d", &n) != 1 || n <= 0 || n >= 10) {
        printf("ERROR: Invalid number of students. Please enter a value between 1 and 9.\n");
        return 1;
    }

    // Input scores
    printf("Enter the scores: ");
    for (i = 0; i < n; i++) {
        if (scanf("%d", &scores[i]) != 1 || scores[i] < -1 || scores[i] > 100) {
            printf("ERROR: Invalid score. Scores must be between -1 and 100.\n");
            return 1;
        }
    }

    // Process scores
    for (i = 0; i < n; i++) {
        if (scores[i] >= 60) {
            passed++;
        }
        if (scores[i] != -1) {
            sum += scores[i];
            count++;
            if (scores[i] > max) max = scores[i];
            if (scores[i] < min) min = scores[i];
        }
    }

    // Display results
    printf("\n======= Score Summary =======\n");
    printf("Total students: %d\n", n);
    printf("Passed: %d (Pass rate: %d%%)\n", passed, (passed * 100) / n);
    
    if (count > 0) {
        printf("Average: %.1f\n", (float)sum / count);
        printf("Max score: %d\n", max);
        printf("Min score: %d\n", min);
    } else {
        printf("Average: 0.0\nMax score: 0\nMin score: 0\n");
    }
    return 0;
}