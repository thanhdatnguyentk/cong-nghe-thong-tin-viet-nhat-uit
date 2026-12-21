 .data
prompt_n:       .asciiz "Enter the number of elements in the array: "
prompt_value:   .asciiz "Enter value of element "
prompt_i:       .asciiz "Enter value for i: "
prompt_j:       .asciiz "Enter value for j: "
output_msg:     .asciiz "Modified array: "
newline:        .asciiz "\n"
array:          .space 160              # Space for up to 40 integers (4 bytes each)

.text
.globl main

main:
    # Prompt user for the number of elements
    li $v0, 4
    la $a0, prompt_n
    syscall

    # Read integer input for the number of elements
    li $v0, 5
    syscall
    move $t0, $v0                    # $t0 = number of elements (n)

    # Input each element into the array
    li $t1, 0                        # Initialize index to 0
input_loop:
    bge $t1, $t0, input_i_j          # If index >= n, go to input_i_j

    # Prompt for element value
    li $v0, 4
    la $a0, prompt_value
    syscall

    # Print the index
    li $v0, 1
    move $a0, $t1
    syscall

    # Read integer for the element
    li $v0, 5
    syscall

    # Store the value in the array
    sll $t2, $t1, 2                  # Calculate offset (index * 4)
    la $t3, array                    # Base address of array
    add $t3, $t3, $t2                # Address of array[t1]
    sw $v0, 0($t3)                   # Store value in array[t1]

    # Move to the next index
    addi $t1, $t1, 1
    j input_loop

input_i_j:
    # Prompt for i
    li $v0, 4
    la $a0, prompt_i
    syscall
    li $v0, 5
    syscall
    move $s0, $v0                    # $s0 = i

    # Prompt for j
    li $v0, 4
    la $a0, prompt_j
    syscall
    li $v0, 5
    syscall
    move $s1, $v0                    # $s1 = j

    # Base address of array A is stored in $s3
    la $s3, array

    # Perform if (i < j) A[i] = i; else A[i] = j;
    blt $s0, $s1, set_i              # If i < j, jump to set_i
    j set_j                          # Otherwise, jump to set_j

set_i:
    sll $t0, $s0, 2                  # Offset for A[i] (i * 4)
    add $t0, $s3, $t0                # Address of A[i]
    sw $s0, 0($t0)                   # Set A[i] = i
    j output_array                   # Jump to output_array

set_j:
    sll $t0, $s0, 2                  # Offset for A[i] (i * 4)
    add $t0, $s3, $t0                # Address of A[i]
    sw $s1, 0($t0)                   # Set A[i] = j

output_array:
    # Print modified array message
    li $v0, 4
    la $a0, output_msg
    syscall

    # Print each element in the array
    li $t1, 0                        # Initialize index to 0
print_loop:
    bge $t1, $t0, end_program        # If index >= n, end program

    # Load the value from array
    sll $t2, $t1, 2                  # Calculate offset (index * 4)
    la $t3, array                    # Base address of array
    add $t3, $t3, $t2                # Address of array[t1]
    lw $a0, 0($t3)                   # Load value of array[t1] into $a0

    # Print the value
    li $v0, 1
    syscall

    # Print a newline
    li $v0, 4
    la $a0, newline
    syscall

    # Move to the next index
    addi $t1, $t1, 1
    j print_loop

end_program:
    # Exit
    li $v0, 10
    syscall
