	.data
msg1: .asciiz "Nhap so a: "
msg2: .asciiz "\nNhap so b: "
msg3: .asciiz "\nTong cua hai so: "
msg4: .asciiz "\nHieu cua hai so: "
msg5: .asciiz "\nTich cua hai so: "
msg6: .asciiz "\nThuong cua hai so: "
msg7: .asciiz "\nKhong chia duoc cho 0"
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
    	#Tong
    	#In ra thong bao
    	li $v0, 4
   	la $a0, msg3
    	syscall
    	#Tinh
    	add $s3, $t0, $t1     	
    	#In
    	li $v0, 1
    	move $a0, $s3
    	syscall
    	#Hieuj
    	#In ra thong bao
    	li $v0, 4
   	la $a0, msg4
    	syscall
    	#Tinh
    	sub $s3, $t0, $t1     	
    	#In
    	li $v0, 1
    	move $a0, $s3
    	syscall
    	#Nhan
    	#In ra thong bao
    	li $v0, 4
   	la $a0, msg5
    	syscall
    	#Nhân
    	mul $s3, $t0, $t1     	
    	#In
    	li $v0, 1
    	move $a0, $s3
    	syscall
    	#Chia
    	beq $t1, 0, b_equal_0
    	#In ra thong bao
    	li $v0, 4
   	la $a0, msg6
    	syscall
    	#Tinh
    	div $t3, $t0, $t1     	
    	#In
    	li $v0, 1
    	move $a0, $t3
    	syscall
    	j end
b_equal_0:
	#In ra thong bao
    	li $v0, 4
   	la $a0, msg7
    	syscall
end: