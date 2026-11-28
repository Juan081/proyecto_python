import tkinter as tk
from tkinter import ttk, messagebox
from controladores import estudiante_controlador


class VentanaEstudiantes:
    def __init__(self, ventana_padre):
        self.ventana = tk.Toplevel(ventana_padre)
        self.ventana.title("Gestión de estudiantes")
        self.ventana.configure(bg="#F4F6F9")

        # Centrar ventana
        ancho = 850
        alto = 550

        x = (self.ventana.winfo_screenwidth() - ancho) // 2
        y = (self.ventana.winfo_screenheight() - alto) // 2

        self.ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

        # Encabezado principal
        tk.Label(
            self.ventana,
            text="ADMINISTRACIÓN DE ESTUDIANTES",
            font=("Arial", 18, "bold"),
            bg="#1B324F",
            fg="white"
        ).pack(fill="x", ipady=12)

        # Formulario de estudiantes
        formulario = tk.Frame(self.ventana, bg="#F4F6F9")
        formulario.pack(pady=8)

        self.entradas = {}

        campos = [
            ("Código", "codigo"),
            ("Nombres", "nombres"),
            ("Apellidos", "apellidos"),
            ("Carrera", "carrera")
        ]

        for fila, (etiqueta, clave) in enumerate(campos):
            tk.Label(
                formulario,
                text=etiqueta,
                bg="#F4F6F9",
                font=("Arial", 10)
            ).grid(row=fila, column=0, padx=8, pady=6, sticky="w")

            entrada = tk.Entry(
                formulario,
                width=35,
                font=("Arial", 10)
            )

            entrada.grid(row=fila, column=1, padx=8, pady=6)
            self.entradas[clave] = entrada

        # Botones de acciones
        acciones = tk.Frame(self.ventana, bg="#F4F6F9")
        acciones.pack(pady=10)

        tk.Button(
            acciones,
            text="Registrar",
            width=14,
            bg="#198754",
            fg="white",
            cursor="hand2",
            command=self.registrar
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            acciones,
            text="Buscar por código",
            width=16,
            bg="#0D6EFD",
            fg="white",
            cursor="hand2",
            command=self.buscar
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            acciones,
            text="Eliminar seleccionado",
            width=20,
            bg="#DC3545",
            fg="white",
            cursor="hand2",
            command=self.eliminar
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            acciones,
            text="Limpiar",
            width=12,
            bg="#6C757D",
            fg="white",
            cursor="hand2",
            command=self.limpiar
        ).grid(row=0, column=3, padx=5)

        # Tabla de estudiantes
        columnas = ("codigo", "nombres", "apellidos", "carrera")

        self.tabla = ttk.Treeview(
            self.ventana,
            columns=columnas,
            show="headings",
            height=12
        )

        encabezados = {
            "codigo": "Código",
            "nombres": "Nombres",
            "apellidos": "Apellidos",
            "carrera": "Carrera"
        }

        anchos = {
            "codigo": 110,
            "nombres": 190,
            "apellidos": 190,
            "carrera": 250
        }

        for columna in columnas:
            self.tabla.heading(
                columna,
                text=encabezados[columna]
            )

            self.tabla.column(
                columna,
                width=anchos[columna],
                anchor="center"
            )

        # Colores alternados para las filas
        self.tabla.tag_configure("par", background="#FFFFFF")
        self.tabla.tag_configure("impar", background="#E8EEF5")

        self.tabla.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        # Contador de estudiantes
        self.contador = tk.Label(
            self.ventana,
            text="Estudiantes mostrados: 0",
            font=("Arial", 10, "bold"),
            bg="#F4F6F9",
            fg="#1B324F"
        )

        self.contador.pack(pady=8)

        self.actualizar_tabla()

    # Obtener datos del formulario
    def obtener_datos(self):
        return {
            clave: entrada.get()
            for clave, entrada in self.entradas.items()
        }

    # Registrar estudiante
    def registrar(self):
        correcto, mensaje = estudiante_controlador.registrar(
            self.obtener_datos()
        )

        if correcto:
            messagebox.showinfo("Registro", mensaje)
            self.limpiar()
            self.actualizar_tabla()
        else:
            messagebox.showwarning("Validación", mensaje)

    # Actualizar tabla de estudiantes
    def actualizar_tabla(self, registros=None):

        for item in self.tabla.get_children():
            self.tabla.delete(item)

        if registros is None:
            registros = estudiante_controlador.listar()

        for indice, estudiante in enumerate(registros):

            color = "par" if indice % 2 == 0 else "impar"

            self.tabla.insert(
                "",
                "end",
                values=(
                    estudiante["codigo"],
                    estudiante["nombres"],
                    estudiante["apellidos"],
                    estudiante["carrera"]
                ),
                tags=(color,)
            )

        # Actualizar contador
        self.contador.config(
            text=f"Estudiantes mostrados: {len(self.tabla.get_children())}"
        )

    # Buscar estudiante por código
    def buscar(self):

        codigo = self.entradas["codigo"].get().strip()

        if not codigo:
            messagebox.showwarning(
                "Búsqueda",
                "Escribe un código para buscar."
            )
            return

        estudiante = estudiante_controlador.buscar(codigo)

        if estudiante:
            self.actualizar_tabla([estudiante])
        else:
            self.actualizar_tabla([])

            messagebox.showinfo(
                "Búsqueda",
                "No se encontró el estudiante."
            )

    # Eliminar estudiante seleccionado
    def eliminar(self):

        seleccion = self.tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Eliminar",
                "Selecciona un estudiante de la tabla."
            )
            return

        valores = self.tabla.item(seleccion[0], "values")
        codigo = valores[0]

        if messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar al estudiante {codigo}?"
        ):

            if estudiante_controlador.eliminar(codigo):
                self.actualizar_tabla()
                self.limpiar()

                messagebox.showinfo(
                    "Eliminar",
                    "Estudiante eliminado."
                )

    # Limpiar formulario
    def limpiar(self):

        for entrada in self.entradas.values():
            entrada.delete(0, tk.END)

        self.actualizar_tabla()

        # Colocar el cursor en el campo código
        self.entradas["codigo"].focus_set()