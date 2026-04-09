from enum import Enum

class TipoToken(Enum):
    IDENTIFICADOR     = "IDENTIFICADOR"
    CONST_ENTERA      = "CONSTANTE_ENTERA"
    CONST_REAL        = "CONSTANTE_REAL"
    CONST_LOGICA      = "CONSTANTE_LOGICA"
    CADENA            = "CADENA"
    PALABRA_RESERVADA = "PALABRA_RESERVADA"
    OP_RELACIONAL     = "OP_RELACIONAL"
    OP_ARITMETICO     = "OP_ARITMETICO"
    OP_LOGICO         = "OP_LOGICO"
    OP_ASIGNACION     = "OP_ASIGNACION"
    DELIMITADOR       = "DELIMITADOR"
    DESCONOCIDO       = "DESCONOCIDO"

PALABRAS_RESERVADAS = {
    "char", "int", "float", "if", "for",
    "while", "do", "return", "switch", "program",
    "else", "case", "default"
}

OPERADORES_RELACIONALES = {"==", "!=", "<", "<=", ">", ">="}
OPERADORES_ARITMETICOS  = {"+", "-", "*", "/", "%"}
OPERADORES_LOGICOS      = {"&&", "||", "!"}
DELIMITADORES           = {"{", "}", "(", ")", "[", "]", ";", ",", "."}

class Token:
    def __init__(self, tipo: TipoToken, valor: str, linea: int, columna: int):
        self.tipo    = tipo
        self.valor   = valor
        self.linea   = linea
        self.columna = columna

    def __repr__(self):
        return f"[{self.tipo.value}] '{self.valor}' (L{self.linea}:C{self.columna})"
