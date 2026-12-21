		.data
string1:	.asciiz "Print this.\n"

		.text

main:		li $v0, 4 #load mã d?ch v? 4 vào thanh ghi $v0 
		la $a0, string1 #load giá tr? string1 vào thanh ghi $a0
		syscall
