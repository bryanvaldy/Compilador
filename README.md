# Compilador — Proyecto Final de Compiladores

Compilador escrito en **Python puro** (sin PLY, ANTLR, Flex ni otras librerías de análisis) que traduce un lenguaje tipo C a **ensamblador MIPS32** ejecutable en el simulador **MARS 4.5**.

---

## 1. Manual de uso

### Requisitos
- Python 3.8 o superior
- Java (para MARS)
- MARS 4.5: https://github.com/dpetersanderson/MARS/releases

### Compilar
```
python main.py tests/caso_valido.txt
```
Si no hay errores, se genera `tests/caso_valido.asm` (mismo nombre, extensión `.asm`) y se imprime el código intermedio.

| Opción | Qué muestra |
|---|---|
| `--tokens` | Lista de tokens: línea, columna, tipo y lexema |
| `--ast` | AST, AST decorado (con el tipo de cada expresión) y tabla de símbolos |
| `--cuadruplos` | Tabla de cuádruplos `# | op | arg1 | arg2 | resultado` |
| `--asm` | Ensamblador MIPS generado |
| `--todo` | Todo lo anterior |

Las opciones se pueden combinar: `python main.py tests/caso_valido.txt --tokens --ast --cuadruplos --asm`

### Ejecutar en MARS
Desde consola:
```
java -jar Mars4_5.jar nc tests/caso_valido.asm
```
(`nc` = sin el aviso de copyright). En la interfaz gráfica: **File → Open**, luego **Run → Assemble** (F3) y **Run → Go** (F5).

### Errores
- Cada fase reporta **todos** sus errores con línea y columna, y el compilador se detiene antes de la fase siguiente.
- Las advertencias (variables no usadas) se muestran solo si no hay errores y no detienen la compilación.
- Los errores de ejecución los detecta el programa en MARS y se imprimen como `[ERROR DE EJECUCION] ...`.

---

## 2. Resumen de las fases

```
texto ──► lexer.py ──► sintactico.py ──► semantico.py ──► intermedio.py ──► mips.py ──► .asm
          tokens        AST               AST decorado     cuádruplos        MIPS
                                          + tabla símbolos
```

### Fase 1 — Análisis léxico (`lexer.py`)
Recorre el texto con una expresión regular formada por todos los patrones de `TOKEN_SPECIFICATION`, en orden de prioridad (el primero que coincide gana). Las palabras reservadas se convierten a su token con `KEYWORD_MAP`. Los comentarios de varias líneas actualizan el contador de líneas.
**Errores:** carácter no reconocido, cadena sin cerrar, comentario sin cerrar y número mal formado (`3.14.15`, `12abc`, `5.`). Se registran y el análisis **continúa**.

### Fase 2 — Análisis sintáctico (`sintactico.py`)
Parser **descendente recursivo**: un método por regla de la gramática (ver `GRAMATICA.md`). Las expresiones tienen un método por nivel de precedencia (asignación → igualdad → relacional → aditiva → multiplicativa → unaria → primaria).
**Recuperación en modo pánico:** al encontrar un error se lanza `ParseError`; el bloque o el programa lo captura, lo guarda y llama a `synchronize()`, que descarta tokens hasta un punto seguro (después de `;`, antes de `}` o antes del inicio de otra sentencia). Así se reportan varios errores en una sola ejecución. Si el error ocurre justo en el inicio de la siguiente sentencia (falta un `;`), no se descarta nada para no perderla.

### Fase 3 — Análisis semántico (`semantico.py`)
Recorre el AST con un método `visit_<Nodo>` por cada tipo de nodo. Mantiene una **pila de ámbitos** (`SymbolTable`): al entrar a una función, bloque o `for` se apila una tabla nueva y al salir se quita. Para declarar se mira solo la tabla de arriba; para buscar, de arriba hacia abajo. Guarda en cada expresión su tipo (`node.type`): es el **AST decorado** que usa la Fase 4.
Un error en una expresión devuelve el tipo especial `error`, que se propaga sin repetir mensajes.

**Las 6 verificaciones obligatorias:**
| # | Verificación | Ejemplo de mensaje |
|---|---|---|
| 1 | Redeclaración en el mismo ámbito | `'a' ya fue declarado en el ámbito 'main' (línea 11)` |
| 2 | Variable no declarada o fuera de ámbito | `La variable 'b' no está declarada` |
| 3 | Tipos incompatibles en asignación | `No se puede inicializar 'entero' (int) con un valor de tipo 'float'` |
| 4 | Operador aplicado a tipos inválidos | `No se puede aplicar '*' a 'string' y 'string'` |
| 5 | Llamadas: existencia, cantidad y tipo de argumentos, void usado como valor | `La función 'doble' espera 1 argumento(s) pero recibió 2` |
| 6 | `return`: tipo correcto, void sin valor, fuera de función | `La función 'sin_valor' es void y no puede retornar un valor` |

Además: condición no numérica en `if/while/for`, `main` con parámetros y asignar a una función.

### Fase 4A — Código intermedio (`intermedio.py`)
Traduce el AST decorado a **código de tres direcciones**, guardado como cuádruplos `(op, arg1, arg2, resultado)`. Inserta las conversiones implícitas `int → float` (`itof`) donde la Fase 3 las permitió. Las variables que ocultan a otra se renombran (`contador` → `contador.1`).

### Fase 4B — Generación MIPS (`mips.py`)
Cada cuádruplo se traduce a MIPS: los operandos se cargan de memoria a registros, se opera y el resultado se guarda en memoria. Las variables globales van en `.data` (`g_nombre`); los parámetros, locales y temporales, en el registro de activación de su función.
**Errores de ejecución:** división entre cero, más de 1000 llamadas anidadas (recursión infinita) y función no void que termina sin `return`.

---

## 3. Instrucciones del código intermedio

| Instrucción | Cuádruplo `(op, arg1, arg2, res)` | Significado |
|---|---|---|
| `x = a` | `(=, a, -, x)` | Copia |
| `t = a op b` | `(op, a, b, t)` | `op` ∈ `+ - * / < > <= >= == !=` (las comparaciones dan 1 o 0) |
| `t = -a` | `(neg, a, -, t)` | Menos unario |
| `t = (float) a` | `(itof, a, -, t)` | Conversión implícita int → float |
| `L:` | `(label, -, -, L)` | Etiqueta |
| `goto L` | `(goto, -, -, L)` | Salto incondicional |
| `if_false a goto L` | `(if_false, a, -, L)` | Salta a `L` si `a` vale 0 |
| `param a` | `(param, a, -, -)` | Pasa un argumento |
| `t = call f, n` | `(call, f, n, t)` | Llama a `f` con `n` argumentos (sin `t` si es void) |
| `return a` | `(return, a, -, -)` | Retorna (con o sin valor) |
| `func f(p1, p2):` / `end_func` | `(func, f, "p1, p2", -)` | Inicio y fin de una función |
| `halt` | `(halt, -, -, -)` | Fin del programa |

### Ejemplo comentado (`tests/caso_valido.txt`)

Fuente:
```c
float promedio(float n1, float n2, float n3) {
    return (n1 + n2 + n3) / 3;
}

string calificar(float nota) {
    if (nota >= 6) { return "Aprobado"; }
    else { return "Reprobado"; }
}
```

Código intermedio generado:
```
   0: call main, 0              // el código global termina llamando a main
   1: halt                      // y luego detiene el programa
   2: func promedio(n1, n2, n3):
   3:     t1 = n1 + n2          // la suma se evalúa de izquierda a derecha:
   4:     t2 = t1 + n3          //   (n1 + n2) + n3
   5:     t3 = (float) 3        // 3 es int y el otro operando es float: itof
   6:     t4 = t2 / t3          // división en float
   7:     return t4
   8: end_func
   9: func calificar(nota):
  10:     t5 = (float) 6        // nota es float, 6 es int: se convierte
  11:     t6 = nota >= t5       // t6 = 1 si se cumple, 0 si no
  12:     if_false t6 goto L1   // si es falso, salta a la rama else
  13:     return "Aprobado"     // rama entonces
  14:     goto L2               // salta el else
  15: L1:
  16:     return "Reprobado"    // rama else
  17: L2:
  18: end_func
```

Esquemas de traducción:
```
if (c) S1 else S2         while (c) S              for (I; c; P) S
-----------------         ----------------         -------------------
  if_false c goto L1      L1:                        I
  S1                        if_false c goto L2     L1:
  goto L2                   S                        if_false c goto L2
L1:                         goto L1                  S
  S2                      L2:                        P
L2:                                                  goto L1
                                                   L2:
```

---

## 4. Registro de activación

Cada valor ocupa **8 bytes** (los `int` y las direcciones de `string` usan la primera palabra; los `float` son `double`). La pila crece hacia direcciones menores.

```
   direcciones altas
   ┌──────────────────────────┐
   │ argumento 1              │  16 + 8·(n-1)($fp)  ┐
   │ ...                      │                     │ los pone el LLAMADOR
   │ argumento n              │  16($fp)            ┘ (un 'param' cada uno)
   ├──────────────────────────┤
   │ $ra  (dirección retorno) │   8($fp)            ┐
   ├──────────────────────────┤                     │ los guarda el LLAMADO
   │ $fp  anterior            │   0($fp)  ◄── $fp   ┘ (prólogo)
   ├──────────────────────────┤
   │ local / temporal 1       │  -8($fp)            ┐
   │ local / temporal 2       │ -16($fp)            │ variables locales
   │ ...                      │                     │ y temporales (t1, t2...)
   │ local / temporal k       │ -8·k($fp) ◄── $sp   ┘
   └──────────────────────────┘
   direcciones bajas
```

**Secuencia de llamada:**
1. **Llamador:** por cada argumento `addi $sp,$sp,-8` y lo guarda en `0($sp)`; luego `jal f_nombre`.
2. **Prólogo del llamado:** reserva 16 bytes, guarda `$ra` y `$fp`, hace `$fp = $sp`, reserva `8·k` bytes para locales y temporales, e incrementa el contador `__depth` (si pasa de 1000 → error de desbordamiento de pila).
3. **Cuerpo:** accede a todo con desplazamientos desde `$fp`.
4. **Retorno:** el valor queda en `$v0` (int/string) o `$f0` (float) y salta a `f_nombre_ret`.
5. **Epílogo:** decrementa `__depth`, restaura `$sp`, `$fp` y `$ra`, y regresa con `jr $ra`.
6. **Llamador:** saca los argumentos (`addi $sp,$sp,8·n`) y guarda `$v0`/`$f0` en el temporal del resultado.

Si una función no void llega a su final sin `return`, el epílogo imprime `[ERROR DE EJECUCION] La funcion '...' termino sin retornar un valor`.

---

## 5. Decisiones de diseño

- **Gramática:** tipo C, sin ambigüedad. El `else` se asocia con el `if` más cercano. Precedencia por niveles (un método cada uno). Funciones solo en el nivel global; se distinguen de una declaración mirando 2 tokens adelante (`tipo ID '('`).
- **Modo pánico:** los errores se capturan por sentencia dentro de cada bloque, así un error dentro de una función no descarta la función completa.
- **Ámbitos:** pila de tablas. Función, bloque `{ }` y `for` abren un ámbito. Los parámetros comparten ámbito con el cuerpo de la función (redeclarar un parámetro es error, como en C). Declarar un nombre que existe afuera es **sombreado**, no error.
- **Tipos:** estilo estricto. Solo se permite la conversión `int → float`.

---

## 6. Pruebas (`tests/`)

| Archivo | Qué prueba | Resultado esperado |
|---|---|---|
| `caso_valido.txt` + `.asm` | Promedio de 3 notas con funciones | Promedios 8.25 (Aprobado) y 5.1666… (Reprobado) |
| `caso_recursion.txt` | Factorial y Fibonacci recursivos + `while` y `for` | 1, 2, 6, 24, 120, 720 / 0, 1, 1, 2 … 55 |
| `caso_completo.txt` | Funciones, if, while, for, recursión, ámbitos, strings | Corre en MARS |
| `caso_avanzado.txt` | Llamadas anidadas, sombreado global, float | Corre en MARS |
| `error_lexico.txt` | Carácter inválido, número mal formado, cadena sin cerrar | 3 errores léxicos |
| `error_sintactico.txt` | Varios errores sintácticos | 5 errores en una ejecución |
| `error_semantico.txt` | Las 6 verificaciones | 13 errores en una ejecución |
| `caso_error_division.txt` | División entre cero | `[ERROR DE EJECUCION] Division entre cero` |
| `caso_error_recursion.txt` | Recursión infinita | `[ERROR DE EJECUCION] Desbordamiento de pila...` |
| `caso_error_sin_return.txt` | Función que termina sin return | `[ERROR DE EJECUCION] La funcion 'signo' termino...` |
| `capturas/` | Capturas de MARS de los tres casos pedidos | — |

---

## 7. Extras implementados

- **Float en MIPS:** operaciones y comparaciones con instrucciones de doble precisión (`add.d`, `c.lt.d`...).
- **String en MIPS:** concatenación con `+` (`__concat`) y comparación con `==` / `!=` (`__strequal`).
- **Plegado de constantes:** `2 * 3 + 4` se calcula al compilar y queda `10` (no se pliega una división entre cero).
- **Optimización de mirilla:** `t5 = a + b` seguido de `x = t5` se reduce a `x = a + b`; se elimina un `goto L` seguido de `L:`.
- **Advertencias de la Fase 3:** variables y parámetros declarados que nunca se usan.
