from src.tokens import TipoToken

class GeneradorCuadruplos:
    def __init__(self, tokens):
        self.tokens     = tokens
        self.pos        = 0
        self.cuadruplos = []
        self.temp_count = 0
        self.pila       = []

    def nuevo_temp(self):
        self.temp_count += 1
        return f"T{self.temp_count}"

    def agregar(self, op, arg1, arg2, res):
        self.cuadruplos.append((op, arg1, arg2, res))

    def token_actual(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def ver(self, valor=None, tipo=None):
        t = self.token_actual()
        if t is None: return False
        if valor and t.valor != valor: return False
        if tipo and t.tipo != tipo: return False
        return True

    def consumir(self, valor=None, tipo=None):
        t = self.token_actual()
        if t is None: return None
        if valor and t.valor != valor: return None
        if tipo and t.tipo != tipo: return None
        self.pos += 1
        return t

    def generar(self):
        self.cuadruplos = []
        self.temp_count = 0
        self.pos = 0
        self._inicio()
        return self.cuadruplos

    def _inicio(self):
        self.consumir(valor="program")
        t = self.consumir(tipo=TipoToken.IDENTIFICADOR)
        if t:
            self.agregar("PROG", t.valor, "-", "-")
        self._bloque()
        self.agregar("FIN", "-", "-", "-")

    def _bloque(self):
        self.consumir(valor="{")
        while self.token_actual() and not self.ver(valor="}"):
            self._orden()
        self.consumir(valor="}")

    def _orden(self):
        t = self.token_actual()
        if t is None: return
        if t.valor in ("int", "float", "char"):
            self._dec_var()
        elif t.valor == "if":
            self._bloque_if()
        elif t.valor == "while":
            self._bloque_while()
        elif t.valor == "do":
            self._bloque_do()
        elif t.valor == "for":
            self._bloque_for()
        elif t.valor == "switch":
            self._bloque_switch()
        elif t.valor == "{":
            self._bloque()
        elif t.valor == "printf":
            self._out()
        elif t.valor == "return":
            self.consumir(valor="return")
            if not self.ver(valor=";"):
                res = self._expresion()
                self.agregar("RET", res, "-", "-")
            self.consumir(valor=";")
        elif t.tipo == TipoToken.IDENTIFICADOR:
            id_tok = self.consumir(tipo=TipoToken.IDENTIFICADOR)
            if self.ver(valor="("):
                self.consumir(valor="(")
                if not self.ver(valor=")"):
                    arg = self._expresion()
                    self.agregar("PARAM", arg, "-", "-")
                self.consumir(valor=")")
                self.agregar("CALL", id_tok.valor, "-", "-")
            elif self.ver(valor="="):
                self.consumir(valor="=")
                res = self._expresion()
                self.agregar("=", res, "-", id_tok.valor)
            self.consumir(valor=";")
        else:
            self.pos += 1

    def _dec_var(self):
        tipo = self.consumir()
        id_tok = self.consumir(tipo=TipoToken.IDENTIFICADOR)
        if id_tok:
            self.agregar("DECL", tipo.valor, "-", id_tok.valor)
        if self.ver(valor="["):
            self.consumir(valor="[")
            tam = self.consumir()
            self.consumir(valor="]")
            if tam:
                self.agregar("ARR", tipo.valor, tam.valor, id_tok.valor)
        else:
            while self.ver(valor=","):
                self.consumir(valor=",")
                id2 = self.consumir(tipo=TipoToken.IDENTIFICADOR)
                if id2:
                    self.agregar("DECL", tipo.valor, "-", id2.valor)
        self.consumir(valor=";")

    def _bloque_if(self):
        self.consumir(valor="if")
        self.consumir(valor="(")
        cond = self._expresion()
        self.consumir(valor=")")
        idx_jmpf = len(self.cuadruplos)
        self.agregar("JMPf", cond, "-", "?")
        self._orden()
        if self.ver(valor="else"):
            self.consumir(valor="else")
            idx_jmp = len(self.cuadruplos)
            self.agregar("JMP", "-", "-", "?")
            dest_else = len(self.cuadruplos)
            self.cuadruplos[idx_jmpf] = ("JMPf", cond, "-", dest_else)
            self._orden()
            self.cuadruplos[idx_jmp] = ("JMP", "-", "-", len(self.cuadruplos))
        else:
            self.cuadruplos[idx_jmpf] = ("JMPf", cond, "-", len(self.cuadruplos))

    def _bloque_while(self):
        inicio = len(self.cuadruplos)
        self.consumir(valor="while")
        self.consumir(valor="(")
        cond = self._expresion()
        self.consumir(valor=")")
        idx_jmpf = len(self.cuadruplos)
        self.agregar("JMPf", cond, "-", "?")
        self._orden()
        self.agregar("JMP", "-", "-", inicio)
        self.cuadruplos[idx_jmpf] = ("JMPf", cond, "-", len(self.cuadruplos))

    def _bloque_do(self):
        inicio = len(self.cuadruplos)
        self.consumir(valor="do")
        self._orden()
        self.consumir(valor="while")
        self.consumir(valor="(")
        cond = self._expresion()
        self.consumir(valor=")")
        self.consumir(valor=";")
        self.agregar("JMPt", cond, "-", inicio)

    def _bloque_for(self):
        self.consumir(valor="for")
        self.consumir(valor="(")
        id_tok = self.consumir(tipo=TipoToken.IDENTIFICADOR)
        self.consumir(valor="=")
        val_ini = self._expresion()
        if id_tok:
            self.agregar("=", val_ini, "-", id_tok.valor)
        self.consumir(valor=";")
        inicio = len(self.cuadruplos)
        cond = self._expresion()
        self.consumir(valor=";")
        idx_jmpf = len(self.cuadruplos)
        self.agregar("JMPf", cond, "-", "?")
        # guardar incremento
        inc_pos = self.pos
        id2 = self.consumir(tipo=TipoToken.IDENTIFICADOR)
        self.consumir(valor="=")
        inc_expr_tokens_start = self.pos
        # skip expresion del incremento sin generar (la generamos despues del cuerpo)
        depth = 0
        while self.token_actual():
            v = self.token_actual().valor
            if v == "(": depth += 1
            if v == ")":
                if depth == 0: break
                depth -= 1
            self.pos += 1
        self.consumir(valor=")")
        body_pos = self.pos
        self.pos = body_pos
        self._orden()
        # generar incremento
        saved = self.pos
        self.pos = inc_expr_tokens_start
        inc_val = self._expresion()
        if id2:
            self.agregar("=", inc_val, "-", id2.valor)
        self.pos = saved
        self.agregar("JMP", "-", "-", inicio)
        self.cuadruplos[idx_jmpf] = ("JMPf", cond, "-", len(self.cuadruplos))

    def _bloque_switch(self):
        self.consumir(valor="switch")
        self.consumir(valor="(")
        var = self._expresion()
        self.consumir(valor=")")
        self.consumir(valor="{")
        salidas = []
        while self.ver(valor="case"):
            self.consumir(valor="case")
            val = self._expresion()
            self.consumir(valor=":")
            temp = self.nuevo_temp()
            self.agregar("==", var, val, temp)
            idx = len(self.cuadruplos)
            self.agregar("JMPf", temp, "-", "?")
            while self.token_actual() and self.token_actual().valor not in ("case","default","}"):
                self._orden()
            salidas.append(len(self.cuadruplos))
            self.agregar("JMP", "-", "-", "?")
            self.cuadruplos[idx] = ("JMPf", temp, "-", len(self.cuadruplos))
        if self.ver(valor="default"):
            self.consumir(valor="default")
            self.consumir(valor=":")
            while self.token_actual() and not self.ver(valor="}"):
                self._orden()
        fin = len(self.cuadruplos)
        for idx in salidas:
            self.cuadruplos[idx] = ("JMP", "-", "-", fin)
        self.consumir(valor="}")

    def _out(self):
        self.consumir(valor="printf")
        self.consumir(valor="(")
        t = self.token_actual()
        if t and t.tipo == TipoToken.CADENA:
            self.agregar("PRINT", f'"{t.valor}"', "-", "-")
            self.pos += 1
        else:
            res = self._expresion()
            self.agregar("PRINT", res, "-", "-")
        self.consumir(valor=")")
        self.consumir(valor=";")

    def _expresion(self):
        return self._expr_rel()

    def _expr_rel(self):
        izq = self._expr_arit()
        while self.token_actual() and self.token_actual().tipo in (TipoToken.OP_RELACIONAL, TipoToken.OP_LOGICO):
            op = self.consumir()
            der = self._expr_arit()
            temp = self.nuevo_temp()
            self.agregar(op.valor, izq, der, temp)
            izq = temp
        return izq

    def _expr_arit(self):
        izq = self._expr_term()
        while self.token_actual() and self.token_actual().valor in ("+", "-"):
            op = self.consumir()
            der = self._expr_term()
            temp = self.nuevo_temp()
            self.agregar(op.valor, izq, der, temp)
            izq = temp
        return izq

    def _expr_term(self):
        izq = self._expr_factor()
        while self.token_actual() and self.token_actual().valor in ("*", "/", "%"):
            op = self.consumir()
            der = self._expr_factor()
            temp = self.nuevo_temp()
            self.agregar(op.valor, izq, der, temp)
            izq = temp
        return izq

    def _expr_factor(self):
        t = self.token_actual()
        if t is None: return "-"
        if t.valor == "(":
            self.consumir(valor="(")
            res = self._expresion()
            self.consumir(valor=")")
            return res
        elif t.tipo == TipoToken.IDENTIFICADOR:
            self.pos += 1
            if self.ver(valor="("):
                self.consumir(valor="(")
                if not self.ver(valor=")"):
                    arg = self._expresion()
                    self.agregar("PARAM", arg, "-", "-")
                self.consumir(valor=")")
                temp = self.nuevo_temp()
                self.agregar("CALL", t.valor, "-", temp)
                return temp
            elif self.ver(valor="["):
                self.consumir(valor="[")
                idx = self._expresion()
                self.consumir(valor="]")
                temp = self.nuevo_temp()
                self.agregar("IDX", t.valor, idx, temp)
                return temp
            return t.valor
        elif t.tipo in (TipoToken.CONST_ENTERA, TipoToken.CONST_REAL,
                        TipoToken.CONST_LOGICA, TipoToken.CADENA):
            self.pos += 1
            return t.valor
        elif t.valor in ("+", "-", "!"):
            self.pos += 1
            op = t.valor
            res = self._expr_factor()
            temp = self.nuevo_temp()
            self.agregar(f"U{op}", res, "-", temp)
            return temp
        self.pos += 1
        return "-"
