# Proyecto Final - Lexer, parser LL y código de tres direcciones
## Escobar Hernández Angel Emiliano
## Compiladores
## Grupo 06

En este proyecto junté el lexer de la Práctica 1 y el parser LL de la Práctica 2 en un solo programa y le agregué la generación de código de tres direcciones. El programa recibe una o varias asignaciones como `x = a + b * c;`, las convierte en tokens, revisa la sintaxis con la tabla LL y, mientras analiza, ejecuta las acciones semánticas que generan las instrucciones con temporales `t1`, `t2`, `t3`... Al final imprime el código generado, la tabla de símbolos y una versión optimizada del código. Si la entrada tiene un error léxico o sintáctico, muestra el error y no imprime código.

## Requisitos e instalación

Se necesita Python 3; yo lo probé con Python 3.13.2. Solo uso módulos que vienen con Python, así que no hay que instalar nada. Hay que abrir la terminal dentro de la carpeta `Proyecto`, porque `main.py` importa las carpetas `lexer`, `parser_code_gen` y `optimizador` desde ahí.

## Estructura

```text
Proyecto/
├── main.py                        programa principal, llama a las fases en orden
├── lexer/
│   └── lexer.py                   lexer de la Práctica 1
├── parser_code_gen/
│   ├── parser_code_gen.py         tabla LL, acciones semánticas, newTemp() y emit()
│   └── tabla_simbolos.py          tabla de símbolos que llenan las acciones
├── optimizador/
│   └── optimizador.py             subexpresiones comunes y propagación de copias
├── pruebas.py                     revisa los ejemplos del enunciado con assert
└── programa.txt                   entrada de ejemplo con tres asignaciones
```

## Gramática

Las reglas 1 a 8 son la gramática base del enunciado. Le agregué la regla 9 para la asignación y las reglas 10 y 11 para poder escribir varias sentencias seguidas. Ninguna tiene recursión izquierda.

```text
 1  E  → T E'              7  F  → id
 2  E' → + T E'            8  F  → ( E )
 3  E' → ε                 9  S  → id = E ;
 4  T  → F T'             10  P  → S P
 5  T' → * F T'           11  P  → ε
 6  T' → ε
```

La tabla LL queda así (las casillas vacías son error):

| | id | + | * | ( | ) | = | ; | $ |
|---|---|---|---|---|---|---|---|---|
| P | 10 | | | | | | | 11 |
| S | 9 | | | | | | | |
| E | 1 | | | 1 | | | | |
| E' | | 2 | | | 3 | | 3 | |
| T | 4 | | | 4 | | | | |
| T' | | 6 | 5 | | 6 | | 6 | |
| F | 7 | | | 8 | | | | |

## Cómo funciona

`main.py` llama primero a `tokenizar()` del lexer. El lexer es el mismo de la Práctica 1, así que regresa una lista de objetos `Token` con tipo, lexema, línea y columna, y lanza `ErrorLexico` si encuentra un símbolo que no conoce.

Después se crea un `Parser` con esa lista. El constructor agrega al final un token `$` con la posición donde terminó la entrada. En el diccionario `TERMINALES` se traduce el tipo del token al terminal de la gramática (`ID` pasa a `id`, `PLUS` a `+`, etc.); un token que no está ahí, como un número, se queda con su lexema y por eso ninguna casilla de la tabla lo acepta.

El método `analizar()` usa el mismo algoritmo LL de la Práctica 2, con la diferencia de que la pila guarda objetos. Cada símbolo es un `Nodo` con los atributos `place` e `inh`, y entre los símbolos van objetos `Accion`. Cuando se aplica una producción, `expandir()` crea un nodo por cada símbolo del lado derecho y mete las acciones de esa regla en el lugar donde se tienen que ejecutar: la acción del final va debajo de todos los hijos, y en las reglas 1, 2, 4 y 5 hay otra acción antes del último no terminal, que es la que le pasa el valor heredado. Así, cuando una acción sale de la pila, los símbolos que tenía antes ya se analizaron y sus `place` ya tienen valor.

`ejecutar()` tiene las acciones del enunciado con el mismo número de regla. Por ejemplo, en la regla 2 (`E' → + T E'`), cuando ya se analizó la `T`, se pide un temporal con `newTemp()`, se llama `emit(t = E'.inh + T.place)` y se guarda `t` como `inh` del `E'` de la derecha. Con `ε` el valor heredado pasa a ser el `place`. En la regla 7 el `place` de `F` es el nombre del identificador, y en la regla 9 se emite `x = E.place`.

`newTemp()` cuenta `t1`, `t2`, `t3`... y se salta los nombres que ya aparecen en el programa, para que `x = t1 + a * b;` no sobrescriba la variable `t1`. `emit()` agrega la instrucción a la lista `codigo` como una tupla `(destino, op1, operador, op2)`. Si se encuentra un error sintáctico, la excepción corta el análisis y `main.py` no imprime nada de esa lista.

La tabla de símbolos se llena desde las mismas acciones: la regla 7 registra cada variable que se lee y la regla 9 la que se asigna, con la línea y columna donde apareció primero; `newTemp()` registra los temporales. Con esa información el programa avisa qué variables se usan sin haberles asignado un valor antes, que son las que tendrían que venir de afuera.

Por último, `optimizar()` trabaja sobre el código ya generado y aplica dos técnicas. La primera elimina subexpresiones comunes: si una operación ya se calculó en un temporal, se reutiliza ese temporal (como `+` y `*` son conmutativos, `b + a` cuenta igual que `a + b`), y cuando una variable cambia de valor se olvidan las operaciones que la usaban. La segunda junta `t = a op b` con un `x = t` que va justo después, si `t` no se usa en otro lado.

## Cómo ejecutarlo

Desde la carpeta `Proyecto` se escribe `python main.py` y la entrada entre comillas:

```bash
python main.py "x = a + b * c;"
python main.py -t "x = (a + b) * c;"
python main.py -f programa.txt
python pruebas.py
```

Con `-t` se imprime la traza: cada producción que se aplica, cada `Match` y cada `emit` en el momento en que pasa, para ver que el código sale durante el análisis. Con `-f` la entrada se lee de un archivo. `pruebas.py` corre los ejemplos del enunciado y otros casos, y termina con `Todas las pruebas pasaron`.

El programa termina con código `0` si la entrada es válida y `1` si hay un error léxico o sintáctico. Si no se pudo abrir el archivo o falta la entrada, termina con `2`.

## Pruebas realizadas

Con `x = a + b * c;` la salida es:

```text
Entrada: x = a + b * c;
Tokens: [(ID, x), (ASSIGN, =), (ID, a), (PLUS, +), (ID, b), (STAR, *), (ID, c), (SEMICOLON, ;)]

Codigo de tres direcciones:
t1 = b * c
t2 = a + t1
x = t2

Tabla de simbolos:
Nombre  Clase     Uso                 Linea:Columna
a       variable  lectura             1:5
b       variable  lectura             1:9
c       variable  lectura             1:13
t1      temporal  asignacion          -
t2      temporal  asignacion          -
x       variable  asignacion          1:1
Variables de entrada (se leen sin asignarse antes): a, b, c

Codigo optimizado:
t1 = b * c
x = a + t1
```

La multiplicación sale primero porque `T` se analiza completa antes de que la regla 2 haga la suma. Los otros ejemplos válidos dieron:

| Entrada | Código de tres direcciones | Código optimizado |
|---|---|---|
| `x = a;` | `x = a` | `x = a` |
| `x = a + b;` | `t1 = a + b`, `x = t1` | `x = a + b` |
| `x = (a + b) * c;` | `t1 = a + b`, `t2 = t1 * c`, `x = t2` | `t1 = a + b`, `x = t1 * c` |

Los ejemplos inválidos terminan con código `1` y la línea `No se genero codigo intermedio`:

```text
x = a + * b;    Error sintactico en linea 1, columna 9: no se esperaba '*', tabla[T, *] esta vacia
x = (a + b;     Error sintactico en linea 1, columna 11: se esperaba ')' y llego ';'
x = ((a + b) *  Error sintactico en linea 1, columna 15: no se esperaba 'fin de entrada', tabla[F, $] esta vacia
```

También probé `x = (a + b) * (b + a);`, donde el optimizador reutiliza `t1` y deja `t1 = a + b` y `x = t1 * t1`, y `x = a @ b;`, que falla en el lexer con `Error lexico en linea 1, columna 7: simbolo '@' no reconocido`.
