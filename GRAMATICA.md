# Gramática del lenguaje

Notación: `*` = cero o más, `?` = opcional, `|` = alternativa, `'x'` = lexema literal.

## Programa
```
programa       -> ( funcion | sentencia )* EOF
funcion        -> tipo ID '(' parametros? ')' bloque
parametros     -> parametro ( ',' parametro )*
parametro      -> tipo ID
tipo           -> 'int' | 'float' | 'string' | 'void'
```

## Sentencias
```
sentencia      -> declaracion | if | while | for | return | bloque
                | ';' | expresion ';'
declaracion    -> tipo variable ( ',' variable )* ';'
variable       -> ID ( '=' expresion )?
bloque         -> '{' sentencia* '}'
if             -> 'if' '(' expresion ')' sentencia ( 'else' sentencia )?
while          -> 'while' '(' expresion ')' sentencia
for            -> 'for' '(' ( tipo variable (',' variable)* | expresion )? ';'
                            expresion? ';' expresion? ')' sentencia
return         -> 'return' expresion? ';'
```

## Expresiones (de menor a mayor precedencia)
```
expresion      -> asignacion
asignacion     -> ID '=' asignacion | igualdad            (asociativa a la derecha)
igualdad       -> relacional ( ( '==' | '!=' ) relacional )*
relacional     -> aditiva ( ( '<' | '>' | '<=' | '>=' ) aditiva )*
aditiva        -> multiplicativa ( ( '+' | '-' ) multiplicativa )*
multiplicativa -> unaria ( ( '*' | '/' ) unaria )*
unaria         -> ( '-' | '!' ) unaria | primaria
primaria       -> INT_LITERAL | FLOAT_LITERAL | STRING_LITERAL
                | ID | ID '(' argumentos? ')' | '(' expresion ')'
argumentos     -> expresion ( ',' expresion )*
```

## Nodos del AST
| Nodo | value | hijos |
|---|---|---|
| Programa | — | funciones y sentencias globales |
| Funcion | `"tipo nombre"` | Parametros, Bloque |
| Parametros / Parametro | — / `"tipo nombre"` | Parametro* / — |
| Declaracion | tipo | Variable* |
| Variable | nombre | valor inicial? |
| Bloque | — | sentencias |
| If | — | Condicion, Entonces, SiNo? |
| While | — | Condicion, cuerpo |
| For | — | Inicio?, Condicion?, Paso?, cuerpo |
| Return | — | expresión? |
| SentenciaExpresion / SentenciaVacia | — | expresión / — |
| Asignacion | variable | expresión |
| OpBinaria / OpUnaria | operador | izq, der / operando |
| Llamada | función | argumentos |
| Identificador, Entero, Flotante, Cadena | nombre o literal | — |

## Reglas de tipos (Fase 3)
- Asignación: tipos iguales, o `int` en una variable `float`. `float` en `int` es error.
- Aritméticos `+ - * /`: numérico con numérico → `int` si ambos son `int`, si no `float`. `string + string` → `string`.
- Relacionales `< > <= >=`: numérico con numérico → `int` (1 o 0).
- `==` y `!=`: numérico con numérico, o `string` con `string` → `int`.
- `-x` conserva el tipo numérico; `!x` da `int`.
- Condiciones de if/while/for: deben ser numéricas.
- `imprimir(...)` es predefinida: acepta cualquier cantidad de argumentos no void.
