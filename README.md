# Sistema de Análisis de Rendimiento Académico

Proyecto académico desarrollado exclusivamente en Python.

## Requisitos
- Python 3.10 o superior (recomendado).
- Visual Studio Code.
- Extensión Python de Microsoft en VS Code.

## Ejecutar
Desde la terminal, en la carpeta principal:

```bash
python main.py
```

En Windows también puedes usar:

```bash
py main.py
```

## Ejecutar pruebas

```bash
python -m unittest discover -s pruebas -v
```

## Almacenamiento
Esta versión utiliza listas y diccionarios en memoria. Los datos se pierden al cerrar el programa.

## Estado inicial
- Ventana principal.
- Módulo de estudiantes: registrar, listar, buscar y eliminar.
- Validación de campos obligatorios y código duplicado.
- Pruebas básicas con unittest.

Los módulos de cursos, calificaciones, asistencias y análisis se implementarán en las siguientes etapas.
