"""
MÓDULO: semantico.py
PROYECTO FINAL: COMPILADORES - FASE 3
(Plantilla)

Analizador Semántico: recorre el AST de la Fase 2 con un método visit_<Tipo>
por cada tipo de nodo, mantiene una Tabla de Símbolos con ámbitos anidados y
verifica tipos, declaraciones, llamadas y returns.
"""

from typing import Dict, List, NamedTuple, Optional, Tuple

from sintactico import ASTNode

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class Symbol(NamedTuple):
    """Entrada de la Tabla de Símbolos."""
    name: str
    category: str                   # 'variable', 'parametro' o 'funcion'
    type: str                       # tipo de la variable o tipo de retorno de la función
    scope: str                      # nombre del ámbito donde se declaró
    line: int
    params: Tuple[str, ...] = ()    # solo funciones: tipos de los parámetros
    variadic: bool = False          # solo funciones predefinidas como imprimir(...)

    def type_label(self) -> str:
        if self.category == 'funcion':
            return f"{self.type}({', '.join(self.params)})"
        return self.type


class SemanticError(NamedTuple):
    message: str
    line: int
    column: int


class SymbolTable:
    """Pila de ámbitos. Cada ámbito es un diccionario nombre -> Symbol."""

    def __init__(self):
        self.scopes: List[Tuple[str, Dict[str, Symbol]]] = [('global', {})]
        self.all_symbols: List[Symbol] = []     # historial para imprimir la tabla

    @property
    def current_scope(self) -> str:
        return self.scopes[-1][0]

    def open_scope(self, name: str):
        self.scopes.append((name, {}))

    def close_scope(self):
        self.scopes.pop()

    def declare(self, symbol: Symbol) -> Optional[Symbol]:
        """Declara en el ámbito actual. Si ya existía ahí, retorna el anterior."""
        scope = self.scopes[-1][1]
        if symbol.name in scope:
            return scope[symbol.name]               # redeclaración en el mismo ámbito
        scope[symbol.name] = symbol
        if symbol.scope != '-':                     # las predefinidas no se imprimen
            self.all_symbols.append(symbol)
        return None

    def lookup(self, name: str) -> Optional[Symbol]:
        """Busca desde el ámbito actual hacia el global."""
        for _, scope in reversed(self.scopes):     # del tope hacia el global
            if name in scope:
                return scope[name]
        return None

# ==============================================================================
# 2. REGLAS DE TIPOS
# ==============================================================================

ERROR = 'error'      # tipo de una expresión que ya generó un error (evita cascadas)
NUMERIC = ('int', 'float')

ARITHMETIC = ('+', '-', '*', '/')
RELATIONAL = ('<', '>', '<=', '>=')
EQUALITY = ('==', '!=')


def assignable(target: str, value: str) -> bool:
    """¿Se puede guardar un valor de tipo 'value' en una variable 'target'?
    Tabla de pares permitidos (estilo estricto): tipos iguales, o (float, int)."""
    return target == value or (target == 'float' and value == 'int')


def binary_result(op: str, left: str, right: str) -> str:
    """Tipo resultante de 'left op right', o ERROR si la combinación no es válida.
      aritméticos:  int op int -> int;  si alguno es float -> float
                    string + string -> string (concatenación)
      relacionales: numérico con numérico -> int (1 verdadero, 0 falso)
      == y !=:      numérico con numérico, o string con string -> int
    """
    if op in ARITHMETIC:
        if left in NUMERIC and right in NUMERIC:
            return 'float' if 'float' in (left, right) else 'int'
        if op == '+' and left == right == 'string':
            return 'string'
    elif op in RELATIONAL:
        if left in NUMERIC and right in NUMERIC:
            return 'int'
    elif op in EQUALITY:
        if (left in NUMERIC and right in NUMERIC) or left == right == 'string':
            return 'int'
    return ERROR


def unary_result(op: str, operand: str) -> str:
    """'-' conserva el tipo numérico; '!' da int (1 si el operando es 0)."""
    if operand in NUMERIC:
        return operand if op == '-' else 'int'
    return ERROR

# ==============================================================================
# 3. ANALIZADOR SEMÁNTICO
# ==============================================================================

class SemanticAnalyzer:
    """
    Recorre el AST con un método visit_<Tipo> por cada tipo de nodo
    (visit_Funcion, visit_Declaracion, visit_Asignacion, visit_OpBinaria...).
    Los métodos de sentencias no retornan nada; los de expresiones retornan
    el tipo calculado: 'int', 'float', 'string', 'void' o ERROR.

    Tipos de nodo que produce el parser de la Fase 2:
      Programa, Funcion, Parametros, Parametro, Declaracion, Variable, Bloque,
      If, While, For, Return, SentenciaExpresion, SentenciaVacia, Asignacion,
      OpBinaria, OpUnaria, Llamada, Identificador, Entero, Flotante, Cadena.

    Si falta un método visit_..., el programa se detiene indicando cuál.
    """

    def __init__(self):
        self.table = SymbolTable()
        self.errors: List[SemanticError] = []
        self.current_function: Optional[Symbol] = None   # para validar 'return'
        self.block_count = 0                              # para nombrar los ámbitos
        self.warnings: List[SemanticError] = []           # extra: no detienen la compilación
        self.used = set()                                 # símbolos usados (para advertencias)
        # Función predefinida: imprimir(...) acepta cualquier cosa y es void.
        self.table.declare(Symbol('imprimir', 'funcion', 'void', '-', 0, variadic=True))

    def error(self, message: str, node: ASTNode):
        self.errors.append(SemanticError(message, node.line, node.column))

    def warning(self, message: str, line: int, column: int = 0):
        self.warnings.append(SemanticError(message, line, column))

    def analyze(self, ast: ASTNode) -> Tuple[SymbolTable, List[SemanticError]]:
        self.visit(ast)
        self.check_unused()
        return self.table, self.errors

    def check_unused(self):
        """Extra: advertencia por variables y parámetros declarados que nunca se usan."""
        for s in self.table.all_symbols:
            if s.category != 'funcion' and id(s) not in self.used:
                kind = "El parámetro" if s.category == 'parametro' else "La variable"
                self.warning(f"{kind} '{s.name}' se declara pero nunca se usa", s.line)

    def visit(self, node: ASTNode):
        method = getattr(self, f"visit_{node.kind}", None)
        if method is None:
            raise NotImplementedError(f"TODO: visit_{node.kind}")
        result = method(node)
        if result is not None:
            node.type = result          # AST decorado: la Fase 4 usa node.type
        return result

    def visit_children(self, node: ASTNode):
        for child in node.children:
            self.visit(child)

    def visit_Programa(self, node: ASTNode):
        self.visit_children(node)

    # ---------- Literales ----------
    def visit_Entero(self, node):
        return 'int'

    def visit_Flotante(self, node):
        return 'float'

    def visit_Cadena(self, node):
        return 'string'

    # ---------- EJEMPLO RESUELTO ----------
    def check_condition(self, cond: ASTNode, keyword: str):
        """Verifica que la condición de if/while/for sea numérica."""
        expr = cond.children[0]
        t = self.visit(expr)
        if t not in NUMERIC and t != ERROR:    # ERROR: ya se reportó, no repetir
            self.error(f"La condición del '{keyword}' debe ser numérica, se encontró '{t}'", expr)

    def visit_If(self, node: ASTNode):
        """If -> [Condicion, Entonces, SiNo?]"""
        self.check_condition(node.children[0], 'if')
        for branch in node.children[1:]:          # Entonces y SiNo
            self.visit(branch.children[0])

    # ---------- ámbitos ----------
    def new_scope_name(self, kind: str) -> str:
        """Nombre legible del ámbito: main, main>bloque1, global>for2..."""
        self.block_count += 1
        return f"{self.table.current_scope}>{kind}{self.block_count}"

    def declare(self, symbol: Symbol, node: ASTNode):
        previous = self.table.declare(symbol)
        if previous is not None:
            where = f" (línea {previous.line})" if previous.line else " (es predefinida)"
            self.error(f"'{symbol.name}' ya fue declarado en el ámbito '{symbol.scope}'{where}", node)

    # ---------- funciones ----------
    def visit_Funcion(self, node: ASTNode):
        """Funcion: value = 'tipo nombre'  ->  [Parametros, Bloque]"""
        ret_type, name = node.value.split()
        params_node, body = node.children
        params = [p.value.split() for p in params_node.children]       # [(tipo, nombre)]

        if name == 'main' and params:
            self.error("La función 'main' no debe recibir parámetros", node)
        # Se registra ANTES de visitar el cuerpo para permitir la recursión.
        symbol = Symbol(name, 'funcion', ret_type, self.table.current_scope, node.line,
                        tuple(t for t, _ in params))
        self.declare(symbol, node)

        previous_function = self.current_function
        self.current_function = symbol
        self.table.open_scope(name)
        for p, (ptype, pname) in zip(params_node.children, params):
            if ptype == 'void':
                self.error(f"El parámetro '{pname}' no puede ser de tipo 'void'", p)
            self.declare(Symbol(pname, 'parametro', ptype, name, p.line), p)
        # El cuerpo comparte el ámbito de los parámetros (como en C):
        # declarar una variable con el mismo nombre que un parámetro es redeclaración.
        for stmt in body.children:
            self.visit(stmt)
        self.table.close_scope()
        self.current_function = previous_function

    # ---------- sentencias ----------
    def visit_Declaracion(self, node: ASTNode):
        """Declaracion: value = tipo  ->  [Variable, ...]   Variable -> [valor inicial?]"""
        var_type = node.value
        for var in node.children:
            if var_type == 'void':
                self.error(f"La variable '{var.value}' no puede ser de tipo 'void'", var)
            if var.children:
                # Primero el valor: en  int x = x;  la x de la derecha es la de afuera.
                value = self.visit(var.children[0])
                if value != ERROR and var_type != 'void' and not assignable(var_type, value):
                    self.error(f"No se puede inicializar '{var.value}' ({var_type}) "
                               f"con un valor de tipo '{value}'", var.children[0])
            self.declare(Symbol(var.value, 'variable', var_type,
                                self.table.current_scope, var.line), var)

    def visit_Bloque(self, node: ASTNode):
        self.table.open_scope(self.new_scope_name('bloque'))
        self.visit_children(node)
        self.table.close_scope()

    def visit_While(self, node: ASTNode):
        """While -> [Condicion, cuerpo]"""
        self.check_condition(node.children[0], 'while')
        self.visit(node.children[1])

    def visit_For(self, node: ASTNode):
        """For -> [Inicio?, Condicion?, Paso?, cuerpo]. Abre un ámbito para la variable del Inicio."""
        self.table.open_scope(self.new_scope_name('for'))
        for part in node.children[:-1]:
            if part.kind == 'Condicion':
                self.check_condition(part, 'for')
            else:                                         # Inicio o Paso
                self.visit(part.children[0])
        self.visit(node.children[-1])
        self.table.close_scope()

    def visit_Return(self, node: ASTNode):
        func = self.current_function
        if func is None:
            self.error("'return' fuera de una función", node)
            for child in node.children:
                self.visit(child)
            return
        if not node.children:
            if func.type != 'void':
                self.error(f"La función '{func.name}' debe retornar un valor de tipo '{func.type}'", node)
            return
        value = self.visit(node.children[0])
        if func.type == 'void':
            self.error(f"La función '{func.name}' es void y no puede retornar un valor", node)
        elif value != ERROR and not assignable(func.type, value):
            self.error(f"La función '{func.name}' debe retornar '{func.type}' "
                       f"pero se retorna '{value}'", node.children[0])

    def visit_SentenciaExpresion(self, node: ASTNode):
        expr = node.children[0]
        if expr.kind == 'Llamada':
            expr.type = self.visit_Llamada(expr, as_statement=True)   # aquí void sí es válido
        else:
            self.visit(expr)

    def visit_SentenciaVacia(self, node: ASTNode):
        pass

    # ---------- expresiones (retornan el tipo) ----------
    def visit_Identificador(self, node: ASTNode) -> str:
        symbol = self.table.lookup(node.value)
        if symbol is None:
            self.error(f"La variable '{node.value}' no está declarada", node)
            return ERROR
        if symbol.category == 'funcion':
            self.error(f"'{node.value}' es una función y se usa como variable", node)
            return ERROR
        self.used.add(id(symbol))
        return symbol.type

    def visit_Asignacion(self, node: ASTNode) -> str:
        """Asignacion: value = nombre -> [expresion]. Sus tres preguntas, en orden:
        1) ¿existe la variable?  2) ¿qué tipo tiene el valor?  3) ¿cabe en la variable?"""
        symbol = self.table.lookup(node.value)
        value = self.visit(node.children[0])
        if symbol is None:
            self.error(f"La variable '{node.value}' no está declarada", node)
            return ERROR
        if symbol.category == 'funcion':
            self.error(f"No se puede asignar a '{node.value}' porque es una función", node)
            return ERROR
        self.used.add(id(symbol))
        if value != ERROR and not assignable(symbol.type, value):
            self.error(f"No se puede asignar un valor de tipo '{value}' a "
                       f"'{node.value}' ({symbol.type})", node)
            return ERROR
        return symbol.type

    def visit_OpBinaria(self, node: ASTNode) -> str:
        left = self.visit(node.children[0])           # primero los hijos...
        right = self.visit(node.children[1])
        if ERROR in (left, right):
            return ERROR                              # ya se reportó: no repetir
        result = binary_result(node.value, left, right)
        if result == ERROR:
            self.error(f"No se puede aplicar '{node.value}' a '{left}' y '{right}'", node)
        return result                                 # ...después el padre

    def visit_OpUnaria(self, node: ASTNode) -> str:
        operand = self.visit(node.children[0])
        if operand == ERROR:
            return ERROR
        result = unary_result(node.value, operand)
        if result == ERROR:
            self.error(f"No se puede aplicar '{node.value}' a '{operand}'", node)
        return result

    def visit_Llamada(self, node: ASTNode, as_statement: bool = False) -> str:
        arg_types = [self.visit(arg) for arg in node.children]
        symbol = self.table.lookup(node.value)
        if symbol is None:
            self.error(f"La función '{node.value}' no está declarada", node)
            return ERROR
        if symbol.category != 'funcion':
            self.error(f"'{node.value}' no es una función", node)
            return ERROR

        ok = True
        if symbol.variadic:
            for arg, t in zip(node.children, arg_types):
                if t == 'void':
                    self.error(f"No se puede pasar un valor 'void' a '{node.value}'", arg)
                    ok = False
        elif len(arg_types) != len(symbol.params):
            self.error(f"La función '{node.value}' espera {len(symbol.params)} argumento(s) "
                       f"pero recibió {len(arg_types)}", node)
            ok = False
        else:
            for i, (arg, t, p) in enumerate(zip(node.children, arg_types, symbol.params), 1):
                if t != ERROR and not assignable(p, t):
                    self.error(f"Argumento {i} de '{node.value}': se esperaba '{p}' "
                               f"pero se encontró '{t}'", arg)
                    ok = False

        if symbol.type == 'void' and not as_statement:
            self.error(f"La función '{node.value}' es void y no retorna un valor "
                       f"que se pueda usar en una expresión", node)
            return ERROR
        return symbol.type if ok or symbol.type == 'void' else ERROR

def format_table(table: SymbolTable) -> str:
    headers = ("Nombre", "Categoría", "Tipo", "Ámbito", "Línea")
    rows = [(s.name, s.category, s.type_label(), s.scope, str(s.line)) for s in table.all_symbols]
    widths = [max([len(h)] + [len(r[i]) for r in rows]) for i, h in enumerate(headers)]
    widths = [max(w, 6) for w in widths]
    fmt = lambda r: " | ".join(c.ljust(w) for c, w in zip(r, widths)).rstrip()
    sep = "-+-".join("-" * w for w in widths)
    return "\n".join([fmt(headers), sep] + [fmt(r) for r in rows])
