	.data
array1: .word 5, 6, 7, 8, 1, 2, 3, 9, 10, 4
size1: 	.word 10
array2: .byte 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16
size2: 	.word 16
array3: .space 8
size3: 	.word 8
space:  .asciiz " "
enter:  .asciiz "\n"
msg1:	.asciiz "Moi nhap mang can tim:"
msg2:	.asciiz "Moi nhap phan tu can tim:"
	.text

main:
	lw $s1, size1	# s1 = size1
	la $t0, array1 #  t0[] = array1
	j label_loop_array1    #nh?y den vong loop
label_loop_array1:
	slt $s3, $s0, $s1	# neu i < n thi luu 0 vao s3
	beq $s3, 0, label_end_array1  # N?u i == n, nh?y ??n label_end
	
	
	lw $t3, 0($t0) #load gia tri vào thanh ghi $t3
    	li $v0, 1
   	la $a0, ($t3)
   	syscall
   	li $v0, 4
   	la $a0, space
    	syscall
    	# Tính dia chi array[i]
	addi $t0, $t0, 4
	
    	addi $s0, $s0, 1
    	j label_loop_array1
label_end_array1:
	li $v0, 4
   	la $a0, enter
    	syscall
    	#array2
    	li $s0, 0 
    	lw $s1, size2	# s1 = size2
	la $t0, array2 #  t0[] = array2
	j label_loop_array2   #nh?y den vong loop
label_loop_array2:
	slt $s3, $s0, $s1	# neu i < n thi luu 0 vao s3
	beq $s3, 0, label_end_array2 # N?u i == n, nh?y ??n label_end
	
	
	lb $t3, 0($t0) #load gia tri vào thanh ghi $t3
    	li $v0, 1
   	la $a0, ($t3)
   	syscall
   	li $v0, 4
   	la $a0, space
    	syscall
    	# Tính dia chi array[i]
	addi $t0, $t0, 1
	
    	addi $s0, $s0, 1
    	j label_loop_array2
label_end_array2:
	li $v0, 4
   	la $a0, enter
    	syscall
	li $s0, 0 
    	lw $s1, size3	# s1 = size2
	la $t3, array3 #  t3[] = array3
	la $t2, array2 #  t2[] = array2
	addi $s4, $t2, 15 # s4 = &array2[15]
	j label_loop_array3   #nh?y den vong loop
label_loop_array3:
	slt $s3, $s0, $s1	# neu i < n thi luu 0 vao s3
	beq $s3, 0, label_end_array3 # N?u i == n, nh?y ??n label_end
	
	lb $t6, 0($t2)
	lb $t7, 0($s4)
	add  $s5, $t6, $t7 # array3[i] = array2[i] + array2[size2 - 1 - i]
        sb $s5, 0($t3)
	
	lb $s6, 0($t3) #load gia tri vào thanh ghi $t3
   	li $v0, 1
  	la $a0, ($s6)
 	syscall
  	li $v0, 4
  	la $a0, space
   	syscall
        
        
    	# Tính dia chi array[i]
	addi $t2, $t2, 1
	subi $s4, $s4, 1
	addi $t3, $t3, 1
    	addi $s0, $s0, 1
    	j label_loop_array3
label_end_array3:

	li $v0, 4
  	la $a0, enter
   	syscall
    	
	li $v0, 4
  	la $a0, msg1
   	syscall
   	
   	li $v0, 5
    	syscall
    	beq $v0, 1, select_array1 
    	beq $v0, 2, select_array2 
    	beq $v0, 3, select_array3
    	
select_array1:
	la $t0, array1 #  t0[] = array1
	li $v0, 4
  	la $a0, enter
   	syscall
    	
	li $v0, 4
  	la $a0, msg2
   	syscall
   	
   	li $v0, 5
    	syscall
    	mul $v0, $v0, 4
    	add $t0, $t0, $v0
    	
    	lw $t3, 0($t0) #load gia tri vào thanh ghi $t3
    	li $v0, 1
   	la $a0, ($t3)
   	syscall
	j end
select_array2:
	la $t0, array2 #  t0[] = array2
	j next_select
select_array3:
	la $t0, array3 #  t0[] = array3
	j next_select
next_select:
	li $v0, 4
  	la $a0, enter
   	syscall
    	
	li $v0, 4
  	la $a0, msg2
   	syscall
   	
   	li $v0, 5
    	syscall
    	
    	add $t0, $t0, $v0
    	
    	lb $t3, 0($t0) #load gia tri vào thanh ghi $t3
    	li $v0, 1
   	la $a0, ($t3)
   	syscall
   	j end
end:
		
