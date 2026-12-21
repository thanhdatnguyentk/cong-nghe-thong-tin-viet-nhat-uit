	.data
sum:	.word
i:	.word
n:	.word
	.text
main:
	li $s2, 0 	#gán s2 = 0
	sw $s2, sum	#gán sum vào s2
	sw $s0, i	#gán i vào s0
	sw $s1, n	#gán n vào s1
	j label_loop    #nh?y den vong loop
label_loop:
	slt $s3, $s0, $s1	# neu i < n thi luu 0 vao s3
	beq $s3, 0, label_end   # N?u i == n, nh?y ??n label_end
	add $s2, $s2, $s0     	# Sum = Sum + i
	add $s0, $s0, 1		# i = i +1
	j label_loop		# nhay lai label_loop
label_end:
