import os
import tempfile
import unittest
from modelos import Persona, Estudiante, Docente, RegistroAcademico, Curso
from servicios import datos
from controladores import sistema_controlador as ctl
from vistas.modulos import VistaBase, VistaInicio, VistaModulo, VistaAnalisis


class PruebasSistema(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.ruta_bd_prueba = os.path.join(self.temp_dir.name, 'test_rendimiento.db')
        datos.configurar_bd(self.ruta_bd_prueba)
        datos.registrar_estudiante({'codigo': 'E01', 'nombres': 'Ana', 'apellidos': 'Pérez', 'carrera': 'Sistemas'})
        datos.registrar_curso({'codigo': 'C01', 'nombre': 'Python', 'docente': 'Profesor', 'creditos': '4'})

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_herencia_modelos(self):
        self.assertTrue(issubclass(Estudiante, Persona))
        self.assertTrue(issubclass(Docente, Persona))
        self.assertTrue(issubclass(Curso, RegistroAcademico))
        self.assertTrue(issubclass(VistaInicio, VistaBase))
        self.assertTrue(issubclass(VistaModulo, VistaBase))
        self.assertTrue(issubclass(VistaAnalisis, VistaBase))
        est = Estudiante('E02', 'Luis', 'Gómez', 'Software')
        self.assertEqual(est.nombre_completo(), 'Luis Gómez')
        self.assertEqual(est.descripcion(), 'E02 - Luis Gómez (Software)')

    def test_promedio_ponderado_numpy(self):
        ok, _ = datos.registrar_calificacion(
            {'codigo_estudiante': 'E01', 'codigo_curso': 'C01', 'nota1': '15', 'nota2': '16', 'examen': '18'}
        )
        self.assertTrue(ok)
        calificaciones = datos.obtener_calificaciones()
        self.assertEqual(calificaciones[0]['promedio'], 16.5)

    def test_estadisticas_numpy(self):
        datos.registrar_estudiante({'codigo': 'E02', 'nombres': 'Luis', 'apellidos': 'Gómez', 'carrera': 'Software'})
        datos.registrar_calificacion(
            {'codigo_estudiante': 'E01', 'codigo_curso': 'C01', 'nota1': '10', 'nota2': '10', 'examen': '10'}
        )
        datos.registrar_calificacion(
            {'codigo_estudiante': 'E02', 'codigo_curso': 'C01', 'nota1': '20', 'nota2': '20', 'examen': '20'}
        )
        stats = ctl.calcular_estadisticas_numpy(datos.obtener_calificaciones())
        self.assertEqual(stats['promedio_general'], 15.0)
        self.assertEqual(stats['mediana'], 15.0)
        self.assertEqual(stats['desviacion_estandar'], 5.0)
        self.assertEqual(stats['aprobados'], 1)
        self.assertEqual(stats['desaprobados'], 1)

    def test_nota_fuera_de_rango(self):
        ok, _ = datos.registrar_calificacion(
            {'codigo_estudiante': 'E01', 'codigo_curso': 'C01', 'nota1': '21', 'nota2': '16', 'examen': '18'}
        )
        self.assertFalse(ok)

    def test_porcentaje_asistencia(self):
        ok, _ = datos.registrar_asistencia(
            {'codigo_estudiante': 'E01', 'codigo_curso': 'C01', 'fecha': '2026-11-12', 'estado': 'Asistió'}
        )
        self.assertTrue(ok)
        self.assertEqual(datos.porcentaje_asistencia('E01'), 100.0)

    def test_borrado_en_cascada(self):
        datos.registrar_calificacion(
            {'codigo_estudiante': 'E01', 'codigo_curso': 'C01', 'nota1': '14', 'nota2': '14', 'examen': '14'}
        )
        datos.registrar_asistencia(
            {'codigo_estudiante': 'E01', 'codigo_curso': 'C01', 'fecha': '2026-11-12', 'estado': 'Asistió'}
        )
        self.assertTrue(ctl.borrar('estudiante', 0))
        self.assertEqual(len(datos.obtener_calificaciones()), 0)
        self.assertEqual(len(datos.obtener_asistencias()), 0)


if __name__ == '__main__':
    unittest.main()
