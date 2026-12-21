.data
	a: .word
	b: .word
	c: .word
	d: .word
.text
	sw $s2, a # *a -> s2
	sw $s3, b # *b -> s3
	li $s2, 6 # a = 6
	li $s3, 5 # b = 5
	sw $s4, c # *c -> s4
	sub $s4, $s2, $s3 # c = a - b
	sw $s5, d # *d -> s5
	add $s5, $s2, $s3 # d = a + b
 	
 	