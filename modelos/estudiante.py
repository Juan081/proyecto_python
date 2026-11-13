class Estudiante:
    """Representa a un estudiante del sistema."""

    def __init__(self, codigo, nombres, apellidos, carrera):
        self.codigo = codigo.strip()
        self.nombres = nombres.strip()
        self.apellidos = apellidos.strip()
        self.carrera = carrera.strip()

    def como_diccionario(self):
        return {
            "codigo": self.codigo,
            "nombres": self.nombres,
            "apellidos": self.apellidos,
            "carrera": self.carrera
        }
