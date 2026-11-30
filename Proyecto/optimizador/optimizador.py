# Proyecto Final - Optimizacion del codigo de tres direcciones
#Angel Emiliano Escobar Hernández
# Compiladores Grupo 06


def optimizar(codigo, temporales):
    # recibe la lista de instrucciones (destino, op1, operador, op2) y regresa una lista nueva
    return propagar_copias(eliminar_subexpresiones(codigo, temporales), temporales)


def eliminar_subexpresiones(codigo, temporales):
    # si una operacion ya se calculo antes en un temporal, se reutiliza ese temporal
    reemplazos = {}
    disponibles = {}
    resultado = []
    for destino, op1, operador, op2 in codigo:
        op1 = reemplazos.get(op1, op1)
        op2 = reemplazos.get(op2, op2)
        if operador is not None and destino in temporales:
            clave = (operador,) + tuple(sorted((op1, op2)))  # + y * son conmutativos, a + b es lo mismo que b + a
            if clave in disponibles:
                reemplazos[destino] = disponibles[clave]
                continue
            disponibles[clave] = destino
        if destino not in temporales:
            # la variable cambio de valor, las operaciones guardadas que la usaban ya no sirven
            disponibles = {c: t for c, t in disponibles.items() if destino not in c[1:]}
        resultado.append((destino, op1, operador, op2))
    return resultado


def propagar_copias(codigo, temporales):
    # t = a op b seguido de x = t se junta en x = a op b cuando t no se usa en otro lado
    usos = {}
    for _, op1, _, op2 in codigo:
        for op in (op1, op2):
            usos[op] = usos.get(op, 0) + 1
    resultado = []
    for destino, op1, operador, op2 in codigo:
        anterior = resultado[-1] if resultado else None
        if operador is None and op1 in temporales and anterior and anterior[0] == op1 and usos[op1] == 1:
            resultado[-1] = (destino,) + anterior[1:]
            continue
        resultado.append((destino, op1, operador, op2))
    return resultado
