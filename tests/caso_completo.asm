.data
.align 3
g_contador: .space 8
.align 3
g_pi: .space 8
.align 3
g_saludo: .space 8
.align 2
__depth: .word 0
__err_div_msg: .asciiz "[ERROR DE EJECUCION] Division entre cero"
__err_stack_msg: .asciiz "[ERROR DE EJECUCION] Desbordamiento de pila: mas de 1000 llamadas anidadas"
.align 3
dbl1: .double 3.14
str1: .asciiz "Hola"
__noret_factorial: .asciiz "[ERROR DE EJECUCION] La funcion 'factorial' termino sin retornar un valor"
__noret_area_circulo: .asciiz "[ERROR DE EJECUCION] La funcion 'area_circulo' termino sin retornar un valor"
__noret_maximo: .asciiz "[ERROR DE EJECUCION] La funcion 'maximo' termino sin retornar un valor"
str2: .asciiz " mundo"
str3: .asciiz "factorial(5) ="
str4: .asciiz "area r=2:"
str5: .asciiz "maximo(7, 12) ="
str6: .asciiz "suma 1..10 ="
str7: .asciiz "contador local ="
str8: .asciiz "contador global ="
str9: .asciiz "promedio ="
str10: .asciiz "negativo:"
str11: .asciiz "no cero:"
str12: .asciiz "las cadenas son iguales"
__noret_main: .asciiz "[ERROR DE EJECUCION] La funcion 'main' termino sin retornar un valor"

.text
.globl main
main:
    li $t0, -8
    and $sp, $sp, $t0          # alinea la pila a 8 bytes (para los double)
    move $fp, $sp
    # contador = 0
    li $t0, 0
    la $t9, g_contador
    sw $t0, 0($t9)
    # pi = 3.14
    la $t9, dbl1
    l.d $f0, 0($t9)
    la $t9, g_pi
    s.d $f0, 0($t9)
    # saludo = "Hola"
    la $t0, str1
    la $t9, g_saludo
    sw $t0, 0($t9)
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
    # func area_circulo(r):
f_area_circulo:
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
    # t5 = pi * r
    la $t9, g_pi
    l.d $f0, 0($t9)
    l.d $f2, 16($fp)
    mul.d $f0, $f0, $f2
    s.d $f0, -8($fp)
    # t6 = t5 * r
    l.d $f0, -8($fp)
    l.d $f2, 16($fp)
    mul.d $f0, $f0, $f2
    s.d $f0, -16($fp)
    # return t6
    l.d $f0, -16($fp)
    j f_area_circulo_ret
    # end_func
    la $a0, __noret_area_circulo
    j __error
f_area_circulo_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func maximo(a, b):
f_maximo:
    addi $sp, $sp, -16
    sw $ra, 8($sp)
    sw $fp, 0($sp)
    move $fp, $sp
    addi $sp, $sp, -8
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t7 = a > b
    lw $t0, 24($fp)
    lw $t1, 16($fp)
    sgt $t0, $t0, $t1
    sw $t0, -8($fp)
    # if_false t7 goto L2
    lw $t0, -8($fp)
    beq $t0, $zero, L2
    # return a
    lw $v0, 24($fp)
    j f_maximo_ret
    # goto L3
    j L3
    # L2:
L2:
    # return b
    lw $v0, 16($fp)
    j f_maximo_ret
    # L3:
L3:
    # end_func
    la $a0, __noret_maximo
    j __error
f_maximo_ret:
    lw $t0, __depth
    addi $t0, $t0, -1
    sw $t0, __depth
    move $sp, $fp
    lw $fp, 0($sp)
    lw $ra, 8($sp)
    addi $sp, $sp, 16
    jr $ra
    # func contar_hasta(limite):
f_contar_hasta:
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
    # i = 1
    li $t0, 1
    sw $t0, -8($fp)
    # L4:
L4:
    # t8 = i <= limite
    lw $t0, -8($fp)
    lw $t1, 16($fp)
    sle $t0, $t0, $t1
    sw $t0, -16($fp)
    # if_false t8 goto L5
    lw $t0, -16($fp)
    beq $t0, $zero, L5
    # contador = contador + 1
    la $t9, g_contador
    lw $t0, 0($t9)
    li $t1, 1
    add $t0, $t0, $t1
    la $t9, g_contador
    sw $t0, 0($t9)
    # i = i + 1
    lw $t0, -8($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -8($fp)
    # goto L4
    j L4
    # L5:
L5:
    # end_func
f_contar_hasta_ret:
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
    addi $sp, $sp, -136
    lw $t0, __depth
    addi $t0, $t0, 1
    sw $t0, __depth
    li $t1, 1000
    bgt $t0, $t1, __err_stack
    # t11 = saludo + " mundo"
    la $t9, g_saludo
    lw $a0, 0($t9)
    la $a1, str2
    jal __concat
    sw $v0, -8($fp)
    # param t11
    addi $sp, $sp, -8
    lw $t0, -8($fp)
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
    # param 5
    addi $sp, $sp, -8
    li $t0, 5
    sw $t0, 0($sp)
    # t12 = call factorial, 1
    jal f_factorial
    addi $sp, $sp, 8           # saca los argumentos
    sw $v0, -16($fp)
    # param "factorial(5) ="
    addi $sp, $sp, -8
    la $t0, str3
    sw $t0, 0($sp)
    # param t12
    addi $sp, $sp, -8
    lw $t0, -16($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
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
    addi $sp, $sp, 16           # saca los argumentos
    # t13 = (float) 2
    li $t0, 2
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -24($fp)
    # param t13
    addi $sp, $sp, -8
    l.d $f0, -24($fp)
    s.d $f0, 0($sp)
    # t14 = call area_circulo, 1
    jal f_area_circulo
    addi $sp, $sp, 8           # saca los argumentos
    s.d $f0, -32($fp)
    # param "area r=2:"
    addi $sp, $sp, -8
    la $t0, str4
    sw $t0, 0($sp)
    # param t14
    addi $sp, $sp, -8
    l.d $f0, -32($fp)
    s.d $f0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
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
    addi $sp, $sp, 16           # saca los argumentos
    # param 7
    addi $sp, $sp, -8
    li $t0, 7
    sw $t0, 0($sp)
    # param 12
    addi $sp, $sp, -8
    li $t0, 12
    sw $t0, 0($sp)
    # t15 = call maximo, 2
    jal f_maximo
    addi $sp, $sp, 16           # saca los argumentos
    sw $v0, -40($fp)
    # param "maximo(7, 12) ="
    addi $sp, $sp, -8
    la $t0, str5
    sw $t0, 0($sp)
    # param t15
    addi $sp, $sp, -8
    lw $t0, -40($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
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
    addi $sp, $sp, 16           # saca los argumentos
    # suma = 0
    li $t0, 0
    sw $t0, -48($fp)
    # k = 1
    li $t0, 1
    sw $t0, -56($fp)
    # L6:
L6:
    # t16 = k <= 10
    lw $t0, -56($fp)
    li $t1, 10
    sle $t0, $t0, $t1
    sw $t0, -64($fp)
    # if_false t16 goto L7
    lw $t0, -64($fp)
    beq $t0, $zero, L7
    # suma = suma + k
    lw $t0, -48($fp)
    lw $t1, -56($fp)
    add $t0, $t0, $t1
    sw $t0, -48($fp)
    # k = k + 1
    lw $t0, -56($fp)
    li $t1, 1
    add $t0, $t0, $t1
    sw $t0, -56($fp)
    # goto L6
    j L6
    # L7:
L7:
    # param "suma 1..10 ="
    addi $sp, $sp, -8
    la $t0, str6
    sw $t0, 0($sp)
    # param suma
    addi $sp, $sp, -8
    lw $t0, -48($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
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
    addi $sp, $sp, 16           # saca los argumentos
    # contador.1 = 100
    li $t0, 100
    sw $t0, -88($fp)
    # param "contador local ="
    addi $sp, $sp, -8
    la $t0, str7
    sw $t0, 0($sp)
    # param contador.1
    addi $sp, $sp, -8
    lw $t0, -88($fp)
    sw $t0, 0($sp)
    # call imprimir, 2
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
    addi $sp, $sp, 16           # saca los argumentos
    # param 3
    addi $sp, $sp, -8
    li $t0, 3
    sw $t0, 0($sp)
    # call contar_hasta, 1
    jal f_contar_hasta
    addi $sp, $sp, 8           # saca los argumentos
    # param "contador global ="
    addi $sp, $sp, -8
    la $t0, str8
    sw $t0, 0($sp)
    # param contador
    addi $sp, $sp, -8
    la $t9, g_contador
    lw $t0, 0($t9)
    sw $t0, 0($sp)
    # call imprimir, 2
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
    addi $sp, $sp, 16           # saca los argumentos
    # t19 = suma / 4
    lw $t0, -48($fp)
    li $t1, 4
    beq $t1, $zero, __err_div      # division entre cero
    div $t0, $t1
    mflo $t0
    sw $t0, -96($fp)
    # t20 = (float) t19
    lw $t0, -96($fp)
    mtc1 $t0, $f0
    cvt.d.w $f0, $f0
    s.d $f0, -104($fp)
    # promedio = t20
    l.d $f0, -104($fp)
    s.d $f0, -112($fp)
    # param "promedio ="
    addi $sp, $sp, -8
    la $t0, str9
    sw $t0, 0($sp)
    # param promedio
    addi $sp, $sp, -8
    l.d $f0, -112($fp)
    s.d $f0, 0($sp)
    # call imprimir, 2
    lw $a0, 8($sp)
    li $v0, 4                  # print_string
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
    addi $sp, $sp, 16           # saca los argumentos
    # t21 = -suma
    lw $t0, -48($fp)
    neg $t0, $t0
    sw $t0, -120($fp)
    # t22 = 0 == 0
    li $t0, 0
    li $t1, 0
    seq $t0, $t0, $t1
    sw $t0, -128($fp)
    # param "negativo:"
    addi $sp, $sp, -8
    la $t0, str10
    sw $t0, 0($sp)
    # param t21
    addi $sp, $sp, -8
    lw $t0, -120($fp)
    sw $t0, 0($sp)
    # param "no cero:"
    addi $sp, $sp, -8
    la $t0, str11
    sw $t0, 0($sp)
    # param t22
    addi $sp, $sp, -8
    lw $t0, -128($fp)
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
    # t23 = saludo == "Hola"
    la $t9, g_saludo
    lw $a0, 0($t9)
    la $a1, str1
    jal __strequal
    sw $v0, -136($fp)
    # if_false t23 goto L8
    lw $t0, -136($fp)
    beq $t0, $zero, L8
    # param "las cadenas son iguales"
    addi $sp, $sp, -8
    la $t0, str12
    sw $t0, 0($sp)
    # call imprimir, 1
    lw $a0, 0($sp)
    li $v0, 4                  # print_string
    syscall
    li $a0, 10
    li $v0, 11                 # salto de linea
    syscall
    addi $sp, $sp, 8           # saca los argumentos
    # L8:
L8:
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
