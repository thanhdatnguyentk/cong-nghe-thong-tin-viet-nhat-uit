.data
    array: .word 0:10  # Khai báo m?ng a v?i 10 ph?n t?, kh?i t?o b?ng 0

.text
.globl main

main:
    # Gán giá tr? 0 cho a[9]
    li $t0, 9        
    sll $t0, $t0, 2 
    la $t1, array     
    add $t2, $t1, $t0 
    sw $zero, 0($t2)  

    # Vòng l?p
    li $t0, 0       
loop:
    # Ki?m tra ?i?u ki?n k?t thúc vòng l?p
    bge $t0, 10, end_loop

    # Tính ??a ch? c?a a[i] và a[i+1]
    sll $t1, $t0, 2  
    la $t2, array     
    add $t3, $t2, $t1 
    addi $t4, $t3, 4  

    # Gán giá tr? c?a a[i+1] cho a[i]
    lw $t5, 0($t4)  
    sw $t5, 0($t3) 

    # T?ng bi?n ??m i lên 1
    addi $t0, $t0, 1

    # Quay l?i ??u vòng l?p
    j loop

end_loop:
    # K?t thúc ch??ng trình
    li $v0, 10
    syscall