"""
MÓDULO: sintactico.py
PROYECTO FINAL: COMPILADORES - FASE 2
(Plantilla)

Analizador Sintáctico Descendente Recursivo. Cada regla de la gramática
(ver GRAMATICA.md) corresponde a un método de la clase Parser.

Nota: no se llama parser.py porque en Python 3.8 y 3.9 existe un módulo
estándar con ese nombre que tiene prioridad al hacer el import.
"""

from typing import List, Optional, Tuple

from lexer import Token

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class ASTNode:
    """Nodo del Árbol de Sintaxis Abstracta (AST)."""

    def __init__(self, kind: str, value: Optional[str] = None,
                 children: Optional[List['ASTNode']] = None, line: int = 0, column: int = 0):
        self.kind = kind            # Tipo de nodo: 'Programa', 'If', 'OpBinaria', ...
        self.value = value          # Dato asociado: nombre, operador, literal...
        self.children = children or []
        self.line = line            # Posición del token de origen (para la Fase 3)
        self.column = column

    def pretty(self, prefix: str = "", is_last: bool = True, is_root: bool = True) -> str:
        """Devuelve el árbol como texto con sangría."""
        label = self.kind if self.value is None else f"{self.kind}: {self.value}"
        if is_root:
            lines, child_prefix = [label], ""
        else:
            lines = [prefix + ("└── " if is_last else "├── ") + label]
            child_prefix = prefix + ("    " if is_last else "│   ")
        for i, child in enumerate(self.children):
            lines.append(child.pretty(child_prefix, i == len(self.children) - 1, False))
        return "\n".join(lines)


class ParseError(Exception):
    """Error sintáctico detectado (se lanza para abortar la regla actual)."""

    def __init__(self, message: str, line: int, column: int):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column

# ==============================================================================
# 2. CONSTANTES DE LA GRAMÁTICA
# ==============================================================================

# Operadores, delimitadores y palabras reservadas se comparan por su LEXEMA
# (token.value) con self.check(...), así no importa cómo se llamen sus tipos
# en el lexer. Identificadores y literales se comparan por su TIPO.
LITERALS = {'INT_LITERAL': 'Entero', 'FLOAT_LITERAL': 'Flotante', 'STRING_LITERAL': 'Cadena'}

TYPES = {'int', 'float', 'string', 'void'}

# Tokens con los que puede iniciar una sentencia: puntos de sincronización.
STATEMENT_START = TYPES | {'if', 'while', 'for', 'return', '{'}

# Operadores por nivel de precedencia (del más débil al más fuerte).
EQUALITY_OPS = ('==', '!=')
RELATIONAL_OPS = ('<', '>', '<=', '>=')
ADDITIVE_OPS = ('+', '-')
MULTIPLICATIVE_OPS = ('*', '/')
UNARY_OPS = ('-', '!')

# ==============================================================================
# 3. CLASE PRINCIPAL DEL ANALIZADOR SINTÁCTICO
# ==============================================================================

class Parser:
    """
    Analizador Sintáctico (Parser) descendente recursivo.
    Transforma una lista de Tokens en un AST y una lista de Errores Sintácticos.

    Regla general: cada regla de la gramática (GRAMATICA.md) es un método.
    Un método consume los tokens de su construcción y retorna un ASTNode;
    si encuentra un token inesperado lanza un ParseError (ver self.expect).
    """

    def __init__(self, tokens: List[Token]):
        # Se agrega un token EOF para no tener que revisar el fin de la lista.
        last = tokens[-1] if tokens else Token('EOF', '', 1, 0)
        eof = Token('EOF', '', last.line, last.column + len(last.value))
        self.tokens = list(tokens) + [eof]
        self.pos = 0
        self.errors: List[ParseError] = []

    # --------------------------------------------------------------------------
    # Utilidades
    # --------------------------------------------------------------------------

    @property
    def current(self) -> Token:
        return self.tokens[self.pos]

    def peek(self, k: int = 1) -> Token:
        """Mira k tokens adelante sin consumirlos (lookahead)."""
        return self.tokens[min(self.pos + k, len(self.tokens) - 1)]

    def check(self, *values: str) -> bool:
        """¿El token actual es alguno de estos lexemas? (no aplica a ID ni literales)"""
        tok = self.current
        return tok.type not in ('ID', 'EOF') and tok.type not in LITERALS and tok.value in values

    def at_end(self) -> bool:
        return self.current.type == 'EOF'

    def advance(self) -> Token:
        tok = self.current
        if not self.at_end():
            self.pos += 1
        return tok

    @staticmethod
    def describe(tok: Token) -> str:
        return "fin de archivo" if tok.type == 'EOF' else f"'{tok.value}'"

    def error(self, message: str, tok: Optional[Token] = None) -> ParseError:
        tok = tok or self.current
        return ParseError(message, tok.line, tok.column)

    def expect(self, value: str, context: str = "") -> Token:
        """Consume el lexema esperado o lanza un ParseError."""
        if self.check(value):
            return self.advance()
        msg = f"Se esperaba '{value}'{' ' + context if context else ''} pero se encontró {self.describe(self.current)}"
        # Para ';' y ')' faltantes se señala justo después del token anterior,
        # que es donde el programador olvidó escribirlo.
        if value in (';', ')') and self.pos > 0:
            prev = self.tokens[self.pos - 1]
            raise ParseError(msg, prev.line, prev.column + len(prev.value))
        raise self.error(msg)

    def expect_id(self, context: str = "") -> Token:
        if self.current.type == 'ID':
            return self.advance()
        raise self.error(f"Se esperaba un identificador{' ' + context if context else ''} "
                         f"pero se encontró {self.describe(self.current)}")

    # --------------------------------------------------------------------------
    # Recuperación de errores
    # --------------------------------------------------------------------------

    def synchronize(self, start: int = -1):
        """
        Recuperación en Modo Pánico: descarta tokens hasta un punto seguro.
        Se detiene después de un ';', antes de un '}' o antes del inicio de
        otra sentencia.

        start: posición donde empezó la sentencia que falló. Si ya se avanzó
        desde ahí y el token actual es un punto seguro (ej. falta el ';' y lo
        que sigue es 'int ...'), no se descarta nada: así no se pierde la
        siguiente sentencia. Si no se avanzó, se descarta al menos un token
        para no quedar en un ciclo infinito.
        """
        if self.pos > start and (self.check('}') or self.check(*STATEMENT_START)):
            return
        tok = self.advance()
        while not self.at_end():
            if tok.type == 'DELIMITER' and tok.value == ';':
                return
            if self.check('}') or self.check(*STATEMENT_START):
                return
            tok = self.advance()

    # --------------------------------------------------------------------------
    # programa -> ( funcion | declaracion | sentencia )* EOF
    # --------------------------------------------------------------------------

    def parse(self) -> Tuple[ASTNode, List[ParseError]]:
        """Analiza el programa completo y retorna (AST, errores)."""
        program = ASTNode('Programa')
        while not self.at_end():
            start = self.pos
            try:
                if self.check('}'):
                    raise self.error("Llave '}' sin una '{' que la abra")
                if self.is_function_start():
                    program.children.append(self.function())
                else:
                    program.children.append(self.statement())
            except ParseError as e:
                self.errors.append(e)
                self.synchronize(start)
        return program, self.errors

    def is_function_start(self) -> bool:
        """tipo ID '('  -> es una función (lookahead de 2 tokens)."""
        return (self.check(*TYPES) and self.peek(1).type == 'ID'
                and self.peek(2).type not in ('ID', 'EOF') and self.peek(2).value == '(')

    # --------------------------------------------------------------------------
    # Funciones
    # --------------------------------------------------------------------------

    def function(self) -> ASTNode:
        """funcion -> tipo ID '(' parametros? ')' bloque"""
        type_tok = self.advance()
        name = self.expect_id("como nombre de la función")
        self.expect('(', f"después del nombre de la función '{name.value}'")
        params = ASTNode('Parametros', line=name.line, column=name.column)
        if not self.check(')'):
            params.children.append(self.parameter())
            while self.check(','):
                self.advance()
                params.children.append(self.parameter())
        self.expect(')', "al cerrar los parámetros")
        if not self.check('{'):
            raise self.error(f"Se esperaba '{{' para iniciar el cuerpo de '{name.value}' "
                             f"pero se encontró {self.describe(self.current)}")
        body = self.block()
        # value = "tipo nombre"  (intermedio.py usa f.value.split()[1] para el nombre)
        return ASTNode('Funcion', f"{type_tok.value} {name.value}", [params, body],
                       type_tok.line, type_tok.column)

    def parameter(self) -> ASTNode:
        """parametro -> tipo ID      (value = "tipo nombre")"""
        if not self.check(*TYPES):
            raise self.error(f"Se esperaba el tipo del parámetro pero se encontró "
                             f"{self.describe(self.current)}")
        type_tok = self.advance()
        name = self.expect_id("como nombre del parámetro")
        return ASTNode('Parametro', f"{type_tok.value} {name.value}", line=name.line, column=name.column)

    # --------------------------------------------------------------------------
    # Sentencias
    # --------------------------------------------------------------------------

    def statement(self) -> ASTNode:
        """
        sentencia -> declaracion | if | while | for | return | bloque
                   | ';' | expresion ';'
        """
        if self.check(*TYPES):
            if self.is_function_start():
                raise self.error("Las funciones solo pueden declararse en el nivel global")
            return self.declaration()
        if self.check('if'):
            return self.if_statement()
        if self.check('while'):
            return self.while_statement()
        if self.check('for'):
            return self.for_statement()
        if self.check('return'):
            return self.return_statement()
        if self.check('{'):
            return self.block()
        if self.check(';'):
            tok = self.advance()
            return ASTNode('SentenciaVacia', line=tok.line, column=tok.column)
        if self.check('else'):
            raise self.error("'else' sin un 'if' que le corresponda")
        if self.current.type == 'ID' or self.current.type in LITERALS or self.check('(', '-', '!'):
            tok = self.current
            expr = self.expression()
            self.expect(';', "al final de la sentencia")
            return ASTNode('SentenciaExpresion', children=[expr], line=tok.line, column=tok.column)
        raise self.error(f"Sentencia no válida: se encontró {self.describe(self.current)}")

    def declaration(self, need_semicolon: bool = True) -> ASTNode:
        """declaracion -> tipo variable (',' variable)* ';'     variable -> ID ('=' expresion)?"""
        type_tok = self.advance()
        node = ASTNode('Declaracion', type_tok.value, line=type_tok.line, column=type_tok.column)
        while True:
            name = self.expect_id(f"después del tipo '{type_tok.value}'" if not node.children else "después de ','")
            var = ASTNode('Variable', name.value, line=name.line, column=name.column)
            if self.check('='):
                self.advance()
                var.children.append(self.expression())
            node.children.append(var)
            if not self.check(','):
                break
            self.advance()
        if need_semicolon:
            self.expect(';', "al final de la declaración")
        return node

    def block(self) -> ASTNode:
        """bloque -> '{' sentencia* '}'   (los errores se recuperan dentro del bloque)"""
        open_tok = self.expect('{')
        node = ASTNode('Bloque', line=open_tok.line, column=open_tok.column)
        while not self.check('}') and not self.at_end():
            start = self.pos
            try:
                node.children.append(self.statement())
            except ParseError as e:
                self.errors.append(e)
                self.synchronize(start)
        if self.at_end():
            raise ParseError(f"Falta '}}' para cerrar el bloque abierto en la línea {open_tok.line}",
                             self.current.line, self.current.column)
        self.advance()                                          # consume '}'
        return node

    # ---------- REGLA DE EJEMPLO ----------
    def if_statement(self) -> ASTNode:
        """if -> 'if' '(' expresion ')' sentencia ('else' sentencia)?"""
        tok = self.advance()                                    # consume 'if'
        self.expect('(', "después de 'if'")
        cond = self.expression()
        self.expect(')', "al cerrar la condición del 'if'")
        children = [ASTNode('Condicion', children=[cond]),
                    ASTNode('Entonces', children=[self.statement()])]
        if self.check('else'):            # el else se asocia con el if más cercano
            self.advance()
            children.append(ASTNode('SiNo', children=[self.statement()]))
        return ASTNode('If', children=children, line=tok.line, column=tok.column)

    def while_statement(self) -> ASTNode:
        """while -> 'while' '(' expresion ')' sentencia      While -> [Condicion, cuerpo]"""
        tok = self.advance()
        self.expect('(', "después de 'while'")
        cond = self.expression()
        self.expect(')', "al cerrar la condición del 'while'")
        body = self.statement()
        return ASTNode('While', children=[ASTNode('Condicion', children=[cond]), body],
                       line=tok.line, column=tok.column)

    def for_statement(self) -> ASTNode:
        """
        for -> 'for' '(' (declaracion | expresion)? ';' expresion? ';' expresion? ')' sentencia
        For -> [Inicio?, Condicion?, Paso?, cuerpo]   (el cuerpo siempre es el último)
        """
        tok = self.advance()
        self.expect('(', "después de 'for'")
        children = []
        if self.check(*TYPES):
            children.append(ASTNode('Inicio', children=[self.declaration(need_semicolon=False)]))
        elif not self.check(';'):
            children.append(ASTNode('Inicio', children=[self.expression()]))
        self.expect(';', "después de la inicialización del 'for'")
        if not self.check(';'):
            children.append(ASTNode('Condicion', children=[self.expression()]))
        self.expect(';', "después de la condición del 'for'")
        if not self.check(')'):
            children.append(ASTNode('Paso', children=[self.expression()]))
        self.expect(')', "al cerrar el encabezado del 'for'")
        children.append(self.statement())
        return ASTNode('For', children=children, line=tok.line, column=tok.column)

    def return_statement(self) -> ASTNode:
        """return -> 'return' expresion? ';'"""
        tok = self.advance()
        children = [] if self.check(';') else [self.expression()]
        self.expect(';', "después del 'return'")
        return ASTNode('Return', children=children, line=tok.line, column=tok.column)

    # --------------------------------------------------------------------------
    # Expresiones (un método por nivel de precedencia, del más débil al más fuerte)
    # --------------------------------------------------------------------------

    def expression(self) -> ASTNode:
        """expresion -> asignacion"""
        return self.assignment()

    def assignment(self) -> ASTNode:
        """asignacion -> ID '=' asignacion | igualdad      (asociativa a la derecha)"""
        if self.current.type == 'ID' and self.peek().type not in ('ID', 'EOF') \
                and self.peek().type not in LITERALS and self.peek().value == '=':
            name = self.advance()
            self.advance()                                      # consume '='
            value = self.assignment()
            return ASTNode('Asignacion', name.value, [value], name.line, name.column)
        node = self.equality()
        if self.check('='):
            raise self.error("Lado izquierdo de la asignación no válido: debe ser una variable")
        return node

    def binary_level(self, ops, next_level) -> ASTNode:
        """Regla genérica:  nivel -> siguiente (op siguiente)*   (asociativa a la izquierda)"""
        node = next_level()
        while self.check(*ops):
            op = self.advance()
            right = next_level()
            node = ASTNode('OpBinaria', op.value, [node, right], op.line, op.column)
        return node

    def equality(self) -> ASTNode:
        """igualdad -> relacional (('==' | '!=') relacional)*"""
        return self.binary_level(EQUALITY_OPS, self.relational)

    def relational(self) -> ASTNode:
        """relacional -> aditiva (('<' | '>' | '<=' | '>=') aditiva)*"""
        return self.binary_level(RELATIONAL_OPS, self.additive)

    def additive(self) -> ASTNode:
        """aditiva -> multiplicativa (('+' | '-') multiplicativa)*"""
        return self.binary_level(ADDITIVE_OPS, self.multiplicative)

    def multiplicative(self) -> ASTNode:
        """multiplicativa -> unaria (('*' | '/') unaria)*"""
        return self.binary_level(MULTIPLICATIVE_OPS, self.unary)

    def unary(self) -> ASTNode:
        """unaria -> ('-' | '!') unaria | primaria"""
        if self.check(*UNARY_OPS):
            op = self.advance()
            return ASTNode('OpUnaria', op.value, [self.unary()], op.line, op.column)
        return self.primary()

    def primary(self) -> ASTNode:
        """primaria -> literal | ID | ID '(' argumentos? ')' | '(' expresion ')'"""
        tok = self.current
        if tok.type in LITERALS:
            self.advance()
            return ASTNode(LITERALS[tok.type], tok.value, line=tok.line, column=tok.column)
        if tok.type == 'ID':
            self.advance()
            if self.check('('):
                self.advance()
                args = []
                if not self.check(')'):
                    args.append(self.expression())
                    while self.check(','):
                        self.advance()
                        args.append(self.expression())
                self.expect(')', f"al cerrar los argumentos de '{tok.value}'")
                return ASTNode('Llamada', tok.value, args, tok.line, tok.column)
            return ASTNode('Identificador', tok.value, line=tok.line, column=tok.column)
        if self.check('('):
            self.advance()
            node = self.expression()
            self.expect(')', "para cerrar el paréntesis")
            return node
        raise self.error(f"Se esperaba una expresión pero se encontró {self.describe(tok)}")
