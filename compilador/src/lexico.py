from src.tokens import (Token, TipoToken, PALABRAS_RESERVADAS,
                        OPERADORES_RELACIONALES, OPERADORES_ARITMETICOS,
                        OPERADORES_LOGICOS, DELIMITADORES)
from src.errores import ErrorLexico

class AnalizadorLexico:
    def __init__(self):
        self.tokens  = []
        self.errores = []

    def analizar(self, ruta_archivo):
        self.tokens  = []
        self.errores = []
        with open(ruta_archivo, "r", encoding="utf-8-sig") as f:
            codigo = f.read()
        self._tokenizar(codigo)

    def _tokenizar(self, codigo):
        i      = 0
        linea  = 1
        col    = 1
        n      = len(codigo)

        while i < n:
            c = codigo[i]

            # Saltos de línea
            if c == "\n":
                linea += 1
                col = 1
                i += 1
                continue

            # Espacios / tabuladores
            if c in " \t\r":
                col += 1
                i += 1
                continue

            # Comentario de bloque /* ... */
            if codigo[i:i+2] == "/*":
                i += 2
                col += 2
                while i < n and codigo[i:i+2] != "*/":
                    if codigo[i] == "\n":
                        linea += 1
                        col = 1
                    else:
                        col += 1
                    i += 1
                i += 2
                col += 2
                continue

            # Comentario de línea //
            if codigo[i:i+2] == "//":
                while i < n and codigo[i] != "\n":
                    i += 1
                continue

            # Cadena "..."
            if c == '"':
                inicio_col = col
                i += 1
                col += 1
                cadena = ""
                while i < n and codigo[i] != '"' and codigo[i] != "\n":
                    cadena += codigo[i]
                    i += 1
                    col += 1
                if i < n and codigo[i] == '"':
                    i += 1
                    col += 1
                    self.tokens.append(Token(TipoToken.CADENA, cadena, linea, inicio_col))
                else:
                    self.errores.append(ErrorLexico("Cadena no cerrada", linea, inicio_col, '"'))
                continue

            # Constante hexadecimal 0x...
            if codigo[i:i+2] in ("0x", "0X"):
                inicio_col = col
                valor = "0x"
                i += 2
                col += 2
                while i < n and (codigo[i] in "0123456789abcdefABCDEF"):
                    valor += codigo[i]
                    i += 1
                    col += 1
                self.tokens.append(Token(TipoToken.CONST_ENTERA, valor, linea, inicio_col))
                continue

            # Número (entero o real)
            if c.isdigit():
                inicio_col = col
                valor = ""
                es_real = False
                while i < n and (codigo[i].isdigit() or codigo[i] == "."):
                    if codigo[i] == ".":
                        es_real = True
                    valor += codigo[i]
                    i += 1
                    col += 1
                # Exponente opcional E/e
                if i < n and codigo[i] in "Ee":
                    es_real = True
                    valor += codigo[i]
                    i += 1
                    col += 1
                    if i < n and codigo[i] in "+-":
                        valor += codigo[i]
                        i += 1
                        col += 1
                    while i < n and codigo[i].isdigit():
                        valor += codigo[i]
                        i += 1
                        col += 1
                tipo = TipoToken.CONST_REAL if es_real else TipoToken.CONST_ENTERA
                self.tokens.append(Token(tipo, valor, linea, inicio_col))
                continue

            # Identificador o palabra reservada
            if c.isalpha() or c == "_":
                inicio_col = col
                valor = ""
                while i < n and (codigo[i].isalnum() or codigo[i] == "_"):
                    valor += codigo[i]
                    i += 1
                    col += 1
                if valor in ("true", "false"):
                    tipo = TipoToken.CONST_LOGICA
                elif valor in PALABRAS_RESERVADAS:
                    tipo = TipoToken.PALABRA_RESERVADA
                else:
                    tipo = TipoToken.IDENTIFICADOR
                self.tokens.append(Token(tipo, valor, linea, inicio_col))
                continue

            # Operadores de dos caracteres: ==, !=, <=, >=, &&, ||
            if codigo[i:i+2] in {"==", "!=", "<=", ">=", "&&", "||"}:
                op = codigo[i:i+2]
                if op in OPERADORES_RELACIONALES:
                    tipo = TipoToken.OP_RELACIONAL
                else:
                    tipo = TipoToken.OP_LOGICO
                self.tokens.append(Token(tipo, op, linea, col))
                i += 2
                col += 2
                continue

            # Asignación =
            if c == "=":
                self.tokens.append(Token(TipoToken.OP_ASIGNACION, "=", linea, col))
                i += 1
                col += 1
                continue

            # Operadores relacionales simples < >
            if c in "<>":
                self.tokens.append(Token(TipoToken.OP_RELACIONAL, c, linea, col))
                i += 1
                col += 1
                continue

            # Operadores aritméticos
            if c in OPERADORES_ARITMETICOS:
                self.tokens.append(Token(TipoToken.OP_ARITMETICO, c, linea, col))
                i += 1
                col += 1
                continue

            # Negación lógica
            if c == "!":
                self.tokens.append(Token(TipoToken.OP_LOGICO, "!", linea, col))
                i += 1
                col += 1
                continue

            # Delimitadores
            if c in DELIMITADORES:
                self.tokens.append(Token(TipoToken.DELIMITADOR, c, linea, col))
                i += 1
                col += 1
                continue

            # Carácter desconocido
            self.errores.append(ErrorLexico("Caracter no reconocido", linea, col, c))
            i += 1
            col += 1
