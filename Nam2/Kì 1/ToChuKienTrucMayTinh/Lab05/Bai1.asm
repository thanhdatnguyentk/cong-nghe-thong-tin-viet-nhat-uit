	.data
msg1:	.asciiz "Moi nhap so gia tri cua mang: "
msg2:	.asciiz "Moi nhap gia tri thu: "
msg3:	.asciiz "Gia tri lon nhat: "
msg4:	.asciiz "Gia tri nho nhat: "
msg5:	.asciiz "Tong cac gia : "
enter:  .asciiz "\n"	
	.text
main:
	li $v0, 4
   	la $a0, msg1
    	syscall
    	
    	li $v0, 5
    	syscall
    	move $s1, $v0 # s1  = n
    	li $s0 , 0 # s0 = 0
    	j loop
loop:
	slt $s3, $s0, $s1
	beq $s3, 0, label_end_array1  # N?u i == n, nh?y ??n label_end
    	
	
	
