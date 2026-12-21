    beq $s0, $s1, label_true # N?u i == j, nh?y ??n label_true
    sub $s2, $t0, $t1      # f = g - h
    j label_end           # Nh?y ??n label_end
label_true:
    add $s2, $t0, $t1      # f = g + h
label_end: