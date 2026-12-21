.data 
	prompt1: .asciiz "\nMang ban dau: "
	prompt2: .asciiz "\nMang update: "
	# Khai bao mang ban dau
	array: .word 1,2,3,4,5,6,7,8,9,10
	# Khai bao do dai mang n 
	n: .word 10
	space: .asciiz " "
.text
.globl main
main: 
	# Print prompt1
	li $v0, 4
	la $a0, prompt1
	syscall
	
	# Gan do dai mang 
	la $t0, n
	lw $t1, 0($t0)     # Load length of array into $t1
	
	x
	# Dat lai i = 0 
	li $t2, 0
loop:
	# Neu i >= n-1 thi ket thuc vong lap (we only go up to n-2)
	bge $t2, $t1, end_loop
	
	# Tinh dia chi cua a[i] va a[i+1] (calculate addresses for a[i] and a[i+1])
	mul $t7, $t2, 4     # i * 4 to get byte offset
	la $t3, array       # Base address of array
	add $t4, $t3, $t7   # Address of a[i]
	addi $t5, $t4, 4    # Address of a[i+1]
	
	# Lay gia tri a[i+1] va gan cho a[i] (a[i] = a[i+1])
	lw $t6, 0($t5)      # Load a[i+1] into $t6
	sw $t6, 0($t4)      # Store a[i+1] into a[i]
	
	# Tang i len 1 (i++)
	addi $t2, $t2, 1
	j loop              # Jump back to loop

end_loop:
	# Dat a[n-1] = 0
	sub $t2, $t1, 1     # Set i = n - 1
	mul $t7, $t2, 4     # i * 4 for byte offset
	la $t4, array       # Base address of array
	add $t5, $t4, $t7   # Address of a[n-1]
	sw $zero, 0($t5)    # Set a[n-1] = 0
	
	# In lai mang sau khi gan phan tu 0 vao cuoi
	li $t2, 0           # Reset index i = 0
	li $v0, 4
	la $a0, prompt2
	syscall
	jal print_arr       # Print updated array

	j end_program

# Ham print_arr de in cac phan tu cua mang
print_arr: 
	bge $t2, $t1, exit  # If i >= n, exit function
	mul $t7, $t2, 4     # i * 4 for byte offset
	la $t3, array       # Base address of array
	add $t4, $t3, $t7   # Address of a[i]
	
	# Lay gia tri a[i] va in ra man hinh
	lw $t3, 0($t4)      # Load a[i]
	li $v0, 1
	move $a0, $t3
	syscall
	
	# In khoang trang giua cac phan tu
	li $v0, 4
	la $a0, space
	syscall
	
	# Tang i len 1 (i++)
	addi $t2, $t2, 1
	j print_arr         # Loop to print next element

exit: 
	jr $ra              # Return to caller

end_program:
	li $v0, 10          # Exit program
	syscall