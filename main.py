"""
MÓDULO: main.py
PROYECTO FINAL: COMPILADORES - Punto de entrada

    léxico -> sintáctico -> semántico -> código intermedio -> MIPS

Uso:
    python main.py archivo.txt                 compila y genera archivo.asm
    python main.py archivo.txt --tokens        muestra los tokens
    python main.py archivo.txt --ast           muestra el AST, el AST decorado y la tabla de símbolos
    python main.py archivo.txt --cuadruplos    muestra también la tabla de cuádruplos
    python main.py archivo.txt --asm           muestra el ensamblador MIPS generado
    python main.py archivo.txt --todo          muestra todo lo anterior

Si una fase encuentra errores, se reportan todos y el compilador se detiene ahí.
Código de salida: 0 si compiló, 1 si hubo errores.
"""

import os
import sys

from lexer import Lexer
from sintactico import Parser
from semantico import SemanticAnalyzer, format_table
from intermedio import IntermediateCodeGenerator, format_code, format_quads
from mips import MipsGenerator

# Un programa con expresiones muy anidadas necesita más recursión que el límite
# por defecto de Python (1000).
sys.setrecursionlimit(20000)


def title(text: str):
    print(f"\n{'=' * 70}\n {text}\n{'=' * 70}")


def report(phase: str, errors) -> bool:
    """Imprime los errores de una fase ordenados por posición. Retorna True si hubo."""
    if not errors:
        return False
    title(f"ERRORES {phase} ({len(errors)})")
    for e in sorted(errors, key=lambda e: (e.line, e.column)):
        print(f"  [Línea {e.line}, Columna {e.column}] {e.message}")
    print("\nCompilación detenida.")
    return True


def pretty_typed(node, prefix: str = "", is_last: bool = True, is_root: bool = True) -> str:
    """Igual que ASTNode.pretty, pero agrega el tipo que la Fase 3 guardó en cada expresión."""
    label = node.kind if node.value is None else f"{node.kind}: {node.value}"
    if getattr(node, 'type', None):
        label += f"  <{node.type}>"
    if is_root:
        lines, child_prefix = [label], ""
    else:
        lines = [prefix + ("└── " if is_last else "├── ") + label]
        child_prefix = prefix + ("    " if is_last else "│   ")
    for i, child in enumerate(node.children):
        lines.append(pretty_typed(child, child_prefix, i == len(node.children) - 1, False))
    return "\n".join(lines)


def compile_file(path: str, flags: set) -> int:
    show = lambda f: f in flags or '--todo' in flags
    with open(path, encoding='utf-8') as fh:
        source = fh.read()

    # ---------- Fase 1: léxico ----------
    tokens, lex_errors = Lexer(source).tokenize()
    if show('--tokens'):
        title("TOKENS")
        for t in tokens:
            print(f"  {t.line:>3}:{t.column:<3} {t.type:<15} {t.value}")
    if report("LÉXICOS", lex_errors):
        return 1

    # ---------- Fase 2: sintáctico ----------
    ast, syntax_errors = Parser(tokens).parse()
    if report("SINTÁCTICOS", syntax_errors):
        return 1
    if show('--ast'):
        title("ÁRBOL DE SINTAXIS ABSTRACTA")
        print(ast.pretty())

    # ---------- Fase 3: semántico ----------
    analyzer = SemanticAnalyzer()
    table, semantic_errors = analyzer.analyze(ast)
    if show('--ast'):
        title("AST DECORADO (tipo de cada expresión)")
        print(pretty_typed(ast))
        title("TABLA DE SÍMBOLOS")
        print(format_table(table))
    if analyzer.warnings and not semantic_errors:
        title(f"ADVERTENCIAS ({len(analyzer.warnings)})")
        for w in sorted(analyzer.warnings, key=lambda w: (w.line, w.column)):
            print(f"  [Línea {w.line}] {w.message}")
    if report("SEMÁNTICOS", semantic_errors):
        return 1

    # ---------- Fase 4A: código intermedio ----------
    generator = IntermediateCodeGenerator()
    code = generator.generate(ast)
    title("CÓDIGO INTERMEDIO (TRES DIRECCIONES)")
    print(format_code(code))
    if show('--cuadruplos'):
        title("CUÁDRUPLOS")
        print(format_quads(code))

    # ---------- Fase 4B: MIPS ----------
    try:
        asm = MipsGenerator(code, generator.types, generator.return_types).generate()
    except NotImplementedError as e:
        print(f"\nmips.py incompleto: {e}")
        return 1
    out = os.path.splitext(path)[0] + ".asm"
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(asm)
    if show('--asm'):
        title("ENSAMBLADOR MIPS")
        print(asm)
    title("RESULTADO")
    print(f"  Compilación exitosa. Ensamblador MIPS generado en: {out}")
    print(f"  Ejecutar con:  java -jar Mars4_5.jar nc {out}")
    return 0


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    flags = {a for a in sys.argv[1:] if a.startswith('--')}
    if len(args) != 1:
        print(__doc__)
        sys.exit(1)
    if not os.path.isfile(args[0]):
        print(f"No se encontró el archivo '{args[0]}'")
        sys.exit(1)
    try:
        sys.exit(compile_file(args[0], flags))
    except RecursionError:
        print("\n[ERROR] El programa está anidado demasiado profundo para analizarlo.")
    except UnicodeDecodeError:
        print(f"\n[ERROR] '{args[0]}' no es un archivo de texto UTF-8.")
    except Exception as e:                      # nunca terminar con un traceback
        print(f"\n[ERROR INTERNO DEL COMPILADOR] {type(e).__name__}: {e}")
    sys.exit(1)


if __name__ == "__main__":
    main()
