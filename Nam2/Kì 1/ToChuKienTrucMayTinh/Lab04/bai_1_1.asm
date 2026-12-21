	.data
msg1: .asciiz "Nhap ky tu (chi mot ky tu): "
msg2: .asciiz "\nKy tu truoc: "
msg3: .asciiz "\nKy tu sau: "
msg4: .asciiz "\nKhong ton tai ky tu truoc. "
msg5: .asciiz "\nKhong ton tai ky tu sau. "

	
	.text
main:	
     	# In ra màn hình thông báo nh?p
    	li $v0, 4
   	la $a0, msg1
    	syscall
	
    	# Nh?p ký t? t? bàn phím
    	li $v0, 12
    	syscall
    	move $s0, $v0  # L?u ký t? nh?p vào thanh ghi $s0

	li $t0, 'a'  # ??t giá tr? ASCII c?a 'a' vào thanh ghi $t0
	beq $s0, $t0, label_equal_a_true # N?u $s0 b?ng $t0 (t?c là b?ng 'a') thì nh?y ??n label_equala_true    	
    	# In ra màn hình thông báo
    	li $v0, 4
    	la $a0, msg2
    	syscall
    	
    	# Tìm ký t? tr??c
    	addi $t0, $s0, -1  # Gi?m giá tr? c?a ký t? ?i 1
    	
    	li $v0, 11
    	move $a0, $t0
    	syscall
    	
    	j next_1
label_equal_a_true:
	# In ra màn hình thông báo
	li $v0, 4
   	la $a0, msg4
    	syscall
    	j next_1
next_1:
	li $t0, 'z'  # ??t giá tr? ASCII c?a 'a' vào thanh ghi $t0
	beq $s0, $t0, label_equal_z_true # N?u $s0 b?ng $t0 (t?c là b?ng 'a') thì nh?y ??n label_equala_true    	
    	# In ra màn hình thông báo
    	li $v0, 4
    	la $a0, msg3
    	syscall
    	# Tìm ký t? sau
    	addi $t0, $s0, 1  # T?ng giá tr? c?a ký t? lên 1
    	#In ki tu sau
    	li $v0, 11
    	move $a0, $t0
    	syscall

    	# K?t thúc ch??ng trình
    	li $v0, 10
    	syscall
label_equal_z_true:
	# In ra màn hình thông báo
	li $v0, 4
   	la $a0, msg5
    	syscall
