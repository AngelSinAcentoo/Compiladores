# Proyecto Final - Pruebas con los ejemplos del enunciado
#Angel Emiliano Escobar Hernández
# Compiladores Grupo 06

from lexer.lexer import ErrorLexico, tokenizar
from optimizador.optimizador import optimizar
from parser_code_gen.parser_code_gen import ErrorSintactico, Parser, formatear


def compilar(entrada):
    # mismas fases que main.py pero sin imprimir nada
    parser = Parser(tokenizar(entrada))
    codigo = parser.analizar()
    return codigo, optimizar(codigo, parser.tabla_simbolos.temporales())


# entrada -> codigo de tres direcciones esperado, codigo optimizado esperado
VALIDOS = {
    "x = a;": (["x = a"], ["x = a"]),
    "x = a + b;": (["t1 = a + b", "x = t1"], ["x = a + b"]),
    "x = a + b * c;": (["t1 = b * c", "t2 = a + t1", "x = t2"], ["t1 = b * c", "x = a + t1"]),
    "x = (a + b) * c;": (["t1 = a + b", "t2 = t1 * c", "x = t2"], ["t1 = a + b", "x = t1 * c"]),
    "x = (a + b) * (b + a);": (["t1 = a + b", "t2 = b + a", "t3 = t1 * t2", "x = t3"], ["t1 = a + b", "x = t1 * t1"]),
    "x = t1 + a * b;": (["t2 = a * b", "t3 = t1 + t2", "x = t3"], ["t2 = a * b", "x = t1 + t2"]),
    "x = a + b; a = c; y = a + b;": (["t1 = a + b", "x = t1", "a = c", "t2 = a + b", "y = t2"], ["x = a + b", "a = c", "y = a + b"]),
}
INVALIDOS = ["x = a + * b;", "x = (a + b;", "x = ((a + b) *", "x = a + 2;", "x = a @ b;"]

for entrada, (esperado, esperado_opt) in VALIDOS.items():
    codigo, optimizado = compilar(entrada)
    assert [formatear(i) for i in codigo] == esperado, (entrada, codigo)
    assert [formatear(i) for i in optimizado] == esperado_opt, (entrada, optimizado)
for entrada in INVALIDOS:
    try:
        compilar(entrada)
    except (ErrorLexico, ErrorSintactico) as e:
        print("{:<18} -> {}".format(entrada, e))
    else:
        raise AssertionError("debio fallar: " + entrada)
print("Todas las pruebas pasaron")
