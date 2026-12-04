-- Esquema SQLite para el Sistema de Análisis de Rendimiento Académico
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS estudiantes (
    codigo TEXT PRIMARY KEY,
    nombres TEXT NOT NULL,
    apellidos TEXT NOT NULL,
    carrera TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS cursos (
    codigo TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    docente TEXT NOT NULL DEFAULT '',
    creditos INTEGER NOT NULL CHECK (creditos > 0)
);

CREATE TABLE IF NOT EXISTS calificaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_estudiante TEXT NOT NULL,
    codigo_curso TEXT NOT NULL,
    nota1 REAL NOT NULL CHECK (nota1 >= 0 AND nota1 <= 20),
    nota2 REAL NOT NULL CHECK (nota2 >= 0 AND nota2 <= 20),
    examen REAL NOT NULL CHECK (examen >= 0 AND examen <= 20),
    promedio REAL NOT NULL,
    estado TEXT NOT NULL,
    UNIQUE (codigo_estudiante, codigo_curso),
    FOREIGN KEY (codigo_estudiante) REFERENCES estudiantes(codigo) ON DELETE CASCADE,
    FOREIGN KEY (codigo_curso) REFERENCES cursos(codigo) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS evaluaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_estudiante TEXT NOT NULL,
    codigo_curso TEXT NOT NULL,
    tipo_evaluacion TEXT NOT NULL,
    peso REAL NOT NULL CHECK (peso > 0 AND peso <= 100),
    nota REAL NOT NULL CHECK (nota >= 0 AND nota <= 20),
    UNIQUE (codigo_estudiante, codigo_curso, tipo_evaluacion),
    FOREIGN KEY (codigo_estudiante) REFERENCES estudiantes(codigo) ON DELETE CASCADE,
    FOREIGN KEY (codigo_curso) REFERENCES cursos(codigo) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS asistencias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_estudiante TEXT NOT NULL,
    codigo_curso TEXT NOT NULL,
    fecha TEXT NOT NULL,
    estado TEXT NOT NULL CHECK (estado IN ('Asistió', 'Tardanza', 'Falta')),
    UNIQUE (codigo_estudiante, codigo_curso, fecha),
    FOREIGN KEY (codigo_estudiante) REFERENCES estudiantes(codigo) ON DELETE CASCADE,
    FOREIGN KEY (codigo_curso) REFERENCES cursos(codigo) ON DELETE CASCADE
);
