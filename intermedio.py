"""
MÓDULO: intermedio.py
PROYECTO FINAL: COMPILADORES - FASE 4 (PARTE A)
(Plantilla)

Generador de Código Intermedio: recorre el AST decorado por la Fase 3 (cada
expresión tiene el atributo .type) y produce Código de Tres Direcciones,
representado internamente como una lista de Cuádruplos (op, arg1, arg2, result).
"""

import re
from typing import Dict, List, NamedTuple, Optional

from sintactico import ASTNode

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class Quad(NamedTuple):
    """Cuádruplo: una instrucción de código de tres direcciones."""
    op: str
    arg1: Optional[str] = None
    arg2: Optional[str] = None
    result: Optional[str] = None

    def __str__(self) -> str:
        op, a1, a2, r = self
        if op == '=':
            return f"{r} = {a1}"
        if op in BINARY_OPS:
            return f"{r} = {a1} {op} {a2}"
        if op == 'neg':
            return f"{r} = -{a1}"
        if op == 'itof':
            return f"{r} = (float) {a1}"
        if op == 'label':
            return f"{r}:"
        if op == 'goto':
            return f"goto {r}"
        if op == 'if_false':
            return f"if_false {a1} goto {r}"
        if op == 'param':
            return f"param {a1}"
        if op == 'call':
            return f"{r} = call {a1}, {a2}" if r else f"call {a1}, {a2}"
        if op == 'return':
            return f"return {a1}" if a1 is not None else "return"
        if op == 'func':
            return f"func {a1}({a2 or ''}):"
        return op                                   # end_func, halt


BINARY_OPS = {'+', '-', '*', '/', '<', '>', '<=', '>=', '==', '!='}
ARITHMETIC_OPS = {'+', '-', '*', '/'}
DEFAULTS = {'int': '0', 'float': '0.0', 'string': '""'}

# ==============================================================================
# 2. GENERADOR
# ==============================================================================

class IntermediateCodeGenerator:

    def __init__(self):
        self.code: List[Quad] = []
        self.temp_count = 0
        self.label_count = 0
        self.scopes: List[Dict[str, str]] = [{}]       # nombre fuente -> nombre en el código
        self.rename_count: Dict[str, int] = {}
        self.global_names = set()
        self.functions: Dict[str, ASTNode] = {}
        self.current_return_type: Optional[str] = None
        # Tipo de cada variable y temporal, por función ('' = código global).
        # La generación de MIPS lo necesita para elegir instrucciones de enteros o de float.
        self.current_function = ''
        self.types: Dict[str, Dict[str, str]] = {'': {}}
        self.return_types: Dict[str, str] = {}

    # ---------- utilidades ----------
    def emit(self, op, arg1=None, arg2=None, result=None):
        self.code.append(Quad(op, arg1, arg2, result))

    def new_temp(self, type_: str) -> str:
        self.temp_count += 1
        name = f"t{self.temp_count}"
        self.types[self.current_function][name] = type_
        return name

    def new_label(self) -> str:
        self.label_count += 1
        return f"L{self.label_count}"

    def declare(self, name: str, type_: str) -> str:
        """Da a cada variable un nombre único cuando oculta a otra (limite -> limite.1)."""
        visible = any(name in s for s in self.scopes) or \
            (len(self.scopes) > 1 and name in self.global_names)
        if visible:
            self.rename_count[name] = self.rename_count.get(name, 0) + 1
            ir_name = f"{name}.{self.rename_count[name]}"
        elif re.fullmatch(r't\d+', name):
            ir_name = f"{name}_v"      # no confundir la variable 't1' con el temporal t1
        else:
            ir_name = name
        self.scopes[-1][name] = ir_name
        self.types[self.current_function][ir_name] = type_
        return ir_name

    def resolve(self, name: str) -> str:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return name

    def convert(self, operand: str, from_type: str, to_type: str) -> str:
        """Inserta la conversión implícita int -> float que validó la Fase 3."""
        if from_type == 'int' and to_type == 'float':
            t = self.new_temp('float')
            self.emit('itof', operand, None, t)
            return t
        return operand

    # ---------- programa ----------
    def generate(self, ast: ASTNode) -> List[Quad]:
        """
        Estructura del código generado:
          1. Código global (variables globales y sentencias fuera de funciones)
          2. call main, 0  (si existe main)  y  halt
          3. Cada función: func nombre(params): ... end_func
        """
        functions = [n for n in ast.children if n.kind == 'Funcion']
        for n in ast.children:
            if n.kind == 'Declaracion':
                self.global_names.update(v.value for v in n.children)
        for f in functions:
            self.functions[f.value.split()[1]] = f

        for n in ast.children:
            if n.kind != 'Funcion':
                self.statement(n)
        if 'main' in self.functions:
            self.emit('call', 'main', '0')
        self.emit('halt')
        for f in functions:
            self.function(f)
        self.code = peephole(self.code)
        return self.code

    def function(self, node: ASTNode):
        ret_type, name = node.value.split()
        params_node, body = node.children
        self.scopes.append({})
        self.current_function = name
        self.types[name] = {}
        self.return_types[name] = ret_type
        self.current_return_type = ret_type
        params = []
        for p in params_node.children:
            ptype, pname = p.value.split()
            params.append(self.declare(pname, ptype))
        self.emit('func', name, ", ".join(params))
        for stmt in body.children:            # el cuerpo comparte el ámbito de los parámetros
            self.statement(stmt)
        self.emit('end_func')
        self.scopes.pop()
        self.current_function = ''
        self.current_return_type = None

    # ---------- sentencias ----------
    def statement(self, node: ASTNode):
        method = getattr(self, f"stmt_{node.kind}", None)
        if method is None:
            raise NotImplementedError(f"TODO: stmt_{node.kind}")
        method(node)

    def stmt_Declaracion(self, node: ASTNode):
        var_type = node.value
        for var in node.children:
            if var.children:
                init = var.children[0]
                value = self.convert(self.expr(init), init.type, var_type)
            else:
                value = DEFAULTS[var_type]
            # Se declara DESPUÉS de evaluar el valor inicial (igual que en la Fase 3).
            self.emit('=', value, None, self.declare(var.value, var_type))

    def stmt_SentenciaExpresion(self, node: ASTNode):
        expr = node.children[0]
        if expr.kind == 'Llamada':
            self.call(expr, want_result=False)
        else:
            self.expr(expr)

    def stmt_SentenciaVacia(self, node: ASTNode):
        pass

    def stmt_Bloque(self, node: ASTNode):
        self.scopes.append({})
        for stmt in node.children:
            self.statement(stmt)
        self.scopes.pop()

    def stmt_If(self, node: ASTNode):
        #   if_false cond goto L_sino
        #   <entonces>
        #   goto L_fin            (solo si hay else)
        # L_sino:
        #   <sino>
        # L_fin:
        cond = self.expr(node.children[0].children[0])
        else_label = self.new_label()
        self.emit('if_false', cond, None, else_label)
        self.statement(node.children[1].children[0])
        if len(node.children) == 3:
            end_label = self.new_label()
            self.emit('goto', None, None, end_label)
            self.emit('label', None, None, else_label)
            self.statement(node.children[2].children[0])
            self.emit('label', None, None, end_label)
        else:
            self.emit('label', None, None, else_label)

    # ---------- EJEMPLO RESUELTO ----------
    def stmt_While(self, node: ASTNode):
        start, end = self.new_label(), self.new_label()
        self.emit('label', None, None, start)
        cond = self.expr(node.children[0].children[0])
        self.emit('if_false', cond, None, end)
        self.statement(node.children[1])
        self.emit('goto', None, None, start)
        self.emit('label', None, None, end)

    def stmt_For(self, node: ASTNode):
        #   <inicio>
        # L_inicio:
        #   if_false cond goto L_fin     (si no hay condición, el ciclo es infinito)
        #   <cuerpo>
        #   <paso>
        #   goto L_inicio
        # L_fin:
        parts = {p.kind: p.children[0] for p in node.children[:-1]}
        self.scopes.append({})                      # la variable del Inicio vive solo en el for
        if 'Inicio' in parts:
            init = parts['Inicio']
            if init.kind == 'Declaracion':
                self.statement(init)
            else:
                self.expr(init)
        start, end = self.new_label(), self.new_label()
        self.emit('label', None, None, start)
        if 'Condicion' in parts:
            cond = self.expr(parts['Condicion'])
            self.emit('if_false', cond, None, end)
        self.statement(node.children[-1])
        if 'Paso' in parts:
            self.expr(parts['Paso'])
        self.emit('goto', None, None, start)
        self.emit('label', None, None, end)
        self.scopes.pop()

    def stmt_Return(self, node: ASTNode):
        if node.children:
            value_node = node.children[0]
            value = self.convert(self.expr(value_node), value_node.type, self.current_return_type)
            self.emit('return', value)
        else:
            self.emit('return')

    # ---------- expresiones: retornan el operando que tiene el resultado ----------
    def expr(self, node: ASTNode) -> str:
        kind = node.kind
        if kind in ('Entero', 'Flotante', 'Cadena'):
            return node.value                       # el literal tal cual: 5, 2.5, "hola"
        if kind == 'Identificador':
            return self.resolve(node.value)
        if kind == 'Asignacion':
            value_node = node.children[0]
            value = self.convert(self.expr(value_node), value_node.type, node.type)
            target = self.resolve(node.value)
            self.emit('=', value, None, target)
            return target                           # a = b = 3  usa el valor de b
        if kind == 'OpUnaria':
            operand_node = node.children[0]
            operand = self.expr(operand_node)
            t = self.new_temp(node.type)
            if node.value == '-':
                self.emit('neg', operand, None, t)
            else:                                   # !x  equivale a  x == 0
                zero = '0.0' if operand_node.type == 'float' else '0'
                self.emit('==', operand, zero, t)
            return t
        if kind == 'OpBinaria':
            left_node, right_node = node.children
            left, right = self.expr(left_node), self.expr(right_node)
            # Si un lado es float, el otro se convierte (también en comparaciones).
            if 'float' in (left_node.type, right_node.type):
                left = self.convert(left, left_node.type, 'float')
                right = self.convert(right, right_node.type, 'float')
            folded = fold_constants(node.value, left, right)
            if folded is not None:
                return folded                       # extra: plegado de constantes
            t = self.new_temp(node.type)
            self.emit(node.value, left, right, t)
            return t
        if kind == 'Llamada':
            return self.call(node, want_result=True)
        raise NotImplementedError(f"TODO: expr de {kind}")

    def call(self, node: ASTNode, want_result: bool) -> Optional[str]:
        name = node.value
        if name in self.functions:
            param_types = [p.value.split()[0] for p in self.functions[name].children[0].children]
        else:                                       # imprimir(...): sin conversiones
            param_types = [arg.type for arg in node.children]
        # Primero se evalúan TODOS los argumentos: si un argumento contiene otra
        # llamada, sus 'param' no se mezclan con los de esta.
        args = [self.convert(self.expr(arg), arg.type, ptype)
                for arg, ptype in zip(node.children, param_types)]
        for a in args:
            self.emit('param', a)
        result = None
        if want_result and node.type != 'void':
            result = self.new_temp(node.type)
        self.emit('call', name, str(len(args)), result)
        return result


# ==============================================================================
# 3. EXTRAS: PLEGADO DE CONSTANTES Y OPTIMIZACIÓN DE MIRILLA
# ==============================================================================

INT_LITERAL = re.compile(r'\d+')


def fold_constants(op: str, left: str, right: str) -> Optional[str]:
    """Si ambos operandos son constantes enteras, calcula el resultado en tiempo
    de compilación:  2 * 3  ->  6.  No se pliega una división entre cero (debe
    fallar al ejecutarse) ni un resultado negativo (los literales del código
    intermedio no llevan signo)."""
    if not (INT_LITERAL.fullmatch(left) and INT_LITERAL.fullmatch(right)):
        return None
    a, b = int(left), int(right)
    if op == '/' and b == 0:
        return None
    result = {'+': a + b, '-': a - b, '*': a * b, '/': a // b if b else 0,
              '<': a < b, '>': a > b, '<=': a <= b, '>=': a >= b,
              '==': a == b, '!=': a != b}[op]
    result = int(result)
    if result < 0 or result >= 2 ** 31:
        return None
    return str(result)


def peephole(code: List[Quad]) -> List[Quad]:
    """Optimización de mirilla: mira pares de instrucciones vecinas.
      1)  t5 = a + b      ->   x = a + b       (el temporal solo servía para copiarlo)
          x = t5
      2)  goto L3         ->   L3:             (salto a la instrucción siguiente)
          L3:
    """
    uses: Dict[str, int] = {}
    for q in code:
        for arg in (q.arg1, q.arg2):
            if arg:
                uses[arg] = uses.get(arg, 0) + 1
    result: List[Quad] = []
    for q in code:
        prev = result[-1] if result else None
        if (prev and q.op == '=' and prev.result == q.arg1 and uses.get(q.arg1) == 1
                and re.fullmatch(r't\d+', q.arg1) and prev.op in BINARY_OPS | {'neg'}):
            result[-1] = Quad(prev.op, prev.arg1, prev.arg2, q.result)
            continue
        if prev and prev.op == 'goto' and q.op == 'label' and prev.result == q.result:
            result.pop()
        result.append(q)
    return result


def format_code(code: List[Quad]) -> str:
    """Código de tres direcciones numerado; el cuerpo de las funciones va con sangría."""
    lines, inside = [], False
    for i, q in enumerate(code):
        if q.op == 'func':
            inside = True
        indent = "" if q.op in ('func', 'end_func', 'label') or not inside else "    "
        lines.append(f"{i:>4}: {indent}{q}")
        if q.op == 'end_func':
            inside = False
    return "\n".join(lines)


def format_quads(code: List[Quad]) -> str:
    """Tabla de cuádruplos: # | op | arg1 | arg2 | resultado."""
    rows = [(str(i), q.op, q.arg1 or "", q.arg2 or "", q.result or "") for i, q in enumerate(code)]
    headers = ("#", "op", "arg1", "arg2", "resultado")
    widths = [max([len(h)] + [len(r[c]) for r in rows]) for c, h in enumerate(headers)]
    fmt = lambda r: " | ".join(v.ljust(w) for v, w in zip(r, widths)).rstrip()
    return "\n".join([fmt(headers), "-+-".join("-" * w for w in widths)] + [fmt(r) for r in rows])
