import math
import statistics
try:
    import numpy as np
except ImportError:
    np = None
try:
    import pandas as pd
except ImportError:
    pd = None
from modelos import Estudiante
from servicios import datos
from servicios import analisis_funcional as af
from servicios.exportador_excel import guardar_libro_excel

def tipos_evaluacion_sugeridos():
    return dict(datos.TIPOS_EVALUACION_SUGERIDOS)

def registrar(tipo, info):
    return {
        'estudiante': datos.registrar_estudiante,
        'curso': datos.registrar_curso,
        'calificacion': datos.registrar_calificacion,
        'evaluacion': datos.registrar_evaluacion,
        'asistencia': datos.registrar_asistencia,
    }[tipo](info)

def actualizar(tipo, info):
    return {
        'estudiante': datos.actualizar_estudiante,
        'curso': datos.actualizar_curso,
        'calificacion': datos.registrar_calificacion,
        'evaluacion': datos.registrar_evaluacion,
        'asistencia': datos.actualizar_asistencia,
    }[tipo](info)

def cargar_demo():
    return datos.cargar_datos_demo()

def obtener(tipo):
    return {
        'estudiante': datos.obtener_estudiantes,
        'curso': datos.obtener_cursos,
        'calificacion': datos.obtener_calificaciones,
        'evaluacion': datos.obtener_evaluaciones,
        'asistencia': datos.obtener_asistencias,
    }[tipo]()

def borrar(tipo, indice):
    return datos.eliminar_por_indice(tipo, indice)

def obtener_lista_diaria(codigo_curso, fecha):
    return datos.obtener_lista_diaria(codigo_curso, fecha)

def guardar_lista_diaria(codigo_curso, fecha, items):
    return datos.guardar_lista_diaria(codigo_curso, fecha, items)

def calcular_estadisticas_numpy(calificaciones):
    if not calificaciones:
        return None
    if np is not None:
        promedios = np.array([x['promedio'] for x in calificaciones], dtype=float)
        matriz_notas = np.array([[x['nota1'], x['nota2'], x['examen']] for x in calificaciones], dtype=float)
        prom_eval = np.round(np.mean(matriz_notas, axis=0), 2)
        p1, p2, pex = float(prom_eval[0]), float(prom_eval[1]), float(prom_eval[2])
        return {
            'promedio_general': round(float(np.mean(promedios)), 2),
            'mediana': round(float(np.median(promedios)), 2),
            'desviacion_estandar': round(float(np.std(promedios)), 2),
            'nota_maxima': round(float(np.max(promedios)), 2),
            'nota_minima': round(float(np.min(promedios)), 2),
            'promedio_p1': p1,
            'promedio_p2': p2,
            'promedio_examen': pex,
            'media_p1': p1,
            'media_p2': p2,
            'media_examen': pex,
            'aprobados': int(np.sum(promedios >= 11)),
            'desaprobados': int(np.sum(promedios < 11)),
        }
    lista_prom = [float(x['promedio']) for x in calificaciones]
    media_gen = sum(lista_prom) / len(lista_prom)
    varianza = sum((v - media_gen) ** 2 for v in lista_prom) / len(lista_prom)
    p1 = round(sum(float(x['nota1']) for x in calificaciones) / len(calificaciones), 2)
    p2 = round(sum(float(x['nota2']) for x in calificaciones) / len(calificaciones), 2)
    pex = round(sum(float(x['examen']) for x in calificaciones) / len(calificaciones), 2)
    return {
        'promedio_general': round(media_gen, 2),
        'mediana': round(float(statistics.median(lista_prom)), 2),
        'desviacion_estandar': round(math.sqrt(varianza), 2),
        'nota_maxima': round(max(lista_prom), 2),
        'nota_minima': round(min(lista_prom), 2),
        'promedio_p1': p1,
        'promedio_p2': p2,
        'promedio_examen': pex,
        'media_p1': p1,
        'media_p2': p2,
        'media_examen': pex,
        'aprobados': sum(1 for v in lista_prom if v >= 11),
        'desaprobados': sum(1 for v in lista_prom if v < 11),
    }

def promedio_por_carrera_pandas(estudiantes, calificaciones):
    if pd is None or not estudiantes or not calificaciones:
        return {}
    df_est = pd.DataFrame(estudiantes)
    df_cal = pd.DataFrame(calificaciones)
    df_est['carrera'] = df_est['carrera'].replace('', 'Sin carrera').fillna('Sin carrera')
    tabla = pd.merge(df_cal, df_est, left_on='codigo_estudiante', right_on='codigo')
    agrupado = tabla.groupby('carrera')['promedio'].mean().round(2)
    return agrupado.to_dict()

def exportar_reporte_excel(ruta_archivo, codigo_curso_asistencia=None):
    estudiantes = datos.obtener_estudiantes()
    cursos = datos.obtener_cursos()
    calificaciones = datos.obtener_calificaciones()
    evaluaciones = datos.obtener_evaluaciones()
    asistencias = datos.obtener_asistencias()

    mapa_cursos = {c['codigo']: c['nombre'] for c in cursos}
    mapa_est = {e['codigo']: f"{e['nombres']} {e['apellidos']}" for e in estudiantes}

    filas_resumen = []
    for e in estudiantes:
        cod = e['codigo']
        cals_e = [c['promedio'] for c in calificaciones if c['codigo_estudiante'] == cod]
        prom = round(sum(cals_e) / len(cals_e), 2) if cals_e else ''
        porc_asis = datos.porcentaje_asistencia(cod)
        estado = 'Sin calificaciones' if prom == '' else ('Aprobado' if prom >= 11 else 'En riesgo académico')
        filas_resumen.append([
            cod,
            e['nombres'],
            e['apellidos'],
            e['carrera'] or '—',
            prom,
            f'{porc_asis}%',
            estado,
        ])

    filas_evals = []
    for ev in evaluaciones:
        ce, cc = ev['codigo_estudiante'], ev['codigo_curso']
        filas_evals.append([
            ce,
            mapa_est.get(ce, ce),
            f"{cc} - {mapa_cursos.get(cc, cc)}",
            ev['tipo_evaluacion'],
            ev['peso'],
            ev['nota'],
            ev['promedio_curso'],
            ev['estado'],
        ])

    asis_filtradas = (
        [a for a in asistencias if a['codigo_curso'] == codigo_curso_asistencia]
        if codigo_curso_asistencia
        else asistencias
    )
    fechas_unicas = sorted({a['fecha'] for a in asis_filtradas})
    encabezados_matriz = ['Código', 'Estudiante', 'Carrera'] + fechas_unicas + ['Asistencias', 'Faltas', '% Presencia']

    indice_asis = {}
    for a in asis_filtradas:
        clave = (a['codigo_estudiante'], a['fecha'])
        indice_asis[clave] = a['estado']

    filas_matriz = []
    for e in estudiantes:
        cod = e['codigo']
        celdas_fechas = []
        presentes = 0
        faltas = 0
        total_reg = 0
        for f_dia in fechas_unicas:
            est_dia = indice_asis.get((cod, f_dia), '—')
            celdas_fechas.append(est_dia)
            if est_dia in ('Asistió', 'Tardanza'):
                presentes += 1
                total_reg += 1
            elif est_dia == 'Falta':
                faltas += 1
                total_reg += 1
        porc = round(presentes / total_reg * 100, 1) if total_reg > 0 else 0.0
        filas_matriz.append(
            [cod, f"{e['nombres']} {e['apellidos']}", e['carrera'] or '—']
            + celdas_fechas
            + [presentes, faltas, f'{porc}%']
        )

    filas_hist_asis = [
        [
            a['fecha'],
            a['codigo_curso'],
            mapa_cursos.get(a['codigo_curso'], a['codigo_curso']),
            a['codigo_estudiante'],
            mapa_est.get(a['codigo_estudiante'], a['codigo_estudiante']),
            a['estado'],
        ]
        for a in asistencias
    ]

    subtitulo_matriz = (
        f'CONTROL DE ASISTENCIA DÍA A DÍA - CURSO {codigo_curso_asistencia}'
        if codigo_curso_asistencia
        else 'CONTROL DE ASISTENCIA DÍA A DÍA (TODOS LOS CURSOS)'
    )

    hojas = [
        {
            'nombre': 'Consolidado Estudiantes',
            'titulo': 'REPORTE CONSOLIDADO DE RENDIMIENTO ACADÉMICO',
            'encabezados': ['Código', 'Nombres', 'Apellidos', 'Carrera', 'Promedio', '% Asistencia', 'Diagnóstico'],
            'filas': filas_resumen,
        },
        {
            'nombre': 'Evaluaciones y Notas',
            'titulo': 'DETALLE DE EVALUACIONES Y PROMEDIOS PONDERADOS',
            'encabezados': ['Código', 'Estudiante', 'Curso', 'Tipo Evaluación', 'Peso (%)', 'Nota', 'Prom. Curso', 'Estado'],
            'filas': filas_evals,
        },
        {
            'nombre': 'Asistencia Dia a Dia',
            'titulo': subtitulo_matriz,
            'encabezados': encabezados_matriz,
            'filas': filas_matriz,
        },
        {
            'nombre': 'Historial Asistencias',
            'titulo': 'REGISTRO DETALLADO DE ASISTENCIAS POR SESIÓN',
            'encabezados': ['Fecha', 'Cód. Curso', 'Asignatura', 'Cód. Estudiante', 'Estudiante', 'Estado'],
            'filas': filas_hist_asis,
        },
    ]
    return guardar_libro_excel(ruta_archivo, hojas)

def resumen():
    estudiantes = datos.obtener_estudiantes()
    cursos = datos.obtener_cursos()
    calificaciones = datos.obtener_calificaciones()
    evaluaciones = datos.obtener_evaluaciones()
    asistencias = datos.obtener_asistencias()

    lineas = [
        'RESUMEN DEL RENDIMIENTO ACADÉMICO',
        '=' * 46,
        f'Estudiantes: {len(estudiantes)}',
        f'Cursos: {len(cursos)}',
        f'Cursos evaluados: {len(calificaciones)} ({len(evaluaciones)} evaluaciones)',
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
            f"Promedios ref. eval.: P1={stats['promedio_p1']:.2f} | P2={stats['promedio_p2']:.2f} | Examen={stats['promedio_examen']:.2f}",
            f"Aprobados:            {stats['aprobados']}",
            f"Desaprobados:         {stats['desaprobados']}",
            '',
        ]
    else:
        lineas += ['Aún no hay calificaciones para analizar.', '']

    if calificaciones:
        aprobadas_fn = af.filtrar_aprobadas(calificaciones)
        riesgo_fn = af.filtrar_en_riesgo(calificaciones)
        destacadas_fn = af.filtrar_destacadas(calificaciones)
        top_ranking = af.ranking_estudiantes(estudiantes, calificaciones, top_n=3)
        lineas += [
            'ANÁLISIS FUNCIONAL (MAP / FILTER / LAMBDA)',
            '-' * 46,
            f'Cursos aprobados:      {len(aprobadas_fn)}',
            f'Cursos en riesgo:      {len(riesgo_fn)}',
            f'Notas destacadas >=16: {len(destacadas_fn)}',
        ]
        if top_ranking:
            podio = ' | '.join(
                map(lambda r: f"{r['codigo']} ({r['promedio']:.2f})", top_ranking)
            )
            lineas.append(f'Top rendimiento:       {podio}')
        lineas.append('')

    por_carrera = promedio_por_carrera_pandas(estudiantes, calificaciones)
    if por_carrera:
        lineas += ['PROMEDIO POR CARRERA (PANDAS)', '-' * 46]
        for carrera, prom_c in por_carrera.items():
            lineas.append(f'{carrera}: {prom_c:.2f}')
        lineas.append('')

    lineas += ['DETALLE POR ESTUDIANTE', '-' * 46]
    for e in estudiantes:
        est_obj = Estudiante(e['codigo'], e['nombres'], e['apellidos'], e['carrera'])
        notas_est = [x['promedio'] for x in calificaciones if x['codigo_estudiante'] == est_obj.codigo]
        if np is not None:
            ns = np.array(notas_est, dtype=float)
            prom = float(np.mean(ns)) if ns.size > 0 else None
        else:
            prom = (sum(notas_est) / len(notas_est)) if notas_est else None
        estado = 'Sin calificaciones' if prom is None else ('Aprobado' if prom >= 11 else 'En riesgo académico')
        ptxt = f'{prom:.2f}' if prom is not None else 'Sin datos'
        lineas += [
            est_obj.descripcion(),
            f"  Promedio: {ptxt} | Asistencia: {datos.porcentaje_asistencia(est_obj.codigo)}% | {estado}",
        ]
    return '\n'.join(lineas)
