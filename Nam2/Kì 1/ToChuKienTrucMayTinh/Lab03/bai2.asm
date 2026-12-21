	.data
string1: .asciiz 
	.text
main: 
	la $a0, string1 
	la $a1, 100
	li $v0, 8
	syscall
	li $v0, 4
	syscall