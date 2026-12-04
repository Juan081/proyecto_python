"""
Módulo de Programación Funcional (Unidad 1 del Sílabo).
Aplica funciones puras, expresiones lambda, map(), filter(), reduce() y funciones de orden superior.
"""
from functools import reduce


def aplicar_criterio(registros, funcion_predicado):
    """Función de orden superior que recibe un predicado como parámetro."""
    return list(filter(funcion_predicado, registros))


def extraer_promedios(calificaciones):
    """Transforma la lista de calificaciones en una lista de promedios numéricos usando map() y lambda."""
    return list(map(lambda c: round(float(c['promedio']), 2), calificaciones))


def filtrar_aprobadas(calificaciones, nota_minima=11.0):
    """Filtra las calificaciones aprobadas empleando filter() y lambda."""
    return list(filter(lambda c: float(c['promedio']) >= nota_minima, calificaciones))


def filtrar_en_riesgo(calificaciones, nota_minima=11.0):
    """Filtra las calificaciones desaprobadas o en riesgo empleando filter() y lambda."""
    return list(filter(lambda c: float(c['promedio']) < nota_minima, calificaciones))


def filtrar_destacadas(calificaciones, nota_excelencia=16.0):
    """Filtra las calificaciones sobresalientes (>= 16) usando orden superior y lambda."""
    return aplicar_criterio(calificaciones, lambda c: float(c['promedio']) >= nota_excelencia)


def formatear_estudiantes(estudiantes):
    """Genera etiquetas legibles de estudiantes mediante map() y lambda."""
    return list(
        map(
            lambda e: f"{e['codigo']} - {e['nombres']} {e['apellidos']}".strip(),
            estudiantes,
        )
    )


def promedio_funcional(valores):
    """Calcula el promedio de una secuencia de forma declarativa usando reduce() y lambda."""
    datos_limpios = list(map(lambda v: float(v), valores))
    if not datos_limpios:
        return None
    suma_total = reduce(lambda acum, x: acum + x, datos_limpios, 0.0)
    return round(suma_total / len(datos_limpios), 2)


def ranking_estudiantes(estudiantes, calificaciones, top_n=5):
    """Construye el ranking de mejores promedios combinando filter(), map(), reduce() y lambda."""
    def construir_resumen(est):
        notas_alumno = extraer_promedios(
            list(filter(lambda c: c['codigo_estudiante'] == est['codigo'], calificaciones))
        )
        return {
            'codigo': est['codigo'],
            'nombre': f"{est['nombres']} {est['apellidos']}".strip(),
            'carrera': est.get('carrera', ''),
            'promedio': promedio_funcional(notas_alumno),
        }

    con_notas = list(
        filter(
            lambda r: r['promedio'] is not None,
            map(construir_resumen, estudiantes),
        )
    )
    ordenados = sorted(con_notas, key=lambda r: r['promedio'], reverse=True)
    return ordenados[:top_n] if top_n else ordenados
