from contextlib import contextmanager
import math
import os
import shutil
import sqlite3
import sys
from pathlib import Path
try:
    import numpy as np
except ImportError:
    np = None
from modelos import Estudiante, Curso, Calificacion, Evaluacion, Asistencia

if getattr(sys, 'frozen', False):
    RECURSOS_DIR = Path(getattr(sys, '_MEIPASS', Path(sys.executable).resolve().parent))
    DATOS_DIR = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'SistemaRendimientoAcademico'
    DATOS_DIR.mkdir(parents=True, exist_ok=True)
    RUTA_ESQUEMA = RECURSOS_DIR / 'base_datos.sql'
    RUTA_BD = DATOS_DIR / 'rendimiento_academico.db'
    _bd_semilla = RECURSOS_DIR / 'rendimiento_academico.db'
    if not RUTA_BD.exists() and _bd_semilla.exists():
        shutil.copy2(_bd_semilla, RUTA_BD)
else:
    BASE_DIR = Path(__file__).resolve().parent.parent
    RUTA_ESQUEMA = BASE_DIR / 'base_datos.sql'
    RUTA_BD = BASE_DIR / 'rendimiento_academico.db'

# Vector de ponderaciones estándar para cálculo con NumPy (Semana 16): P1 30%, P2 30%, Examen 40%
PESOS_EVALUACION = np.array([0.30, 0.30, 0.40], dtype=float) if np is not None else (0.30, 0.30, 0.40)

# Catálogo académico de tipos de evaluación y sus pesos sugeridos (%)
TIPOS_EVALUACION_SUGERIDOS = {
    'Práctica 1': 30.0,
    'Práctica 2': 30.0,
    'Práctica 3': 20.0,
    'Participación': 10.0,
    'Laboratorio': 20.0,
    'Examen Parcial': 25.0,
    'Proyecto Final': 40.0,
    'Examen Final': 40.0,
}


@contextmanager
def conectar():
    conn = sqlite3.connect(RUTA_BD)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON;')
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def inicializar_bd():
    esquema = RUTA_ESQUEMA.read_text(encoding='utf-8')
    with conectar() as conn:
        conn.executescript(esquema)
        # Migra automáticamente calificaciones previas al desglose de evaluaciones si faltaban
        cals = conn.execute(
            'SELECT codigo_estudiante, codigo_curso, nota1, nota2, examen FROM calificaciones'
        ).fetchall()
        for c in cals:
            existe = conn.execute(
                'SELECT 1 FROM evaluaciones WHERE codigo_estudiante = ? AND codigo_curso = ? LIMIT 1',
                (c['codigo_estudiante'], c['codigo_curso']),
            ).fetchone()
            if not existe:
                pares = [
                    ('Práctica 1', 30.0, c['nota1']),
                    ('Práctica 2', 30.0, c['nota2']),
                    ('Examen Final', 40.0, c['examen']),
                ]
                for tipo_ev, peso_ev, nota_ev in pares:
                    conn.execute(
                        'INSERT OR IGNORE INTO evaluaciones '
                        '(codigo_estudiante, codigo_curso, tipo_evaluacion, peso, nota) VALUES (?, ?, ?, ?, ?)',
                        (c['codigo_estudiante'], c['codigo_curso'], tipo_ev, peso_ev, nota_ev),
                    )


def configurar_bd(nueva_ruta):
    global RUTA_BD
    RUTA_BD = Path(nueva_ruta)
    inicializar_bd()


def limpiar_todo():
    with conectar() as conn:
        conn.execute('DELETE FROM asistencias;')
        conn.execute('DELETE FROM evaluaciones;')
        conn.execute('DELETE FROM calificaciones;')
        conn.execute('DELETE FROM cursos;')
        conn.execute('DELETE FROM estudiantes;')


def obtener_estudiantes():
    with conectar() as conn:
        filas = conn.execute(
            'SELECT codigo, nombres, apellidos, carrera FROM estudiantes ORDER BY rowid'
        ).fetchall()
    return [dict(f) for f in filas]


def obtener_cursos():
    with conectar() as conn:
        filas = conn.execute(
            'SELECT codigo, nombre, docente, creditos FROM cursos ORDER BY rowid'
        ).fetchall()
    return [dict(f) for f in filas]


def obtener_calificaciones():
    with conectar() as conn:
        filas = conn.execute(
            'SELECT c.id, c.codigo_estudiante, c.codigo_curso, c.nota1, c.nota2, c.examen, '
            'c.promedio, c.estado, '
            '(SELECT COUNT(*) FROM evaluaciones e WHERE e.codigo_estudiante = c.codigo_estudiante AND e.codigo_curso = c.codigo_curso) AS num_evaluaciones, '
            '(SELECT COALESCE(SUM(e.peso), 100) FROM evaluaciones e WHERE e.codigo_estudiante = c.codigo_estudiante AND e.codigo_curso = c.codigo_curso) AS peso_total '
            'FROM calificaciones c ORDER BY c.id'
        ).fetchall()
    return [dict(f) for f in filas]


def obtener_evaluaciones():
    with conectar() as conn:
        filas = conn.execute(
            'SELECT e.id, e.codigo_estudiante, e.codigo_curso, e.tipo_evaluacion, e.peso, e.nota, '
            'COALESCE(c.promedio, e.nota) AS promedio_curso, '
            'COALESCE(c.estado, CASE WHEN e.nota >= 11 THEN "Aprobado" ELSE "Desaprobado" END) AS estado '
            'FROM evaluaciones e '
            'LEFT JOIN calificaciones c '
            'ON c.codigo_estudiante = e.codigo_estudiante AND c.codigo_curso = e.codigo_curso '
            'ORDER BY e.id'
        ).fetchall()
    return [dict(f) for f in filas]


def obtener_asistencias():
    with conectar() as conn:
        filas = conn.execute(
            'SELECT id, codigo_estudiante, codigo_curso, fecha, estado FROM asistencias ORDER BY fecha DESC, id DESC'
        ).fetchall()
    return [dict(f) for f in filas]


def registrar_estudiante(d):
    est = Estudiante(d['codigo'], d['nombres'], d['apellidos'], d.get('carrera', ''))
    if not est.codigo or not est.nombres or not est.apellidos:
        return False, 'Código, nombres y apellidos son obligatorios.'
    try:
        with conectar() as conn:
            conn.execute(
                'INSERT INTO estudiantes (codigo, nombres, apellidos, carrera) VALUES (?, ?, ?, ?)',
                (est.codigo, est.nombres, est.apellidos, est.carrera),
            )
    except sqlite3.IntegrityError:
        return False, 'El código de estudiante ya existe.'
    return True, 'Estudiante registrado correctamente.'


def actualizar_estudiante(d):
    est = Estudiante(
        codigo=d['codigo'],
        nombres=d['nombres'],
        apellidos=d['apellidos'],
        carrera=d.get('carrera', ''),
    )
    if not est.codigo or not est.nombres or not est.apellidos:
        return False, 'Código, nombres y apellidos son obligatorios.'
    with conectar() as conn:
        cur = conn.execute(
            'UPDATE estudiantes SET nombres = ?, apellidos = ?, carrera = ? WHERE codigo = ?',
            (est.nombres, est.apellidos, est.carrera, est.codigo),
        )
        if cur.rowcount == 0:
            return False, 'No existe un estudiante con ese código para actualizar.'
    return True, 'Datos del estudiante actualizados correctamente.'


def registrar_curso(d):
    codigo, nombre = d['codigo'].strip(), d['nombre'].strip()
    if not codigo or not nombre:
        return False, 'Código y nombre del curso son obligatorios.'
    try:
        creditos = int(d['creditos'])
        if creditos <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return False, 'Los créditos deben ser un entero mayor que cero.'
    cur = Curso(codigo, nombre, d.get('docente', ''), creditos)
    try:
        with conectar() as conn:
            conn.execute(
                'INSERT INTO cursos (codigo, nombre, docente, creditos) VALUES (?, ?, ?, ?)',
                (cur.codigo, cur.nombre, cur.docente, cur.creditos),
            )
    except sqlite3.IntegrityError:
        return False, 'El código del curso ya existe.'
    return True, 'Curso registrado correctamente.'


def actualizar_curso(d):
    codigo, nombre = d['codigo'].strip(), d['nombre'].strip()
    if not codigo or not nombre:
        return False, 'Código y nombre del curso son obligatorios.'
    try:
        creditos = int(d['creditos'])
        if creditos <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return False, 'Los créditos deben ser un entero mayor que cero.'
    cur_obj = Curso(codigo=codigo, nombre=nombre, docente=d.get('docente', ''), creditos=creditos)
    with conectar() as conn:
        cur = conn.execute(
            'UPDATE cursos SET nombre = ?, docente = ?, creditos = ? WHERE codigo = ?',
            (cur_obj.nombre, cur_obj.docente, cur_obj.creditos, cur_obj.codigo),
        )
        if cur.rowcount == 0:
            return False, 'No existe un curso con ese código para actualizar.'
    return True, 'Curso actualizado correctamente.'


def _recalcular_consolidado_curso(conn, ce, cc):
    """Recalcula con NumPy el promedio ponderado del curso a partir de todas sus evaluaciones."""
    filas = conn.execute(
        'SELECT tipo_evaluacion, peso, nota FROM evaluaciones '
        'WHERE codigo_estudiante = ? AND codigo_curso = ? ORDER BY id',
        (ce, cc),
    ).fetchall()
    if not filas:
        conn.execute(
            'DELETE FROM calificaciones WHERE codigo_estudiante = ? AND codigo_curso = ?',
            (ce, cc),
        )
        return None

    if np is not None:
        notas = np.array([f['nota'] for f in filas], dtype=float)
        pesos = np.array([f['peso'] for f in filas], dtype=float)
        suma_pesos = float(np.sum(pesos))
        promedio = round(float(np.dot(notas, pesos) / suma_pesos), 2) if suma_pesos > 0 else round(float(np.mean(notas)), 2)
    else:
        suma_pesos = sum(float(f['peso']) for f in filas)
        promedio = round(sum(float(f['nota']) * float(f['peso']) for f in filas) / suma_pesos, 2)

    por_tipo = {f['tipo_evaluacion'].lower(): float(f['nota']) for f in filas}
    n1 = por_tipo.get('práctica 1', por_tipo.get('practica 1', float(filas[0]['nota'])))
    n2 = por_tipo.get('práctica 2', por_tipo.get('practica 2', float(filas[min(1, len(filas) - 1)]['nota'])))
    ex = por_tipo.get(
        'examen final',
        por_tipo.get('proyecto final', por_tipo.get('examen parcial', float(filas[-1]['nota']))),
    )
    cal = Calificacion(ce, cc, n1, n2, ex, promedio)
    conn.execute(
        '''
        INSERT INTO calificaciones (codigo_estudiante, codigo_curso, nota1, nota2, examen, promedio, estado)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(codigo_estudiante, codigo_curso) DO UPDATE SET
            nota1 = excluded.nota1,
            nota2 = excluded.nota2,
            examen = excluded.examen,
            promedio = excluded.promedio,
            estado = excluded.estado
        ''',
        (cal.codigo_estudiante, cal.codigo_curso, cal.nota1, cal.nota2, cal.examen, cal.promedio, cal.estado),
    )
    return cal.promedio


def registrar_evaluacion(d):
    """Registra o actualiza cualquier tipo de examen/evaluación con su peso porcentual."""
    ce = d['codigo_estudiante'].strip()
    cc = d['codigo_curso'].strip()
    tipo_ev = d.get('tipo_evaluacion', '').strip()
    if not tipo_ev:
        return False, 'Indica el tipo de evaluación (ej. Práctica 1, Examen Parcial, Laboratorio).'
    try:
        peso = float(d.get('peso', 0))
        nota = float(d.get('nota', -1))
    except (ValueError, TypeError):
        return False, 'El peso (%) y la nota deben ser valores numéricos.'
    if not math.isfinite(peso) or peso <= 0 or peso > 100:
        return False, 'El peso debe estar entre 1% y 100%.'
    if not math.isfinite(nota) or nota < 0 or nota > 20:
        return False, 'La nota debe estar en la escala de 0 a 20.'

    ev = Evaluacion(ce, cc, tipo_ev, peso, nota)
    with conectar() as conn:
        if not conn.execute('SELECT 1 FROM estudiantes WHERE codigo = ?', (ev.codigo_estudiante,)).fetchone():
            return False, 'Registra primero al estudiante.'
        if not conn.execute('SELECT 1 FROM cursos WHERE codigo = ?', (ev.codigo_curso,)).fetchone():
            return False, 'Registra primero el curso.'
        conn.execute(
            '''
            INSERT INTO evaluaciones (codigo_estudiante, codigo_curso, tipo_evaluacion, peso, nota)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(codigo_estudiante, codigo_curso, tipo_evaluacion) DO UPDATE SET
                peso = excluded.peso,
                nota = excluded.nota
            ''',
            (ev.codigo_estudiante, ev.codigo_curso, ev.tipo_evaluacion, ev.peso, ev.nota),
        )
        prom_curso = _recalcular_consolidado_curso(conn, ev.codigo_estudiante, ev.codigo_curso)
    return True, f'{ev.tipo_evaluacion} guardada ({ev.nota}). Promedio actual en el curso: {prom_curso:.2f}.'


def registrar_calificacion(d):
    """Soporta tanto evaluación flexible (tipo_evaluacion/peso/nota) como registro clásico (P1/P2/Examen)."""
    if 'tipo_evaluacion' in d:
        return registrar_evaluacion(d)

    ce, cc = d['codigo_estudiante'].strip(), d['codigo_curso'].strip()
    with conectar() as conn:
        if not conn.execute('SELECT 1 FROM estudiantes WHERE codigo = ?', (ce,)).fetchone():
            return False, 'Registra primero al estudiante.'
        if not conn.execute('SELECT 1 FROM cursos WHERE codigo = ?', (cc,)).fetchone():
            return False, 'Registra primero el curso.'
        try:
            n1, n2, ex = float(d['nota1']), float(d['nota2']), float(d['examen'])
        except (ValueError, TypeError):
            return False, 'Las notas deben ser números.'
        if np is not None:
            vector_notas = np.array([n1, n2, ex], dtype=float)
            if not np.all(np.isfinite(vector_notas)) or np.any((vector_notas < 0) | (vector_notas > 20)):
                return False, 'Las notas deben estar entre 0 y 20.'
            promedio = round(float(np.dot(vector_notas, PESOS_EVALUACION)), 2)
        else:
            if any(not math.isfinite(x) or x < 0 or x > 20 for x in (n1, n2, ex)):
                return False, 'Las notas deben estar entre 0 y 20.'
            promedio = round(n1 * 0.30 + n2 * 0.30 + ex * 0.40, 2)

        for tipo_ev, peso_ev, nota_ev in (
            ('Práctica 1', 30.0, n1),
            ('Práctica 2', 30.0, n2),
            ('Examen Final', 40.0, ex),
        ):
            conn.execute(
                '''
                INSERT INTO evaluaciones (codigo_estudiante, codigo_curso, tipo_evaluacion, peso, nota)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(codigo_estudiante, codigo_curso, tipo_evaluacion) DO UPDATE SET
                    peso = excluded.peso,
                    nota = excluded.nota
                ''',
                (ce, cc, tipo_ev, peso_ev, nota_ev),
            )
        cal = Calificacion(ce, cc, n1, n2, ex, promedio)
        conn.execute(
            '''
            INSERT INTO calificaciones (codigo_estudiante, codigo_curso, nota1, nota2, examen, promedio, estado)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(codigo_estudiante, codigo_curso) DO UPDATE SET
                nota1 = excluded.nota1,
                nota2 = excluded.nota2,
                examen = excluded.examen,
                promedio = excluded.promedio,
                estado = excluded.estado
            ''',
            (cal.codigo_estudiante, cal.codigo_curso, cal.nota1, cal.nota2, cal.examen, cal.promedio, cal.estado),
        )
    return True, f'Calificación guardada. Promedio: {cal.promedio}.'


def registrar_asistencia(d):
    asis = Asistencia(d['codigo_estudiante'], d['codigo_curso'], d['fecha'], d['estado'])
    if not asis.fecha:
        return False, 'La fecha es obligatoria.'
    if asis.estado not in ('Asistió', 'Tardanza', 'Falta'):
        return False, 'Selecciona un estado válido.'
    with conectar() as conn:
        if not conn.execute('SELECT 1 FROM estudiantes WHERE codigo = ?', (asis.codigo_estudiante,)).fetchone():
            return False, 'Registra primero al estudiante.'
        if not conn.execute('SELECT 1 FROM cursos WHERE codigo = ?', (asis.codigo_curso,)).fetchone():
            return False, 'Registra primero el curso.'
        try:
            conn.execute(
                'INSERT INTO asistencias (codigo_estudiante, codigo_curso, fecha, estado) VALUES (?, ?, ?, ?)',
                (asis.codigo_estudiante, asis.codigo_curso, asis.fecha, asis.estado),
            )
        except sqlite3.IntegrityError:
            return False, 'Ya existe asistencia para ese estudiante, curso y fecha.'
    return True, 'Asistencia registrada correctamente.'


def actualizar_asistencia(d):
    asis = Asistencia(
        codigo_estudiante=d['codigo_estudiante'],
        codigo_curso=d['codigo_curso'],
        fecha=d['fecha'],
        estado=d['estado'],
    )
    if not asis.fecha:
        return False, 'La fecha es obligatoria.'
    if asis.estado not in ('Asistió', 'Tardanza', 'Falta'):
        return False, 'Selecciona un estado válido.'
    with conectar() as conn:
        cur = conn.execute(
            'UPDATE asistencias SET estado = ? WHERE codigo_estudiante = ? AND codigo_curso = ? AND fecha = ?',
            (asis.estado, asis.codigo_estudiante, asis.codigo_curso, asis.fecha),
        )
        if cur.rowcount == 0:
            return registrar_asistencia(d)
    return True, 'Asistencia actualizada correctamente.'


def obtener_lista_diaria(codigo_curso, fecha):
    """Obtiene la nómina completa de estudiantes con su estado de asistencia para una fecha y curso."""
    cc, f_str = codigo_curso.strip(), fecha.strip()
    estudiantes = obtener_estudiantes()
    with conectar() as conn:
        guardados = {
            r['codigo_estudiante']: r['estado']
            for r in conn.execute(
                'SELECT codigo_estudiante, estado FROM asistencias WHERE codigo_curso = ? AND fecha = ?',
                (cc, f_str),
            ).fetchall()
        }
    resultado = []
    for e in estudiantes:
        cod = e['codigo']
        ya_guardado = cod in guardados
        resultado.append({
            'codigo_estudiante': cod,
            'estudiante': f"{e['nombres']} {e['apellidos']}",
            'carrera': e['carrera'],
            'codigo_curso': cc,
            'fecha': f_str,
            'estado': guardados.get(cod, 'Asistió'),
            'registrado': 'Guardado' if ya_guardado else 'Por guardar',
        })
    return resultado


def guardar_lista_diaria(codigo_curso, fecha, items_estado):
    """Guarda o actualiza en bloque la asistencia del día para todos los estudiantes de la lista."""
    cc, f_str = codigo_curso.strip(), fecha.strip()
    if not cc:
        return False, 'Selecciona primero un curso.'
    if not f_str:
        return False, 'Indica una fecha válida (AAAA-MM-DD).'
    if not items_estado:
        return False, 'No hay estudiantes registrados para pasar lista.'

    with conectar() as conn:
        if not conn.execute('SELECT 1 FROM cursos WHERE codigo = ?', (cc,)).fetchone():
            return False, 'Selecciona un curso existente.'
        for item in items_estado:
            ce = item['codigo_estudiante'].strip()
            est_val = item['estado'].strip()
            if est_val not in ('Asistió', 'Tardanza', 'Falta'):
                est_val = 'Asistió'
            conn.execute(
                '''
                INSERT INTO asistencias (codigo_estudiante, codigo_curso, fecha, estado)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(codigo_estudiante, codigo_curso, fecha) DO UPDATE SET
                    estado = excluded.estado
                ''',
                (ce, cc, f_str, est_val),
            )
    return True, f'Asistencia del día {f_str} guardada ({len(items_estado)} estudiantes en {cc}).'


def eliminar_por_indice(tipo, indice):
    if tipo == 'evaluacion':
        registros = obtener_evaluaciones()
        if 0 <= indice < len(registros):
            reg = registros[indice]
            with conectar() as conn:
                cur = conn.execute('DELETE FROM evaluaciones WHERE id = ?', (reg['id'],))
                _recalcular_consolidado_curso(conn, reg['codigo_estudiante'], reg['codigo_curso'])
                return cur.rowcount > 0
        return False

    if tipo == 'calificacion':
        registros = obtener_calificaciones()
        if 0 <= indice < len(registros):
            reg = registros[indice]
            with conectar() as conn:
                conn.execute(
                    'DELETE FROM evaluaciones WHERE codigo_estudiante = ? AND codigo_curso = ?',
                    (reg['codigo_estudiante'], reg['codigo_curso']),
                )
                cur = conn.execute('DELETE FROM calificaciones WHERE id = ?', (reg['id'],))
                return cur.rowcount > 0
        return False

    mapa = {
        'estudiante': (obtener_estudiantes, 'estudiantes', 'codigo'),
        'curso': (obtener_cursos, 'cursos', 'codigo'),
        'asistencia': (obtener_asistencias, 'asistencias', 'id'),
    }
    if tipo not in mapa:
        return False
    obtener_fn, tabla, pk = mapa[tipo]
    registros = obtener_fn()
    if 0 <= indice < len(registros):
        valor_pk = registros[indice][pk]
        with conectar() as conn:
            cur = conn.execute(f'DELETE FROM {tabla} WHERE {pk} = ?', (valor_pk,))
            return cur.rowcount > 0
    return False


def porcentaje_asistencia(codigo):
    with conectar() as conn:
        filas = conn.execute(
            'SELECT estado FROM asistencias WHERE codigo_estudiante = ?', (codigo,)
        ).fetchall()
    if not filas:
        return 0.0
    if np is not None:
        presencias = np.array([f['estado'] in ('Asistió', 'Tardanza') for f in filas], dtype=float)
        return round(float(np.mean(presencias) * 100), 2)
    presentes = sum(1 for f in filas if f['estado'] in ('Asistió', 'Tardanza'))
    return round(presentes / len(filas) * 100, 2)


def cargar_datos_demo():
    """Inserta 20 estudiantes, cursos, calificaciones y asistencias realistas en SQLite."""
    estudiantes_demo = [
        {'codigo': 'U202401', 'nombres': 'Valeria', 'apellidos': 'Mendoza Ríos', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202402', 'nombres': 'Mateo', 'apellidos': 'Quispe Paredes', 'carrera': 'Ingeniería de Sistemas'},
        {'codigo': 'U202403', 'nombres': 'Camila', 'apellidos': 'Salazar Rojas', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202404', 'nombres': 'Diego', 'apellidos': 'Vargas Huamán', 'carrera': 'Ingeniería de Sistemas'},
        {'codigo': 'U202405', 'nombres': 'Lucía', 'apellidos': 'Fernández Castro', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202406', 'nombres': 'Sebastián', 'apellidos': 'Ramos Chávez', 'carrera': 'Ingeniería de Sistemas'},
        {'codigo': 'U202407', 'nombres': 'Mariana', 'apellidos': 'Flores Delgado', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202408', 'nombres': 'Alejandro', 'apellidos': 'Cruz Morales', 'carrera': 'Ingeniería de Sistemas'},
        {'codigo': 'U202409', 'nombres': 'Fernanda', 'apellidos': 'Aguilar León', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202410', 'nombres': 'Gabriel', 'apellidos': 'Ortiz Herrera', 'carrera': 'Ingeniería de Sistemas'},
        {'codigo': 'U202411', 'nombres': 'Daniela', 'apellidos': 'Peña Navarro', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202412', 'nombres': 'Joaquín', 'apellidos': 'Silva Cabrera', 'carrera': 'Ingeniería de Sistemas'},
        {'codigo': 'U202413', 'nombres': 'Renata', 'apellidos': 'Campos Medina', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202414', 'nombres': 'Nicolás', 'apellidos': 'Reyes Gutiérrez', 'carrera': 'Ingeniería de Sistemas'},
        {'codigo': 'U202415', 'nombres': 'Antonella', 'apellidos': 'Vega Ponce', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202416', 'nombres': 'Rodrigo', 'apellidos': 'Paredes Soto', 'carrera': 'Ingeniería de Sistemas'},
        {'codigo': 'U202417', 'nombres': 'Ximena', 'apellidos': 'Cárdenas Díaz', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202418', 'nombres': 'Adrián', 'apellidos': 'Espinoza Ruiz', 'carrera': 'Ingeniería de Sistemas'},
        {'codigo': 'U202419', 'nombres': 'Andrea', 'apellidos': 'Bustamante Vera', 'carrera': 'Ingeniería de Software'},
        {'codigo': 'U202420', 'nombres': 'Emilio', 'apellidos': 'Montoya Bravo', 'carrera': 'Ingeniería de Sistemas'},
    ]
    cursos_demo = [
        {'codigo': 'SI68', 'nombre': 'Lenguajes de Programación', 'docente': 'Ing. Carlos Ramírez', 'creditos': '2'},
        {'codigo': 'SI72', 'nombre': 'Base de Datos Avanzada', 'docente': 'Mg. Elena Torres', 'creditos': '4'},
        {'codigo': 'SI80', 'nombre': 'Algoritmos y Estructuras', 'docente': 'Ing. Marco Lozano', 'creditos': '4'},
        {'codigo': 'SI85', 'nombre': 'Ingeniería de Software', 'docente': 'Mg. Patricia Guevara', 'creditos': '4'},
        {'codigo': 'SI91', 'nombre': 'Inteligencia Artificial', 'docente': 'Dr. Roberto Sánchez', 'creditos': '3'},
        {'codigo': 'SI64', 'nombre': 'Arquitectura de Computadoras', 'docente': 'Ing. Jorge Medina', 'creditos': '3'},
    ]
    calificaciones_demo = [
        {'codigo_estudiante': 'U202401', 'codigo_curso': 'SI68', 'nota1': '17', 'nota2': '18', 'examen': '19'},
        {'codigo_estudiante': 'U202401', 'codigo_curso': 'SI72', 'nota1': '16', 'nota2': '15', 'examen': '17'},
        {'codigo_estudiante': 'U202402', 'codigo_curso': 'SI68', 'nota1': '13', 'nota2': '14', 'examen': '15'},
        {'codigo_estudiante': 'U202402', 'codigo_curso': 'SI80', 'nota1': '14', 'nota2': '12', 'examen': '13'},
        {'codigo_estudiante': 'U202403', 'codigo_curso': 'SI68', 'nota1': '09', 'nota2': '10', 'examen': '08'},
        {'codigo_estudiante': 'U202404', 'codigo_curso': 'SI80', 'nota1': '15', 'nota2': '16', 'examen': '16'},
        {'codigo_estudiante': 'U202405', 'codigo_curso': 'SI72', 'nota1': '18', 'nota2': '19', 'examen': '18'},
        {'codigo_estudiante': 'U202406', 'codigo_curso': 'SI85', 'nota1': '11', 'nota2': '12', 'examen': '11'},
        {'codigo_estudiante': 'U202407', 'codigo_curso': 'SI91', 'nota1': '16', 'nota2': '17', 'examen': '18'},
        {'codigo_estudiante': 'U202408', 'codigo_curso': 'SI64', 'nota1': '08', 'nota2': '09', 'examen': '10'},
        {'codigo_estudiante': 'U202409', 'codigo_curso': 'SI68', 'nota1': '15', 'nota2': '15', 'examen': '16'},
        {'codigo_estudiante': 'U202410', 'codigo_curso': 'SI72', 'nota1': '12', 'nota2': '13', 'examen': '14'},
        {'codigo_estudiante': 'U202411', 'codigo_curso': 'SI85', 'nota1': '19', 'nota2': '18', 'examen': '20'},
        {'codigo_estudiante': 'U202412', 'codigo_curso': 'SI80', 'nota1': '10', 'nota2': '09', 'examen': '09'},
        {'codigo_estudiante': 'U202413', 'codigo_curso': 'SI91', 'nota1': '14', 'nota2': '15', 'examen': '15'},
        {'codigo_estudiante': 'U202414', 'codigo_curso': 'SI64', 'nota1': '13', 'nota2': '12', 'examen': '14'},
        {'codigo_estudiante': 'U202415', 'codigo_curso': 'SI68', 'nota1': '17', 'nota2': '16', 'examen': '18'},
        {'codigo_estudiante': 'U202416', 'codigo_curso': 'SI72', 'nota1': '07', 'nota2': '08', 'examen': '09'},
        {'codigo_estudiante': 'U202417', 'codigo_curso': 'SI85', 'nota1': '16', 'nota2': '16', 'examen': '17'},
        {'codigo_estudiante': 'U202418', 'codigo_curso': 'SI91', 'nota1': '12', 'nota2': '11', 'examen': '13'},
        {'codigo_estudiante': 'U202419', 'codigo_curso': 'SI64', 'nota1': '15', 'nota2': '14', 'examen': '16'},
        {'codigo_estudiante': 'U202420', 'codigo_curso': 'SI80', 'nota1': '10', 'nota2': '11', 'examen': '09'},
    ]
    asistencias_demo = [
        {'codigo_estudiante': 'U202401', 'codigo_curso': 'SI68', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202401', 'codigo_curso': 'SI68', 'fecha': '2026-11-27', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202402', 'codigo_curso': 'SI68', 'fecha': '2026-11-20', 'estado': 'Tardanza'},
        {'codigo_estudiante': 'U202402', 'codigo_curso': 'SI68', 'fecha': '2026-11-27', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202403', 'codigo_curso': 'SI68', 'fecha': '2026-11-20', 'estado': 'Falta'},
        {'codigo_estudiante': 'U202403', 'codigo_curso': 'SI68', 'fecha': '2026-11-27', 'estado': 'Falta'},
        {'codigo_estudiante': 'U202404', 'codigo_curso': 'SI80', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202405', 'codigo_curso': 'SI72', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202406', 'codigo_curso': 'SI85', 'fecha': '2026-11-20', 'estado': 'Tardanza'},
        {'codigo_estudiante': 'U202407', 'codigo_curso': 'SI91', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202408', 'codigo_curso': 'SI64', 'fecha': '2026-11-20', 'estado': 'Falta'},
        {'codigo_estudiante': 'U202409', 'codigo_curso': 'SI68', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202410', 'codigo_curso': 'SI72', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202411', 'codigo_curso': 'SI85', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202412', 'codigo_curso': 'SI80', 'fecha': '2026-11-20', 'estado': 'Falta'},
        {'codigo_estudiante': 'U202413', 'codigo_curso': 'SI91', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202414', 'codigo_curso': 'SI64', 'fecha': '2026-11-20', 'estado': 'Tardanza'},
        {'codigo_estudiante': 'U202415', 'codigo_curso': 'SI68', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202416', 'codigo_curso': 'SI72', 'fecha': '2026-11-20', 'estado': 'Falta'},
        {'codigo_estudiante': 'U202417', 'codigo_curso': 'SI85', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202418', 'codigo_curso': 'SI91', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202419', 'codigo_curso': 'SI64', 'fecha': '2026-11-20', 'estado': 'Asistió'},
        {'codigo_estudiante': 'U202420', 'codigo_curso': 'SI80', 'fecha': '2026-11-20', 'estado': 'Falta'},
    ]
    for e in estudiantes_demo:
        registrar_estudiante(e)
    for c in cursos_demo:
        registrar_curso(c)
    for cal in calificaciones_demo:
        registrar_calificacion(cal)
    for a in asistencias_demo:
        registrar_asistencia(a)
    return True, 'Se cargaron 20 estudiantes, 6 cursos, calificaciones y asistencias de prueba.'


# Inicializa automáticamente el archivo SQLite al cargar el módulo
inicializar_bd()
