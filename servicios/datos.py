from contextlib import contextmanager
import sqlite3
from pathlib import Path
import numpy as np
from modelos import Estudiante, Curso, Calificacion, Asistencia

BASE_DIR = Path(__file__).resolve().parent.parent
RUTA_ESQUEMA = BASE_DIR / 'base_datos.sql'
RUTA_BD = BASE_DIR / 'rendimiento_academico.db'

# Vector de ponderaciones para cálculo con NumPy (Semana 16): P1 30%, P2 30%, Examen 40%
PESOS_EVALUACION = np.array([0.30, 0.30, 0.40], dtype=float)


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


def configurar_bd(nueva_ruta):
    global RUTA_BD
    RUTA_BD = Path(nueva_ruta)
    inicializar_bd()


def limpiar_todo():
    with conectar() as conn:
        conn.execute('DELETE FROM asistencias;')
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
            'SELECT id, codigo_estudiante, codigo_curso, nota1, nota2, examen, promedio, estado '
            'FROM calificaciones ORDER BY id'
        ).fetchall()
    return [dict(f) for f in filas]


def obtener_asistencias():
    with conectar() as conn:
        filas = conn.execute(
            'SELECT id, codigo_estudiante, codigo_curso, fecha, estado FROM asistencias ORDER BY id'
        ).fetchall()
    return [dict(f) for f in filas]


def registrar_estudiante(d):
    est = Estudiante(
        d['codigo'],
        d['nombres'],
        d['apellidos'],
        d.get('carrera', ''),
    )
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


def registrar_calificacion(d):
    ce, cc = d['codigo_estudiante'].strip(), d['codigo_curso'].strip()
    with conectar() as conn:
        if not conn.execute('SELECT 1 FROM estudiantes WHERE codigo = ?', (ce,)).fetchone():
            return False, 'Registra primero al estudiante.'
        if not conn.execute('SELECT 1 FROM cursos WHERE codigo = ?', (cc,)).fetchone():
            return False, 'Registra primero el curso.'
        try:
            vector_notas = np.array([float(d['nota1']), float(d['nota2']), float(d['examen'])], dtype=float)
        except (ValueError, TypeError):
            return False, 'Las notas deben ser números.'
        if not np.all(np.isfinite(vector_notas)) or np.any((vector_notas < 0) | (vector_notas > 20)):
            return False, 'Las notas deben estar entre 0 y 20.'
        promedio = round(float(np.dot(vector_notas, PESOS_EVALUACION)), 2)
        cal = Calificacion(ce, cc, vector_notas[0], vector_notas[1], vector_notas[2], promedio)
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


def eliminar_por_indice(tipo, indice):
    mapa = {
        'estudiante': (obtener_estudiantes, 'estudiantes', 'codigo'),
        'curso': (obtener_cursos, 'cursos', 'codigo'),
        'calificacion': (obtener_calificaciones, 'calificaciones', 'id'),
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
    presencias = np.array([f['estado'] in ('Asistió', 'Tardanza') for f in filas], dtype=float)
    return round(float(np.mean(presencias) * 100), 2)


# Inicializa automáticamente el archivo SQLite al cargar el módulo
inicializar_bd()
