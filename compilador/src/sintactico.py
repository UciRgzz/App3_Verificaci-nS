from src.tokens import TipoToken

class AnalizadorSintactico:
    def __init__(self, tokens):
        self.tokens  = tokens
        self.pos     = 0
        self.errores = []

    def token_actual(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def ver(self, valor=None, tipo=None):
        t = self.token_actual()
        if t is None:
            return False
        if valor and t.valor != valor:
            return False
        if tipo and t.tipo != tipo:
            return False
        return True

    def consumir(self, valor=None, tipo=None):
        t = self.token_actual()
        if t is None:
            self.errores.append(f"ERROR SINTACTICO: fin inesperado del archivo")
            return None
        if valor and t.valor != valor:
            self.errores.append(f"ERROR SINTACTICO en L{t.linea}:C{t.columna} -> se esperaba '{valor}' pero se encontro '{t.valor}'")
            return None
        if tipo and t.tipo != tipo:
            self.errores.append(f"ERROR SINTACTICO en L{t.linea}:C{t.columna} -> tipo incorrecto '{t.valor}'")
            return None
        self.pos += 1
        return t

    def analizar(self):
        self.inicio()
        if self.token_actual() is not None:
            t = self.token_actual()
            self.errores.append(f"ERROR SINTACTICO en L{t.linea}:C{t.columna} -> tokens inesperados al final")

    # INICIO -> program id BLOQUE
    def inicio(self):
        self.consumir(valor="program")
        self.consumir(tipo=TipoToken.IDENTIFICADOR)
        self.bloque()

    # BLOQUE -> { ORDEN* }
    def bloque(self):
        self.consumir(valor="{")
        while self.token_actual() and not self.ver(valor="}"):
            self.orden()
        self.consumir(valor="}")

    # ORDEN -> DEC_VAR | BLOQUE_IF | BLOQUE_WHILE | BLOQUE_DO | BLOQUE_FOR | BLOQUE_SWITCH | BLOQUE | OUT | IN | id = E ; | id ( E ) ;
    def orden(self):
        t = self.token_actual()
        if t is None:
            return
        if t.valor in ("int", "float", "char"):
            self.dec_var()
        elif t.valor == "if":
            self.bloque_if()
        elif t.valor == "while":
            self.bloque_while()
        elif t.valor == "do":
            self.bloque_do()
        elif t.valor == "for":
            self.bloque_for()
        elif t.valor == "switch":
            self.bloque_switch()
        elif t.valor == "{":
            self.bloque()
        elif t.valor == "printf":
            self.out()
        elif t.valor == "scanf" or t.valor == "input":
            self.inp()
        elif t.tipo == TipoToken.IDENTIFICADOR:
            self.consumir(tipo=TipoToken.IDENTIFICADOR)
            if self.ver(valor="("):
                self.consumir(valor="(")
                if not self.ver(valor=")"):
                    self.expresion()
                self.consumir(valor=")")
            elif self.ver(valor="="):
                self.consumir(valor="=")
                self.expresion()
            self.consumir(valor=";")
        elif t.valor == "return":
            self.consumir(valor="return")
            if not self.ver(valor=";"):
                self.expresion()
            self.consumir(valor=";")
        else:
            self.errores.append(f"ERROR SINTACTICO en L{t.linea}:C{t.columna} -> orden no reconocida '{t.valor}'")
            self.pos += 1

    # DEC_VAR -> TIPO id (, id)* ;  |  TIPO id [ CONS ] ;
    def dec_var(self):
        self.tipo()
        self.consumir(tipo=TipoToken.IDENTIFICADOR)
        if self.ver(valor="["):
            self.consumir(valor="[")
            self.cons()
            self.consumir(valor="]")
        else:
            while self.ver(valor=","):
                self.consumir(valor=",")
                self.consumir(tipo=TipoToken.IDENTIFICADOR)
        self.consumir(valor=";")

    # TIPO -> int | float | char
    def tipo(self):
        t = self.token_actual()
        if t and t.valor in ("int", "float", "char"):
            self.consumir(valor=t.valor)
        else:
            lc = f"L{t.linea}:C{t.columna}" if t else "EOF"
            self.errores.append(f"ERROR SINTACTICO en {lc} -> se esperaba tipo (int/float/char)")

    # CONS -> constante entera | real | logica
    def cons(self):
        t = self.token_actual()
        if t and t.tipo in (TipoToken.CONST_ENTERA, TipoToken.CONST_REAL, TipoToken.CONST_LOGICA):
            self.pos += 1
        else:
            lc = f"L{t.linea}:C{t.columna}" if t else "EOF"
            self.errores.append(f"ERROR SINTACTICO en {lc} -> se esperaba constante")

    # BLOQUE_IF -> if ( E ) ORDEN else ORDEN
    def bloque_if(self):
        self.consumir(valor="if")
        self.consumir(valor="(")
        self.expresion()
        self.consumir(valor=")")
        self.orden()
        if self.ver(valor="else"):
            self.consumir(valor="else")
            self.orden()

    # BLOQUE_WHILE -> while ( E ) ORDEN
    def bloque_while(self):
        self.consumir(valor="while")
        self.consumir(valor="(")
        self.expresion()
        self.consumir(valor=")")
        self.orden()

    # BLOQUE_DO -> do ORDEN while ( E ) ;
    def bloque_do(self):
        self.consumir(valor="do")
        self.orden()
        self.consumir(valor="while")
        self.consumir(valor="(")
        self.expresion()
        self.consumir(valor=")")
        self.consumir(valor=";")

    # BLOQUE_FOR -> for ( id = E ; E ; id = E ) ORDEN
    def bloque_for(self):
        self.consumir(valor="for")
        self.consumir(valor="(")
        self.consumir(tipo=TipoToken.IDENTIFICADOR)
        self.consumir(valor="=")
        self.expresion()
        self.consumir(valor=";")
        self.expresion()
        self.consumir(valor=";")
        self.consumir(tipo=TipoToken.IDENTIFICADOR)
        self.consumir(valor="=")
        self.expresion()
        self.consumir(valor=")")
        self.orden()

    # BLOQUE_SWITCH -> switch ( E ) { case E : ORDEN ... default : ORDEN }
    def bloque_switch(self):
        self.consumir(valor="switch")
        self.consumir(valor="(")
        self.expresion()
        self.consumir(valor=")")
        self.consumir(valor="{")
        while self.ver(valor="case"):
            self.consumir(valor="case")
            self.expresion()
            self.consumir(valor=":")
            while self.token_actual() and self.token_actual().valor not in ("case", "default", "}"):
                self.orden()
        if self.ver(valor="default"):
            self.consumir(valor="default")
            self.consumir(valor=":")
            while self.token_actual() and not self.ver(valor="}"):
                self.orden()
        self.consumir(valor="}")

    # OUT -> printf ( cadena ) ;
    def out(self):
        self.consumir(valor="printf")
        self.consumir(valor="(")
        if self.ver(tipo=TipoToken.CADENA):
            self.pos += 1
        else:
            self.expresion()
        while self.ver(valor=","):
            self.consumir(valor=",")
            self.expresion()
        self.consumir(valor=")")
        self.consumir(valor=";")

    # IN -> scanf / input ( variable ) ;
    def inp(self):
        self.pos += 1
        self.consumir(valor="(")
        self.consumir(tipo=TipoToken.IDENTIFICADOR)
        self.consumir(valor=")")
        self.consumir(valor=";")

    # E -> E OP E | ( E ) | id | CONS | id ( E )
    # Implementado como precedencia: relacional > aritmetico
    def expresion(self):
        self.expr_rel()

    def expr_rel(self):
        self.expr_arit()
        while self.token_actual() and self.token_actual().tipo == TipoToken.OP_RELACIONAL:
            self.pos += 1
            self.expr_arit()
        while self.token_actual() and self.token_actual().tipo == TipoToken.OP_LOGICO:
            self.pos += 1
            self.expr_arit()

    def expr_arit(self):
        self.expr_term()
        while self.token_actual() and self.token_actual().valor in ("+", "-"):
            self.pos += 1
            self.expr_term()

    def expr_term(self):
        self.expr_factor()
        while self.token_actual() and self.token_actual().valor in ("*", "/", "%"):
            self.pos += 1
            self.expr_factor()

    def expr_factor(self):
        t = self.token_actual()
        if t is None:
            return
        if t.valor == "(":
            self.consumir(valor="(")
            self.expresion()
            self.consumir(valor=")")
        elif t.tipo == TipoToken.IDENTIFICADOR:
            self.pos += 1
            if self.ver(valor="("):
                self.consumir(valor="(")
                if not self.ver(valor=")"):
                    self.expresion()
                self.consumir(valor=")")
            elif self.ver(valor="["):
                self.consumir(valor="[")
                self.expresion()
                self.consumir(valor="]")
        elif t.tipo in (TipoToken.CONST_ENTERA, TipoToken.CONST_REAL,
                        TipoToken.CONST_LOGICA, TipoToken.CADENA):
            self.pos += 1
        elif t.valor in ("+", "-", "!"):
            self.pos += 1
            self.expr_factor()
        else:
            self.errores.append(f"ERROR SINTACTICO en L{t.linea}:C{t.columna} -> factor invalido '{t.valor}'")
            self.pos += 1
