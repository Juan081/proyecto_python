# Sistema de Análisis de Rendimiento Académico

Aplicación de escritorio en Python con Tkinter, Programación Orientada a Objetos con Herencia, análisis estadístico con **NumPy** y base de datos SQL local (**SQLite**).

## Requisitos e instalación
```powershell
pip install -r requirements.txt
```

## Ejecutar
Abre esta carpeta en Visual Studio Code y ejecuta `python main.py` (o `py main.py` en Windows).

## Orden de uso
1. Registrar estudiantes.
2. Registrar cursos.
3. Registrar calificaciones.
4. Registrar asistencias.
5. Consultar Análisis académico.

## Temas aplicados
- **Programación Funcional (Unidad 1):** Uso de `map()`, `filter()`, `reduce()`, funciones de orden superior y expresiones `lambda` en `servicios/analisis_funcional.py`.
- **POO y Herencia (Semana 15):** Clases base `Persona` y `RegistroAcademico` en `modelos/entidades.py` (`Estudiante`, `Docente`, `Curso`, `Calificacion`, `Evaluacion`, `Asistencia`) y `VistaBase` en `vistas/modulos.py`.
- **Ciencia de Datos con NumPy (Semana 16):** Cálculo matricial/vectorizado de promedios ponderados (`np.dot`) e indicadores estadísticos (`np.mean`, `np.median`, `np.std`, `np.max`, `np.min`).
- **Persistencia SQL:** Esquema `base_datos.sql` y archivo `rendimiento_academico.db` (SQLite3).

## Pruebas
`python -m unittest discover -s pruebas -v`
