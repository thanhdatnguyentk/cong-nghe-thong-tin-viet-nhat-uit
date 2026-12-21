	.data
int1: 	.word
int2:	.word
	.text
main:
	li $v0, 5 # luu vo v0
	syscall
	sw $v0, int1
	lw $t0, int1
	li $v0, 5 
	syscall
	sw $v0, int2
	lw $t1, int2
        add $a0, $t0, $t1
	li $v0, 1
	syscall
