	.data
array1: .space 12 # khai báo 1 m?ng có 12 bytes 
	
	.text
__start:
	la $t0, array1 # load array1 vào thang ghi $t0
	li $t1, 5 #load gia tr? 5 vào thanh ghi $t1
	sw $t1, ($t0) #l?u giá tr? c?a $t1 vào bytes ??u c?a $t0
	li $t1, 13 #load giá tr? 13 vào thanh ghi $t1
	sw $t1, 4($t0) # l?u giá tr? c?a $t1 vào bytes th? 4 c?a $t0
	li $t1, -7 #load giá tr? -7 vào thanh ghi $t1
	sw $t1, 8($t0) # l?u giá tr? c?a $t1 vào bytes th? 8 c?a $t0 
	