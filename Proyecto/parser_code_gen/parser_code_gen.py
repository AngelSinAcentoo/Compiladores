# Proyecto Final - Parser LL con generacion de codigo de tres direcciones
#Angel Emiliano Escobar Hernández
# Compiladores Grupo 06

from lexer.lexer import Token
from parser_code_gen.tabla_simbolos import TablaSimbolos

EPSILON = "ε"
FIN = "$"
# tipo de token que regresa el lexer -> terminal de la gramatica
TERMINALES = {
    "ID": "id",
    "PLUS": "+",
    "STAR": "*",
    "LPAREN": "(",
    "RPAREN": ")",
    "ASSIGN": "=",
    "SEMICOLON": ";",
    FIN: FIN,
}
# las reglas 1 a 8 son las de la gramatica base del enunciado, 9 a 11 agregan la asignacion y varias sentencias
PRODUCCIONES = {
    1: ("E", ["T", "E'"]),
    2: ("E'", ["+", "T", "E'"]),
    3: ("E'", [EPSILON]),
    4: ("T", ["F", "T'"]),
    5: ("T'", ["*", "F", "T'"]),
    6: ("T'", [EPSILON]),
    7: ("F", ["id"]),
    8: ("F", ["(", "E", ")"]),
    9: ("S", ["id", "=", "E", ";"]),
    10: ("P", ["S", "P"]),
    11: ("P", [EPSILON]),
}
# tabla LL: no terminal -> terminal que llega -> numero de la produccion
TABLA = {
    "P": {"id": 10, "$": 11},
    "S": {"id": 9},
    "E": {"id": 1, "(": 1},
    "E'": {"+": 2, ")": 3, ";": 3},
    "T": {"id": 4, "(": 4},
    "T'": {"*": 5, "+": 6, ")": 6, ";": 6},
    "F": {"id": 7, "(": 8},
}
# reglas que necesitan una accion antes del ultimo no terminal (la que le pasa el .inh) y en que posicion va
ACCION_MEDIO = {1: 1, 2: 2, 4: 1, 5: 2}


class ErrorSintactico(Exception):
    # se lanza si el terminal no coincide con el token o si la casilla de la tabla esta vacia
    def __init__(self, mensaje, token):
        texto = "Error sintactico en linea {}, columna {}: {}".format(token.linea, token.columna, mensaje)
        super().__init__(texto)


class Nodo:
    # cada simbolo que entra a la pila es un nodo, asi los no terminales guardan su place y su inh
    def __init__(self, simbolo):
        self.simbolo = simbolo
        self.inh = None
        self.place = None
        self.token = None  # solo lo usan los terminales, se llena en el match


class Accion:
    # accion semantica que espera en la pila hasta que se terminan de analizar los simbolos que tiene antes
    def __init__(self, regla, momento, padre, hijos):
        self.regla = regla
        self.momento = momento
        self.padre = padre
        self.hijos = hijos


def formatear(instruccion):
    destino, op1, operador, op2 = instruccion
    if operador is None:
        return "{} = {}".format(destino, op1)
    return "{} = {} {} {}".format(destino, op1, operador, op2)


class Parser:
    # recibe los tokens del lexer, el codigo se va generando mientras se analiza
    def __init__(self, tokens, traza=False):
        self.tokens = list(tokens)
        if self.tokens:
            ultimo = self.tokens[-1]
            self.tokens.append(Token(FIN, "fin de entrada", ultimo.linea, ultimo.columna + len(ultimo.lexema)))
        else:
            self.tokens.append(Token(FIN, "fin de entrada", 1, 1))
        self.traza = traza
        self.codigo = []
        self.tabla_simbolos = TablaSimbolos()
        self.contador_temp = 0
        # nombres que ya trae el programa, para que un temporal no pise una variable llamada t1
        self.nombres_fuente = {t.lexema for t in tokens if t.tipo == "ID"}

    def newTemp(self):
        while True:
            self.contador_temp += 1
            nombre = "t{}".format(self.contador_temp)
            if nombre not in self.nombres_fuente:
                break
        self.tabla_simbolos.registrar(nombre, "temporal", "asignacion")
        return nombre

    def emit(self, destino, op1, operador=None, op2=None):
        instruccion = (destino, op1, operador, op2)
        self.codigo.append(instruccion)
        if self.traza:
            print("    emit: {}".format(formatear(instruccion)))

    def analizar(self):
        # algoritmo LL con tabla, igual que en la practica 2 pero la pila tambien guarda acciones
        pila = [Nodo(FIN), Nodo("P")]
        i = 0
        while pila:
            tope = pila.pop()
            if isinstance(tope, Accion):
                self.ejecutar(tope)
                continue
            token = self.tokens[i]
            actual = TERMINALES.get(token.tipo, token.lexema)
            if tope.simbolo not in TABLA:  # terminal
                if tope.simbolo != actual:
                    raise ErrorSintactico("se esperaba '{}' y llego '{}'".format(tope.simbolo, token.lexema), token)
                tope.token = token
                i += 1
                if self.traza and actual != FIN:
                    print("Match: {}".format(token.lexema))
                continue
            regla = TABLA[tope.simbolo].get(actual)
            if regla is None:
                raise ErrorSintactico("no se esperaba '{}', tabla[{}, {}] esta vacia".format(token.lexema, tope.simbolo, actual), token)
            pila.extend(reversed(self.expandir(regla, tope)))
        return self.codigo

    def expandir(self, regla, padre):
        # regresa los hijos de la produccion con sus acciones metidas en el lugar donde se ejecutan
        cabeza, cuerpo = PRODUCCIONES[regla]
        if self.traza:
            print("Aplicar {}: {} → {}".format(regla, cabeza, " ".join(cuerpo)))
        hijos = [Nodo(s) for s in cuerpo if s != EPSILON]
        elementos = list(hijos)
        if regla in ACCION_MEDIO:
            elementos.insert(ACCION_MEDIO[regla], Accion(regla, "medio", padre, hijos))
        elementos.append(Accion(regla, "fin", padre, hijos))
        return elementos

    def ejecutar(self, accion):
        # acciones semanticas del enunciado, con el mismo numero de regla
        regla = accion.regla
        padre = accion.padre
        h = accion.hijos
        if accion.momento == "medio":
            if regla in (1, 4):  # E'.inh = T.place  /  T'.inh = F.place
                h[1].inh = h[0].place
            else:  # reglas 2 y 5: t = newTemp(), emit(t = inh op place), el hijo recibe t como inh
                t = self.newTemp()
                self.emit(t, padre.inh, h[0].simbolo, h[1].place)
                h[2].inh = t
            return
        if regla in (1, 4, 8):  # E.place = E'.place, T.place = T'.place, F.place = E.place
            padre.place = h[1].place
        elif regla in (2, 5):  # E'.place = E'1.place  /  T'.place = T'1.place
            padre.place = h[2].place
        elif regla in (3, 6):  # con epsilon lo heredado se vuelve el resultado
            padre.place = padre.inh
        elif regla == 7:  # F.place = id.name
            token = h[0].token
            padre.place = token.lexema
            self.tabla_simbolos.registrar(token.lexema, "variable", "lectura", token.linea, token.columna)
        elif regla == 9:  # x = E.place, se registra despues de E para que x = x + a cuente primero la lectura
            token = h[0].token
            self.emit(token.lexema, h[2].place)
            self.tabla_simbolos.registrar(token.lexema, "variable", "asignacion", token.linea, token.columna)
