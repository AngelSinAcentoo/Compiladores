# Proyecto Final - Lexer, parser LL y generacion de codigo intermedio
#Angel Emiliano Escobar Hernández
# Compiladores Grupo 06

import argparse
import sys
from pathlib import Path

from lexer.lexer import ErrorLexico, tokenizar
from optimizador.optimizador import optimizar
from parser_code_gen.parser_code_gen import ErrorSintactico, Parser, formatear


def main():
    argumentos = argparse.ArgumentParser(description="Proyecto Final de Compiladores: codigo de tres direcciones")
    argumentos.add_argument("entrada", nargs="?", help="cadena a compilar, por ejemplo \"x = a + b * c;\"")
    argumentos.add_argument("-f", "--archivo", help="lee la entrada desde un archivo en lugar de la cadena")
    argumentos.add_argument("-t", "--traza", action="store_true", help="muestra las producciones, los match y los emit en orden")
    args = argumentos.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # sin esto windows truena con → y ε al redirigir la salida
    if args.archivo:
        try:
            codigo_fuente = Path(args.archivo).read_text(encoding="utf-8")
        except OSError as e:
            print("No se pudo abrir el archivo {}: {}".format(args.archivo, e), file=sys.stderr)
            return 2
    elif args.entrada is not None:
        codigo_fuente = args.entrada
    else:
        argumentos.error("falta la cadena de entrada o el archivo con -f")
    print("Entrada: {}".format(codigo_fuente.strip()))
    # fase 1: lexer
    try:
        tokens = tokenizar(codigo_fuente)
    except ErrorLexico as e:
        print(e)
        print("No se genero codigo intermedio")
        return 1
    print("Tokens: {}\n".format(tokens))
    # fase 2: parser LL, las acciones semanticas generan el codigo mientras se analiza
    parser = Parser(tokens, args.traza)
    try:
        codigo = parser.analizar()
    except ErrorSintactico as e:
        print(e)
        print("No se genero codigo intermedio")
        return 1
    tabla_simbolos = parser.tabla_simbolos
    # fase 3: optimizacion sobre el codigo ya generado
    optimizado = optimizar(codigo, tabla_simbolos.temporales())
    if args.traza:
        print()
    print("Codigo de tres direcciones:")
    for instruccion in codigo:
        print(formatear(instruccion))
    print("\nTabla de simbolos:")
    tabla_simbolos.imprimir()
    entradas = tabla_simbolos.entradas()
    if entradas:
        print("Variables de entrada (se leen sin asignarse antes): {}".format(", ".join(entradas)))
    print("\nCodigo optimizado:")
    for instruccion in optimizado:
        print(formatear(instruccion))
    return 0


if __name__ == "__main__":
    sys.exit(main())  # 0 si todo salio bien, 1 si hubo error lexico o sintactico, 2 si no se pudo leer el archivo
