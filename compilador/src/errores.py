class ErrorLexico:
    def __init__(self, mensaje: str, linea: int, columna: int, caracter: str):
        self.mensaje  = mensaje
        self.linea    = linea
        self.columna  = columna
        self.caracter = caracter

    def __repr__(self):
        return (f"ERROR LEXICO en L{self.linea}:C{self.columna} "
                f"-> caracter '{self.caracter}': {self.mensaje}")
