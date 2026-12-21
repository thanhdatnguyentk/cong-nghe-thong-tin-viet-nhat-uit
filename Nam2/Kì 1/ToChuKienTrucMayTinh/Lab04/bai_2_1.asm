	.data
msg1: .asciiz "Nhap so a: "
msg2: .asciiz "Nhap so b: "
msg3: .asciiz "So lon hon la: "
int1: .word
int2: .word
	.text
main:
	# In ra màn hình thông báo nh?p
    	li $v0, 4
   	la $a0, msg1
    	syscall
    	
    	#nhap so
    	li $v0, 5
   	syscall
    	move $t0, $v0  # L?u s? th? nh?t vào $t0

	# In ra màn hình thông báo nh?p
    	li $v0, 4
   	la $a0, msg2
    	syscall
    	
    	
    	
    	#nhap so
    	li $v0, 5
   	syscall
    	move $t1, $v0  # L?u s? th? hai vào $t1
    	
    	#In ra thong bao
    	li $v0, 4
   	la $a0, msg3
    	syscall
    	
    	slt $t3, $t0, $t1
    	beq $t3, 1, so_dau_be_hon
    	
    	li $v0, 1
    	move $a0, $t0
    	syscall
so_dau_be_hon:
	li $v0, 1
    	move $a0, $t1
    	syscall