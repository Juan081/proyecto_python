import unittest
from servicios import estudiante_servicio


class PruebaEstudiantes(unittest.TestCase):
    def setUp(self):
        estudiante_servicio.estudiantes.clear()

    def test_registrar_estudiante(self):
        datos = {
            "codigo": "A001",
            "nombres": "Ana",
            "apellidos": "Pérez",
            "carrera": "Ingeniería de Sistemas"
        }
        correcto, _ = estudiante_servicio.registrar_estudiante(datos)
        self.assertTrue(correcto)
        self.assertEqual(len(estudiante_servicio.listar_estudiantes()), 1)

    def test_no_permitir_codigo_duplicado(self):
        datos = {
            "codigo": "A001",
            "nombres": "Ana",
            "apellidos": "Pérez",
            "carrera": "Ingeniería de Sistemas"
        }
        estudiante_servicio.registrar_estudiante(datos)
        correcto, _ = estudiante_servicio.registrar_estudiante(datos)
        self.assertFalse(correcto)


if __name__ == "__main__":
    unittest.main()
