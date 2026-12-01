.data
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
__noret_factorial: .asciiz "[ERROR DE EJECUCION] La funcion 'factorial' termino sin retornar un valor"
__noret_fibonacci: .asciiz "[ERROR DE EJECUCION] La funcion 'fibonacci' termino sin retornar un valor"
str1: .asciiz "factorial("
str2: .asciiz ") ="
str3: .asciiz "fibonacci("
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
    # func factorial(n):
f_factorial:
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
    # t1 = n <= 1
    lw $t0, 16($fp)
    li $t1, 1
    sle $t0, $t0, $t1
    sw $t0, -8($fp)
    # if_false t1 goto L1
    lw $t0, -8($fp)
    beq $t0, $zero, L1
    # return 1
    li $v0, 1
    j f_factorial_ret
    # L1:
L1:
    # t2 = n - 1
    lw $t0, 16($fp)
    li $t1, 1
    sub $t0, $t0, $t1
    sw $t0, -16($fp)
    # param t2
    addi $sp, $sp, -8
    lw $t0, -16($fp)
    sw $t0, 0($sp)
    # t3 = call factorial, 1
    jal f_factorial
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -24($fp)
    # t4 = n * t3
    lw $t0, 16($fp)
    lw $t1, -24($fp)
    mul $t0, $t0, $t1
    sw $t0, -32($fp)
    # return t4
    lw $v0, -32($fp)
    j f_factorial_ret
    # end_func
    la $a0, __noret_factorial
    j __error
f_factorial_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func fibonacci(n):
f_fibonacci:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -48
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t5 = n < 2
    lw $t0, 16($fp)
    li $t1, 2
    slt $t0, $t0, $t1
    sw $t0, -8($fp)
    # if_false t5 goto L2
    lw $t0, -8($fp)
    beq $t0, $zero, L2
    # return n
    lw $v0, 16($fp)
    j f_fibonacci_ret
    # L2:
L2:
    # t6 = n - 1
    lw $t0, 16($fp)
    li $t1, 1
    sub $t0, $t0, $t1
    sw $t0, -16($fp)
    # param t6
    addi $sp, $sp, -8
    lw $t0, -16($fp)
    sw $t0, 0($sp)
    # t7 = call fibonacci, 1
    jal f_fibonacci
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -24($fp)
    # t8 = n - 2
    lw $t0, 16($fp)
    li $t1, 2
    sub $t0, $t0, $t1
    sw $t0, -32($fp)
    # param t8
    addi $sp, $sp, -8
    lw $t0, -32($fp)
    sw $t0, 0($sp)
    # t9 = call fibonacci, 1
    jal f_fibonacci
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -40($fp)
    # t10 = t7 + t9
    lw $t0, -24($fp)
    lw $t1, -40($fp)
    add $t0, $t0, $t1
    sw $t0, -48($fp)
    # return t10
    lw $v0, -48($fp)
    j f_fibonacci_ret
    # end_func
    la $a0, __noret_fibonacci
    j __error
f_fibonacci_ret:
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
    addi $sp, $sp, -64
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # i = 1
    li $t0, 1
    sw $t0, -8($fp)
    # L3:
L3:
    # t11 = i <= 6
    lw $t0, -8($fp)
    li $t1, 6
    sle $t0, $t0, $t1
    sw $t0, -16($fp)
    # if_false t11 goto L4
    lw $t0, -16($fp)
    beq $t0, $zero, L4
    # param i
    addi $sp, $sp, -8
    lw $t0, -8($fp)
    sw $t0, 0($sp)
    # t12 = call factorial, 1
    jal f_factorial
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -24($fp)
    # param "factorial("
    addi $sp, $sp, -8
    la $t0, str1
    sw $t0, 0($sp)
    # param i
    addi $sp, $sp, -8
    lw $t0, -8($fp)
    sw $t0, 0($sp)
    # param ") ="
    addi $sp, $sp, -8
    la $t0, str2
    sw $t0, 0($sp)
    # param t12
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
    lw $a0, 16($sp)
    li $v0, 1                  # print_int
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
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 32           # saca los argumentos
    # i = i + 1
    lw $t0, -8($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -8($fp)
    # goto L3
    j L3
    # L4:
L4:
    # k = 0
    li $t0, 0
    sw $t0, -40($fp)
    # L5:
L5:
    # t14 = k <= 10
    lw $t0, -40($fp)
    li $t1, 10
    sle $t0, $t0, $t1
    sw $t0, -48($fp)
    # if_false t14 goto L6
    lw $t0, -48($fp)
    beq $t0, $zero, L6
    # param k
    addi $sp, $sp, -8
    lw $t0, -40($fp)
    sw $t0, 0($sp)
    # t15 = call fibonacci, 1
    jal f_fibonacci
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -56($fp)
    # param "fibonacci("
    addi $sp, $sp, -8
    la $t0, str3
    sw $t0, 0($sp)
    # param k
    addi $sp, $sp, -8
    lw $t0, -40($fp)
    sw $t0, 0($sp)
    # param ") ="
    addi $sp, $sp, -8
    la $t0, str2
    sw $t0, 0($sp)
    # param t15
    addi $sp, $sp, -8
    lw $t0, -56($fp)
    sw $t0, 0($sp)
    # call imprimir, 4
    lw $a0, 24($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 32
    li $v0, 11                 # espacio
    syscall
    lw $a0, 16($sp)
    li $v0, 1                  # print_int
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
    li $v0, 1                  # print_int
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 32           # saca los argumentos
    # k = k + 1
    lw $t0, -40($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -40($fp)
    # goto L5
    j L5
    # L6:
L6:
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
