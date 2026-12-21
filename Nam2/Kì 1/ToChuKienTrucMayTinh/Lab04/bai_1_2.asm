	.data
msg: 	.asciiz "Nhap ky tu (chi mot ky tu): "
msg1: 	.asciiz "\nLa so"
msg2: 	.asciiz "\nLa chu thuong"
msg3: 	.asciiz "\nLa chu hoa"
msg4: 	.asciiz "\ninvalid type"
	.text
main:
	# In ra màn hình thông báo nh?p
    	li $v0, 4
   	la $a0, msg
    	syscall
    	
    	# Nh?p ký t? t? bàn phím
    	li $v0, 12
    	syscall
    	move $s0, $v0  # L?u ký t? nh?p vào thanh ghi $s0
    	
    	# Kiem tra neu no la so
    	li $t0, '0'
    	li $t1, '9'
    	slt $t2, $s0, $t0  # N?u nh? h?n '0' thì không ph?i s? 
    	slt $t3, $t1, $s0  # N?u l?n h?n '9' thì không ph?i s?
	beq $t2, 1, not_number
	beq $t3, 1, not_number
	
	# In ra màn hình thông báo
    	li $v0, 4
    	la $a0, msg1
    	syscall
    	j end
not_number:
	# Kiem tra neu no la chu thuong
    	li $t0, 'a'
    	li $t1, 'z'
    	slt $t2, $s0, $t0  # N?u nh? h?n 'a' thì không ph?i chu thuong
    	slt $t3, $t1, $s0  # N?u l?n h?n 'z' thì không ph?i chu thuong
	beq $t2, 1, not_chu_thuong
	beq $t3, 1, not_chu_thuong
	
	# In ra màn hình thông báo
    	li $v0, 4
    	la $a0, msg2
    	syscall
    	j end
not_chu_thuong:
	# Kiem tra neu no la chu hoa
    	li $t0, 'A'
    	li $t1, 'Z'
    	slt $t2, $s0, $t0  # N?u nh? h?n 'A' thì không ph?i chu hoa
    	slt $t3, $t1, $s0  # N?u l?n h?n 'Z' thì không ph?i chu hoa
	beq $t2, 1, not_chu_hoa
	beq $t3, 1, not_chu_hoa
	
	# In ra màn hình thông báo
    	li $v0, 4
    	la $a0, msg3
    	syscall
    	j end
 not_chu_hoa:
 	# In ra màn hình thông báo
    	li $v0, 4
    	la $a0, msg4
    	syscall
    	j end
end: