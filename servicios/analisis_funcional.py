from functools import reduce

def aplicar_criterio(registros, funcion_predicado):
    return list(filter(funcion_predicado, registros))

def extraer_promedios(calificaciones):
    return list(map(lambda c: round(float(c['promedio']), 2), calificaciones))

def filtrar_aprobadas(calificaciones, nota_minima=11.0):
    return list(filter(lambda c: float(c['promedio']) >= nota_minima, calificaciones))

def filtrar_en_riesgo(calificaciones, nota_minima=11.0):
    return list(filter(lambda c: float(c['promedio']) < nota_minima, calificaciones))

def filtrar_destacadas(calificaciones, nota_excelencia=16.0):
    return aplicar_criterio(calificaciones, lambda c: float(c['promedio']) >= nota_excelencia)

def formatear_estudiantes(estudiantes):
    return list(
        map(
            lambda e: f"{e['codigo']} - {e['nombres']} {e['apellidos']}".strip(),
            estudiantes,
        )
    )

def promedio_funcional(valores):
    datos_limpios = list(map(lambda v: float(v), valores))
    if not datos_limpios:
        return None
    suma_total = reduce(lambda acum, x: acum + x, datos_limpios, 0.0)
    return round(suma_total / len(datos_limpios), 2)

def ranking_estudiantes(estudiantes, calificaciones, top_n=5):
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
