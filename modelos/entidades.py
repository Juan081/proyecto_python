class Persona:

    def __init__(self, nombres, apellidos=''):
        self.nombres = nombres.strip()
        self.apellidos = apellidos.strip()

    def nombre_completo(self):
        return f'{self.nombres} {self.apellidos}'.strip()

    def descripcion(self):
        return self.nombre_completo()

class Estudiante(Persona):

    def __init__(self, codigo, nombres, apellidos, carrera=''):
        super().__init__(nombres, apellidos)
        self.codigo = codigo.strip()
        self.carrera = carrera.strip()

    def descripcion(self):
        extra = f' ({self.carrera})' if self.carrera else ''
        return f'{self.codigo} - {self.nombre_completo()}{extra}'

    def a_diccionario(self):
        return {
            'codigo': self.codigo,
            'nombres': self.nombres,
            'apellidos': self.apellidos,
            'carrera': self.carrera,
        }

class Docente(Persona):

    def __init__(self, nombres, apellidos=''):
        super().__init__(nombres, apellidos)

class RegistroAcademico:

    def a_diccionario(self):
        return dict(self.__dict__)

class Curso(RegistroAcademico):

    def __init__(self, codigo, nombre, docente, creditos):
        self.codigo = codigo.strip()
        self.nombre = nombre.strip()
        persona_docente = Docente(docente)
        self.docente = persona_docente.nombre_completo()
        self.creditos = int(creditos)

class Calificacion(RegistroAcademico):

    def __init__(self, codigo_estudiante, codigo_curso, nota1, nota2, examen, promedio, estado=None):
        self.codigo_estudiante = codigo_estudiante.strip()
        self.codigo_curso = codigo_curso.strip()
        self.nota1 = float(nota1)
        self.nota2 = float(nota2)
        self.examen = float(examen)
        self.promedio = round(float(promedio), 2)
        self.estado = estado if estado else ('Aprobado' if self.promedio >= 11 else 'Desaprobado')

class Evaluacion(RegistroAcademico):

    def __init__(self, codigo_estudiante, codigo_curso, tipo_evaluacion, peso, nota):
        self.codigo_estudiante = codigo_estudiante.strip()
        self.codigo_curso = codigo_curso.strip()
        self.tipo_evaluacion = tipo_evaluacion.strip()
        self.peso = round(float(peso), 2)
        self.nota = round(float(nota), 2)

class Asistencia(RegistroAcademico):

    def __init__(self, codigo_estudiante, codigo_curso, fecha, estado):
        self.codigo_estudiante = codigo_estudiante.strip()
        self.codigo_curso = codigo_curso.strip()
        self.fecha = fecha.strip()
        self.estado = estado.strip()
