import numpy as np
from modelos import Estudiante
from servicios import datos


def registrar(tipo, info):
    return {
        'estudiante': datos.registrar_estudiante,
        'curso': datos.registrar_curso,
        'calificacion': datos.registrar_calificacion,
        'asistencia': datos.registrar_asistencia,
    }[tipo](info)


def obtener(tipo):
    return {
        'estudiante': datos.obtener_estudiantes,
        'curso': datos.obtener_cursos,
        'calificacion': datos.obtener_calificaciones,
        'asistencia': datos.obtener_asistencias,
    }[tipo]()


def borrar(tipo, indice):
    return datos.eliminar_por_indice(tipo, indice)


def calcular_estadisticas_numpy(calificaciones):
    """Calcula indicadores estadísticos de las calificaciones utilizando arreglos de NumPy (Semana 16)."""
    if not calificaciones:
        return None
    promedios = np.array([x['promedio'] for x in calificaciones], dtype=float)
    matriz_notas = np.array([[x['nota1'], x['nota2'], x['examen']] for x in calificaciones], dtype=float)
    prom_eval = np.round(np.mean(matriz_notas, axis=0), 2)
    return {
        'promedio_general': round(float(np.mean(promedios)), 2),
        'mediana': round(float(np.median(promedios)), 2),
        'desviacion_estandar': round(float(np.std(promedios)), 2),
        'nota_maxima': round(float(np.max(promedios)), 2),
        'nota_minima': round(float(np.min(promedios)), 2),
        'promedio_p1': float(prom_eval[0]),
        'promedio_p2': float(prom_eval[1]),
        'promedio_examen': float(prom_eval[2]),
        'aprobados': int(np.sum(promedios >= 11)),
        'desaprobados': int(np.sum(promedios < 11)),
    }


def resumen():
    estudiantes = datos.obtener_estudiantes()
    cursos = datos.obtener_cursos()
    calificaciones = datos.obtener_calificaciones()
    asistencias = datos.obtener_asistencias()

    lineas = [
        'RESUMEN DEL RENDIMIENTO ACADÉMICO',
        '=' * 46,
        f'Estudiantes: {len(estudiantes)}',
        f'Cursos: {len(cursos)}',
        f'Calificaciones: {len(calificaciones)}',
        f'Registros de asistencia: {len(asistencias)}',
        '',
    ]

    stats = calcular_estadisticas_numpy(calificaciones)
    if stats:
        lineas += [
            'ESTADÍSTICAS GENERALES (NUMPY)',
            '-' * 46,
            f"Promedio general:     {stats['promedio_general']:.2f}",
            f"Mediana:              {stats['mediana']:.2f}",
            f"Desviación estándar:  {stats['desviacion_estandar']:.2f}",
            f"Nota máxima / mínima: {stats['nota_maxima']:.2f} / {stats['nota_minima']:.2f}",
            f"Promedios por eval.:  P1={stats['promedio_p1']:.2f} | P2={stats['promedio_p2']:.2f} | Examen={stats['promedio_examen']:.2f}",
            f"Aprobados:            {stats['aprobados']}",
            f"Desaprobados:         {stats['desaprobados']}",
            '',
        ]
    else:
        lineas += ['Aún no hay calificaciones para analizar.', '']

    lineas += ['DETALLE POR ESTUDIANTE', '-' * 46]
    for e in estudiantes:
        est_obj = Estudiante(e['codigo'], e['nombres'], e['apellidos'], e['carrera'])
        ns = np.array([x['promedio'] for x in calificaciones if x['codigo_estudiante'] == est_obj.codigo], dtype=float)
        prom = float(np.mean(ns)) if ns.size > 0 else None
        estado = 'Sin calificaciones' if prom is None else ('Aprobado' if prom >= 11 else 'En riesgo académico')
        ptxt = f'{prom:.2f}' if prom is not None else 'Sin datos'
        lineas += [
            est_obj.descripcion(),
            f"  Promedio: {ptxt} | Asistencia: {datos.porcentaje_asistencia(est_obj.codigo)}% | {estado}",
        ]
    return '\n'.join(lineas)
