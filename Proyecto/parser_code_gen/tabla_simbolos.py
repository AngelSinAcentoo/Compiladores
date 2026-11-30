# Proyecto Final - Tabla de simbolos
#Angel Emiliano Escobar Hernández
# Compiladores Grupo 06


class TablaSimbolos:
    # cada nombre se guarda una sola vez, con su clase, como se usa y donde aparecio primero
    def __init__(self):
        self.simbolos = {}

    def registrar(self, nombre, clase, uso, linea=None, columna=None):
        if nombre not in self.simbolos:
            self.simbolos[nombre] = {"clase": clase, "usos": [], "linea": linea, "columna": columna}
        usos = self.simbolos[nombre]["usos"]
        if uso not in usos:
            usos.append(uso)

    def temporales(self):
        return {n for n, s in self.simbolos.items() if s["clase"] == "temporal"}

    def entradas(self):
        # variables que se leyeron antes de asignarles algo, su valor tiene que venir de afuera
        return [n for n, s in self.simbolos.items() if s["clase"] == "variable" and s["usos"][0] == "lectura"]

    def imprimir(self):
        print("{:<8}{:<10}{:<20}{}".format("Nombre", "Clase", "Uso", "Linea:Columna"))
        for nombre, s in self.simbolos.items():
            posicion = "-" if s["linea"] is None else "{}:{}".format(s["linea"], s["columna"])
            print("{:<8}{:<10}{:<20}{}".format(nombre, s["clase"], ", ".join(s["usos"]), posicion))
