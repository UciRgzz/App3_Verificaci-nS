import os
from src.lexico     import AnalizadorLexico
from src.sintactico import AnalizadorSintactico
from src.cuadruplos import GeneradorCuadruplos

lexico       = AnalizadorLexico()
ruta_actual  = None
errores_sint = []
cuadruplos   = []

def cargar_archivo():
    global ruta_actual, errores_sint, cuadruplos
    ruta = input("  Ruta del archivo fuente: ").strip()
    if not os.path.exists(ruta):
        print(f"  [!] No se encontro el archivo: {ruta}")
        return
    ruta_actual = ruta
    lexico.analizar(ruta_actual)
    if lexico.errores:
        print(f"  [!] {len(lexico.errores)} error(es) lexico(s):")
        for e in lexico.errores: print(f"      {e}")
        return
    print(f"  [OK] Lexico: {len(lexico.tokens)} tokens, sin errores.")
    sint = AnalizadorSintactico(lexico.tokens)
    sint.analizar()
    errores_sint = sint.errores
    if errores_sint:
        print(f"  [!] {len(errores_sint)} error(es) sintactico(s):")
        for e in errores_sint: print(f"      {e}")
    else:
        print(f"  [OK] Sintactico: sin errores.")
    gen = GeneradorCuadruplos(lexico.tokens)
    cuadruplos = gen.generar()
    print(f"  [OK] Cuadruplos generados: {len(cuadruplos)}")

def filtrar(tipo):
    return [t for t in lexico.tokens if t.tipo.value == tipo]

def _imprimir(lista, titulo):
    print(f"\n--- {titulo} ({len(lista)}) ---")
    if not lista:
        print("  (ninguno)")
    for t in lista:
        print(f"  {t}")

def mostrar_cuadruplos():
    if not cuadruplos:
        print("  Primero carga un archivo fuente.")
        return
    print(f"\n--- Codigo Intermedio / Cuadruplos ({len(cuadruplos)}) ---")
    print(f"  {'#':<5} {'OP':<8} {'ARG1':<20} {'ARG2':<15} {'RES':<15}")
    print("  " + "-"*60)
    for i, (op, a1, a2, res) in enumerate(cuadruplos):
        print(f"  {i:<5} {op:<8} {str(a1):<20} {str(a2):<15} {str(res):<15}")

def ejecutar():
    if not cuadruplos:
        print("  Primero carga un archivo fuente.")
        return
    print("\n--- Ejecutando programa ---")
    memoria = {}
    pc      = 0
    MAX_PASOS  = 500
    MAX_PRINTS = 50
    pasos   = 0
    prints  = 0

    while pc < len(cuadruplos) and pasos < MAX_PASOS:
        pasos += 1
        op, a1, a2, res = cuadruplos[pc]

        def val(x):
            if x == "-": return 0
            try: return float(x)
            except: return memoria.get(x, 0)

        if   op == "PROG": pc += 1
        elif op == "FIN":  break
        elif op == "DECL": memoria.setdefault(res, 0); pc += 1
        elif op == "ARR":  memoria[res] = [0] * int(a2); pc += 1
        elif op == "=":    memoria[res] = val(a1); pc += 1
        elif op == "+":    memoria[res] = val(a1) + val(a2); pc += 1
        elif op == "-":    memoria[res] = val(a1) - val(a2); pc += 1
        elif op == "*":    memoria[res] = val(a1) * val(a2); pc += 1
        elif op == "/":
            d = val(a2)
            memoria[res] = val(a1) / d if d != 0 else 0
            pc += 1
        elif op == "%":    memoria[res] = int(val(a1)) % int(val(a2)); pc += 1
        elif op == "==":   memoria[res] = 1 if val(a1) == val(a2) else 0; pc += 1
        elif op == "!=":   memoria[res] = 1 if val(a1) != val(a2) else 0; pc += 1
        elif op == "<":    memoria[res] = 1 if val(a1) <  val(a2) else 0; pc += 1
        elif op == "<=":   memoria[res] = 1 if val(a1) <= val(a2) else 0; pc += 1
        elif op == ">":    memoria[res] = 1 if val(a1) >  val(a2) else 0; pc += 1
        elif op == ">=":   memoria[res] = 1 if val(a1) >= val(a2) else 0; pc += 1
        elif op == "&&":   memoria[res] = 1 if val(a1) and val(a2) else 0; pc += 1
        elif op == "||":   memoria[res] = 1 if val(a1) or  val(a2) else 0; pc += 1
        elif op == "JMP":  pc = res
        elif op == "JMPf": pc = res if not val(a1) else pc + 1
        elif op == "JMPt": pc = res if val(a1) else pc + 1
        elif op == "PRINT":
            if prints < MAX_PRINTS:
                txt = str(a1).strip('"')
                print(f"  > {txt}")
                prints += 1
                if prints == MAX_PRINTS:
                    print(f"  [!] Limite de {MAX_PRINTS} prints alcanzado, omitiendo el resto...")
            pc += 1
        elif op == "PARAM": pc += 1
        elif op == "CALL":  pc += 1
        elif op == "RET":   break
        else: pc += 1

    if pasos >= MAX_PASOS:
        print(f"  [!] Se detecto un posible loop infinito ({MAX_PASOS} pasos). Ejecucion detenida.")
    else:
        print(f"  [OK] Ejecucion terminada. ({pasos} pasos)")

    print(f"\n  --- Estado final de variables ---")
    for k, v in memoria.items():
        if not isinstance(v, list):
            val_str = int(v) if isinstance(v, float) and v == int(v) else v
            print(f"  {k} = {val_str}")

def mostrar_menu():
    while True:
        print("\n" + "="*45)
        print("     COMPILADOR - SUBCONJUNTO DE C")
        print("="*45)
        if ruta_actual:
            print(f"  Archivo: {ruta_actual}")
        print("  1.  Cargar archivo fuente")
        print("  2.  Lista de Identificadores")
        print("  3.  Lista de Constantes Enteras")
        print("  4.  Lista de Constantes Reales")
        print("  5.  Lista de Constantes Logicas")
        print("  6.  Lista de Cadenas")
        print("  7.  Lista de Operadores Aritmeticos")
        print("  8.  Lista de Operadores Logicos")
        print("  9.  Lista de Palabras Reservadas")
        print("  10. Lista de Delimitadores")
        print("  11. Lista de todos los tokens")
        print("  12. Codigo Intermedio (Cuadruplos)")
        print("  13. Ejecutar el programa")
        print("  14. Mostrar errores")
        print("  0.  Salir")
        print("="*45)
        op = input("  Opcion: ").strip()

        if   op == "0":  print("  Hasta luego!"); break
        elif op == "1":  cargar_archivo()
        elif op == "2":  _imprimir(filtrar("IDENTIFICADOR"),     "Identificadores")
        elif op == "3":  _imprimir(filtrar("CONSTANTE_ENTERA"),  "Constantes Enteras")
        elif op == "4":  _imprimir(filtrar("CONSTANTE_REAL"),    "Constantes Reales")
        elif op == "5":  _imprimir(filtrar("CONSTANTE_LOGICA"),  "Constantes Logicas")
        elif op == "6":  _imprimir(filtrar("CADENA"),            "Cadenas")
        elif op == "7":  _imprimir(filtrar("OP_ARITMETICO"),     "Operadores Aritmeticos")
        elif op == "8":  _imprimir(filtrar("OP_LOGICO"),         "Operadores Logicos")
        elif op == "9":  _imprimir(filtrar("PALABRA_RESERVADA"), "Palabras Reservadas")
        elif op == "10": _imprimir(filtrar("DELIMITADOR"),       "Delimitadores")
        elif op == "11": _imprimir(lexico.tokens,                "Todos los Tokens")
        elif op == "12": mostrar_cuadruplos()
        elif op == "13": ejecutar()
        elif op == "14":
            errs = lexico.errores + errores_sint
            if errs:
                print(f"\n--- Errores ({len(errs)}) ---")
                for e in errs: print(f"  {e}")
            else:
                print("  Sin errores.")
        else:
            print("  [!] Opcion no valida.")
