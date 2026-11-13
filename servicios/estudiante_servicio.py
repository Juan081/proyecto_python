# Lista en memoria: los registros se conservan mientras el programa esté abierto.
estudiantes = []


def registrar_estudiante(datos):
    codigo = datos["codigo"].strip()

    if not codigo or not datos["nombres"].strip() or not datos["apellidos"].strip():
        return False, "Completa el código, nombres y apellidos."

    if any(estudiante["codigo"] == codigo for estudiante in estudiantes):
        return False, "Ya existe un estudiante con ese código."

    estudiantes.append({
        "codigo": codigo,
        "nombres": datos["nombres"].strip(),
        "apellidos": datos["apellidos"].strip(),
        "carrera": datos["carrera"].strip()
    })
    return True, "Estudiante registrado correctamente."


def listar_estudiantes():
    return estudiantes


def buscar_estudiante(codigo):
    codigo = codigo.strip()
    return next(
        (estudiante for estudiante in estudiantes
         if estudiante["codigo"] == codigo),
        None
    )


def eliminar_estudiante(codigo):
    estudiante = buscar_estudiante(codigo)
    if estudiante is None:
        return False
    estudiantes.remove(estudiante)
    return True
