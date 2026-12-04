import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from modelos import Persona, Estudiante, Docente, RegistroAcademico, Curso, Evaluacion
from servicios import datos
from servicios import analisis_funcional as af
from controladores import sistema_controlador as ctl
from vistas.modulos import (
    VistaBase,
    VistaInicio,
    VistaModulo,
    VistaCalificaciones,
    VistaAsistencias,
    VistaAnalisis,
)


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

    def test_actualizar_y_demo(self):
        ok, _ = ctl.actualizar('estudiante', {'codigo': 'E01', 'nombres': 'Ana María', 'apellidos': 'Pérez', 'carrera': 'IA'})
        self.assertTrue(ok)
        self.assertEqual(ctl.obtener('estudiante')[0]['nombres'], 'Ana María')
        ok_demo, _ = ctl.cargar_demo()
        self.assertTrue(ok_demo)
        self.assertGreaterEqual(len(ctl.obtener('estudiante')), 6)

    def test_evaluaciones_flexibles_asistencia_diaria_y_excel(self):
        self.assertTrue(issubclass(Evaluacion, RegistroAcademico))
        self.assertTrue(issubclass(VistaCalificaciones, VistaBase))
        self.assertTrue(issubclass(VistaAsistencias, VistaBase))

        for tipo_ev, peso_ev, nota_ev in [
            ('Práctica 1', '25', '16'),
            ('Examen Parcial', '25', '14'),
            ('Laboratorio', '10', '18'),
            ('Proyecto Final', '40', '17'),
        ]:
            ok_ev, _ = ctl.registrar(
                'evaluacion',
                {
                    'codigo_estudiante': 'E01',
                    'codigo_curso': 'C01',
                    'tipo_evaluacion': tipo_ev,
                    'peso': peso_ev,
                    'nota': nota_ev,
                },
            )
            self.assertTrue(ok_ev)

        cals = ctl.obtener('calificacion')
        self.assertEqual(cals[0]['promedio'], 16.1)
        self.assertEqual(len(ctl.obtener('evaluacion')), 4)

        lista = ctl.obtener_lista_diaria('C01', '2026-12-04')
        self.assertEqual(len(lista), 1)
        lista[0]['estado'] = 'Tardanza'
        ok_dia, _ = ctl.guardar_lista_diaria('C01', '2026-12-04', lista)
        self.assertTrue(ok_dia)
        self.assertEqual(datos.porcentaje_asistencia('E01'), 100.0)

        ruta_xlsx = os.path.join(self.temp_dir.name, 'reporte_prueba.xlsx')
        ctl.exportar_reporte_excel(ruta_xlsx)
        self.assertTrue(os.path.exists(ruta_xlsx))
        with zipfile.ZipFile(ruta_xlsx, 'r') as zf:
            nombres = zf.namelist()
            self.assertIn('xl/worksheets/sheet3.xml', nombres)
            ET.fromstring(zf.read('xl/worksheets/sheet3.xml'))

    def test_analisis_funcional_map_filter_lambda(self):
        datos.registrar_estudiante({'codigo': 'E02', 'nombres': 'Luis', 'apellidos': 'Gómez', 'carrera': 'Software'})
        datos.registrar_estudiante({'codigo': 'E03', 'nombres': 'Carla', 'apellidos': 'Ríos', 'carrera': 'Sistemas'})
        datos.registrar_calificacion({'codigo_estudiante': 'E01', 'codigo_curso': 'C01', 'nota1': '17', 'nota2': '18', 'examen': '19'})
        datos.registrar_calificacion({'codigo_estudiante': 'E02', 'codigo_curso': 'C01', 'nota1': '08', 'nota2': '09', 'examen': '10'})
        datos.registrar_calificacion({'codigo_estudiante': 'E03', 'codigo_curso': 'C01', 'nota1': '13', 'nota2': '14', 'examen': '14'})

        cals = datos.obtener_calificaciones()
        ests = datos.obtener_estudiantes()
        self.assertEqual(len(af.filtrar_aprobadas(cals)), 2)
        self.assertEqual(len(af.filtrar_en_riesgo(cals)), 1)
        self.assertEqual(len(af.filtrar_destacadas(cals)), 1)
        self.assertEqual(len(af.extraer_promedios(cals)), 3)
        self.assertEqual(len(af.formatear_estudiantes(ests)), 3)
        top = af.ranking_estudiantes(ests, cals, top_n=2)
        self.assertEqual(top[0]['codigo'], 'E01')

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
