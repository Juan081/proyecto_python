from servicios import estudiante_servicio


def registrar(datos):
    return estudiante_servicio.registrar_estudiante(datos)


def listar():
    return estudiante_servicio.listar_estudiantes()


def buscar(codigo):
    return estudiante_servicio.buscar_estudiante(codigo)


def eliminar(codigo):
    return estudiante_servicio.eliminar_estudiante(codigo)
