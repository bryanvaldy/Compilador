"""
MÓDULO: lexer.py
PROYECTO FINAL: COMPILADORES - FASE 1
"""

import re
from typing import List, Tuple, NamedTuple

# ==============================================================================
# 1. ESTRUCTURAS DE DATOS
# ==============================================================================

class Token(NamedTuple):
    """Estructura para representar un Token detectado."""
    type: str
    value: str
    line: int
    column: int

class LexicalError(NamedTuple):
    """Estructura para representar un error léxico detectado."""
    message: str
    char: str
    line: int
    column: int

# ==============================================================================
# 2. CLASE PRINCIPAL DEL ANALIZADOR LÉXICO
# ==============================================================================

class Lexer:
    """
    Analizador Léxico (Scanner).
    Transforma una cadena de código fuente en una lista de Tokens y Errores Léxicos.
    """

    # Patrones en orden de prioridad: el primero que coincide gana.
    # Formato: ('NOMBRE_DEL_TOKEN', r'expresion_regular')
    TOKEN_SPECIFICATION = [
        # --- ELEMENTOS A IGNORAR / ESPACIOS ---
        ('NEWLINE',        r'\n'),
        ('SKIP',           r'[ \t\r]+'),

        # --- COMENTARIOS ---
        ('COMMENT_SINGLE', r'//[^\n]*'),
        ('COMMENT_MULTI',  r'/\*[\s\S]*?\*/'),
        ('UNTERMINATED_COMMENT', r'/\*[\s\S]*'),        # /* sin */ hasta el final

        # --- ERRORES EN NÚMEROS (antes que los números válidos) ---
        # 3.14.15   1.5e3   12abc   5.
        ('MALFORMED_NUMBER', r'\d+\.\d+(?:\.[\w.]*|[A-Za-z_][\w.]*)|\d+(?:[A-Za-z_][\w.]*|\.(?!\d))'),

        # --- LITERALES ---
        ('FLOAT_LITERAL',  r'\d+\.\d+'),
        ('INT_LITERAL',    r'\d+'),
        ('STRING_LITERAL', r'"(?:\\.|[^"\\\n])*"'),       # admite escapes: \n \t \" \\

        # --- PALABRAS RESERVADAS E IDENTIFICADORES ---
        ('KEYWORD',        r'\b(?:int|float|string|void|if|else|while|for|return)\b'),
        ('ID',             r'[A-Za-z_]\w*'),

        # --- OPERADORES (los de dos caracteres primero) ---
        ('OP_REL',         r'==|!=|<=|>=|<|>'),
        ('OP_ASSIGN',      r'='),
        ('OP_NOT',         r'!'),
        ('OP_SUM',         r'\+'),
        ('OP_SUB',         r'-'),
        ('OP_MUL',         r'\*'),
        ('OP_DIV',         r'/'),

        # --- DELIMITADORES ---
        ('DELIM_LPAREN',   r'\('),
        ('DELIM_RPAREN',   r'\)'),
        ('DELIM_LBRACE',   r'\{'),
        ('DELIM_RBRACE',   r'\}'),
        ('DELIM_SEMICOLON',r';'),
        ('DELIM_COMMA',    r','),

        # --- CAPTURA DE ERRORES ---
        ('UNTERMINATED_STRING', r'"(?:\\.|[^"\\\n])*'),  # comilla que no se cierra en la línea

        # Comodín para capturar cualquier otro carácter no reconocido (Error Léxico)
        ('MISMATCH',       r'.'),
    ]

    # Mapeo de palabras reservadas a su tipo de Token exacto
    KEYWORD_MAP = {
        'int': 'PR_INT',
        'float': 'PR_FLOAT',
        'string': 'PR_STRING',
        'void': 'PR_VOID',
        'if': 'PR_IF',
        'else': 'PR_ELSE',
        'while': 'PR_WHILE',
        'for': 'PR_FOR',
        'return': 'PR_RETURN',
    }

    def __init__(self, code: str):
        self.code = code
        # Compila la expresión regular combinando todos los grupos etiquetados
        tok_regex = '|'.join(f'(?P<{pair[0]}>{pair[1]})' for pair in self.TOKEN_SPECIFICATION)
        self.regex = re.compile(tok_regex)

    def tokenize(self) -> Tuple[List[Token], List[LexicalError]]:
        """
        Procesa el código fuente completo y retorna una tupla con:
        - Lista de Tokens válidos
        - Lista de Errores Léxicos encontrados
        """
        tokens: List[Token] = []
        errors: List[LexicalError] = []

        line_num = 1
        line_start = 0

        for mo in self.regex.finditer(self.code):
            kind = mo.lastgroup
            value = mo.group()
            position = mo.start()
            col_num = position - line_start + 1

            if kind == 'NEWLINE':
                line_start = mo.end()
                line_num += 1
                continue

            elif kind == 'SKIP':
                continue

            elif kind == 'COMMENT_SINGLE':
                continue

            # Los comentarios multilínea pueden contener saltos de línea:
            # hay que contarlos para que las líneas y columnas siguientes sean correctas.
            elif kind in ('COMMENT_MULTI', 'UNTERMINATED_COMMENT'):
                if kind == 'UNTERMINATED_COMMENT':
                    errors.append(LexicalError("Comentario de bloque sin cerrar", '/*', line_num, col_num))
                newlines = value.count('\n')
                if newlines:
                    line_num += newlines
                    line_start = position + value.rindex('\n') + 1
                continue

            elif kind == 'KEYWORD':
                tokens.append(Token(self.KEYWORD_MAP[value], value, line_num, col_num))

            # Errores léxicos: se registran y se sigue analizando el resto del código.
            elif kind == 'MALFORMED_NUMBER':
                errors.append(LexicalError(f"Número mal formado '{value}'", value, line_num, col_num))

            elif kind == 'UNTERMINATED_STRING':
                errors.append(LexicalError("Cadena sin cerrar", value, line_num, col_num))

            elif kind == 'MISMATCH':
                errors.append(LexicalError(f"Carácter no reconocido '{value}'", value, line_num, col_num))

            # Tokens válidos: ID, literales, operadores y delimitadores.
            # (STRING_LITERAL conserva las comillas: así lo esperan el parser y mips.py)
            else:
                tokens.append(Token(kind, value, line_num, col_num))

        return tokens, errors