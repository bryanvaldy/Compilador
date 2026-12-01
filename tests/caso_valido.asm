.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
__noret_promedio: .asciiz "[ERROR DE EJECUCION] La funcion 'promedio' termino sin retornar un valor"
str1: .asciiz "Aprobado"
str2: .asciiz "Reprobado"
__noret_calificar: .asciiz "[ERROR DE EJECUCION] La funcion 'calificar' termino sin retornar un valor"
str3: .asciiz "- notas:"
str4: .asciiz "Promedio:"
str5: .asciiz "->"
str6: .asciiz "Ana"
.align 3
dbl1: .double 8.5
.align 3
dbl2: .double 9.25
str7: .asciiz "Luis"
.align 3
dbl3: .double 6.5
__noret_main: .asciiz "[ERROR DE EJECUCION] La funcion 'main' termino sin retornar un valor"

.text
.globl main
main:
    li $t0, -8
    and $sp, $sp, $t0          # alinea la pila a 8 bytes (para los double)
    move $fp, $sp
    # call main, 0
    jal f_main
    # halt
    li $v0, 10
    syscall
    # func promedio(n1, n2, n3):
f_promedio:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -32
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t1 = n1 + n2
    l.d $f0, 32($fp)
    l.d $f2, 24($fp)
    add.d $f0, $f0, $f2
    s.d $f0, -8($fp)
    # t2 = t1 + n3
    l.d $f0, -8($fp)
    l.d $f2, 16($fp)
    add.d $f0, $f0, $f2
    s.d $f0, -16($fp)
    # t3 = (float) 3
    li $t0, 3
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -24($fp)
    # t4 = t2 / t3
    l.d $f0, -16($fp)
    l.d $f2, -24($fp)
    mtc1 $zero, $f4
    cvt.d.w $f4, $f4
    c.eq.d $f2, $f4
    bc1t __err_div               # division entre cero
    div.d $f0, $f0, $f2
    s.d $f0, -32($fp)
    # return t4
    l.d $f0, -32($fp)
    j f_promedio_ret
    # end_func
    la $a0, __noret_promedio
    j __error
f_promedio_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func calificar(nota):
f_calificar:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -16
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t5 = (float) 6
    li $t0, 6
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -8($fp)
    # t6 = nota >= t5
    l.d $f0, 16($fp)
    l.d $f2, -8($fp)
    c.le.d $f2, $f0
    li $t0, 1
    bc1t __fcmp1
    li $t0, 0
__fcmp1:
    sw $t0, -16($fp)
    # if_false t6 goto L1
    lw $t0, -16($fp)
    beq $t0, $zero, L1
    # return "Aprobado"
    la $v0, str1
    j f_calificar_ret
    # goto L2
    j L2
    # L1:
L1:
    # return "Reprobado"
    la $v0, str2
    j f_calificar_ret
    # L2:
L2:
    # end_func
    la $a0, __noret_calificar
    j __error
f_calificar_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func mostrar(nombre, n1, n2, n3):
f_mostrar:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -24
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # param n1
    addi $sp, $sp, -8
    l.d $f0, 32($fp)
    s.d $f0, 0($sp)
    # param n2
    addi $sp, $sp, -8
    l.d $f0, 24($fp)
    s.d $f0, 0($sp)
    # param n3
    addi $sp, $sp, -8
    l.d $f0, 16($fp)
    s.d $f0, 0($sp)
    # t7 = call promedio, 3
    jal f_promedio
    addi $sp, $sp, 24           # saca los argumentos
    s.d $f0, -8($fp)
    # p = t7
    l.d $f0, -8($fp)
    s.d $f0, -16($fp)
    # param nombre
    addi $sp, $sp, -8
    lw $t0, 40($fp)
    sw $t0, 0($sp)
    # param "- notas:"
    addi $sp, $sp, -8
    la $t0, str3
    sw $t0, 0($sp)
    # param n1
    addi $sp, $sp, -8
    l.d $f0, 32($fp)
    s.d $f0, 0($sp)
    # param n2
    addi $sp, $sp, -8
    l.d $f0, 24($fp)
    s.d $f0, 0($sp)
    # param n3
    addi $sp, $sp, -8
    l.d $f0, 16($fp)
    s.d $f0, 0($sp)
    # call imprimir, 5
    lw $a0, 32($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 24($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    l.d $f12, 16($sp)
    li $v0, 3                  # print_double
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    l.d $f12, 8($sp)
    li $v0, 3                  # print_double
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    l.d $f12, 0($sp)
    li $v0, 3                  # print_double
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 40           # saca los argumentos
    # param p
    addi $sp, $sp, -8
    l.d $f0, -16($fp)
    s.d $f0, 0($sp)
    # t8 = call calificar, 1
    jal f_calificar
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -24($fp)
    # param "Promedio:"
    addi $sp, $sp, -8
    la $t0, str4
    sw $t0, 0($sp)
    # param p
    addi $sp, $sp, -8
    l.d $f0, -16($fp)
    s.d $f0, 0($sp)
    # param "->"
    addi $sp, $sp, -8
    la $t0, str5
    sw $t0, 0($sp)
    # param t8
    addi $sp, $sp, -8
    lw $t0, -24($fp)
    sw $t0, 0($sp)
    # call imprimir, 4
    lw $a0, 24($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    l.d $f12, 16($sp)
    li $v0, 3                  # print_double
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 32           # saca los argumentos
    # end_func
f_mostrar_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func main():
f_main:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -24
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t9 = (float) 7
    li $t0, 7
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -8($fp)
    # param "Ana"
    addi $sp, $sp, -8
    la $t0, str6
    sw $t0, 0($sp)
    # param 8.5
    addi $sp, $sp, -8
    la $t9, dbl1
    l.d $f0, 0($t9)
    s.d $f0, 0($sp)
    # param t9
    addi $sp, $sp, -8
    l.d $f0, -8($fp)
    s.d $f0, 0($sp)
    # param 9.25
    addi $sp, $sp, -8
    la $t9, dbl2
    l.d $f0, 0($t9)
    s.d $f0, 0($sp)
    # call mostrar, 4
    jal f_mostrar
    addi $sp, $sp, 32           # saca los argumentos
    # t10 = (float) 5
    li $t0, 5
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -16($fp)
    # t11 = (float) 4
    li $t0, 4
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -24($fp)
    # param "Luis"
    addi $sp, $sp, -8
    la $t0, str7
    sw $t0, 0($sp)
    # param t10
    addi $sp, $sp, -8
    l.d $f0, -16($fp)
    s.d $f0, 0($sp)
    # param 6.5
    addi $sp, $sp, -8
    la $t9, dbl3
    l.d $f0, 0($t9)
    s.d $f0, 0($sp)
    # param t11
    addi $sp, $sp, -8
    l.d $f0, -24($fp)
    s.d $f0, 0($sp)
    # call mostrar, 4
    jal f_mostrar
    addi $sp, $sp, 32           # saca los argumentos
    # return 0
    li $v0, 0
    j f_main_ret
    # end_func
    la $a0, __noret_main
    j __error
f_main_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra

# ======================= RUNTIME =======================
# __concat: $a0 = s1, $a1 = s2  ->  $v0 = nueva cadena s1 + s2 (memoria con sbrk)
__concat:
    move $t4, $a0
    move $t5, $a1
    li $t6, 0
    move $t0, $t4
__cc_len1:
    lb $t1, 0($t0)
    beqz $t1, __cc_len2s
    addi $t6, $t6, 1
    addi $t0, $t0, 1
    j __cc_len1
__cc_len2s:
    move $t0, $t5
__cc_len2:
    lb $t1, 0($t0)
    beqz $t1, __cc_alloc
    addi $t6, $t6, 1
    addi $t0, $t0, 1
    j __cc_len2
__cc_alloc:
    addi $a0, $t6, 1
    li $v0, 9
    syscall
    move $t7, $v0
    move $t0, $v0
__cc_cp1:
    lb $t1, 0($t4)
    beqz $t1, __cc_cp2
    sb $t1, 0($t0)
    addi $t0, $t0, 1
    addi $t4, $t4, 1
    j __cc_cp1
__cc_cp2:
    lb $t1, 0($t5)
    sb $t1, 0($t0)
    beqz $t1, __cc_done
    addi $t0, $t0, 1
    addi $t5, $t5, 1
    j __cc_cp2
__cc_done:
    move $v0, $t7
    jr $ra

# __strequal: $a0, $a1  ->  $v0 = 1 si son iguales, 0 si no
__strequal:
    lb $t0, 0($a0)
    lb $t1, 0($a1)
    bne $t0, $t1, __se_no
    beqz $t0, __se_yes
    addi $a0, $a0, 1
    addi $a1, $a1, 1
    j __strequal
__se_yes:
    li $v0, 1
    jr $ra
__se_no:
    li $v0, 0
    jr $ra

# Errores de ejecución: imprimen el mensaje y terminan el programa.
__err_div:
    la $a0, __err_div_msg
    j __error
__err_stack:
    la $a0, __err_stack_msg
    j __error
__error:
    li $v0, 4
    syscall
    li $a0, 10
    li $v0, 11
    syscall
    li $v0, 10
    syscall
