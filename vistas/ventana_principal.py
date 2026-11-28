import tkinter as tk
from vistas.estilos import PALETA, FUENTES, centrar_ventana, configurar_estilos_ttk
from vistas.modulos import VistaInicio, VistaModulo, VistaAnalisis


class AplicacionAcademica:
    """Ventana principal unificada con barra de navegación lateral y transición limpia de vistas."""

    ITEMS_MENU = [
        ('inicio', '  Panel General'),
        ('estudiante', '  Estudiantes'),
        ('curso', '  Cursos'),
        ('calificacion', '  Calificaciones'),
        ('asistencia', '  Asistencias'),
        ('analisis', '  Análisis Académico'),
    ]

    def __init__(self, root):
        self.root = root
        self.root.title('Sistema de Análisis de Rendimiento Académico')
        self.root.minsize(1060, 650)
        self.root.configure(bg=PALETA['fondo_app'])
        configurar_estilos_ttk(self.root)
        centrar_ventana(self.root, 1200, 720)

        # Contenedor raíz en dos columnas: Sidebar fijo + Área dinámica
        self.sidebar = tk.Frame(self.root, bg=PALETA['sidebar_bg'], width=245)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)

        self.area_principal = tk.Frame(self.root, bg=PALETA['fondo_app'])
        self.area_principal.pack(side='left', fill='both', expand=True)

        self._construir_sidebar()
        self._inicializar_vistas()
        self.mostrar_vista('inicio')

    def _construir_sidebar(self):
        marca = tk.Frame(self.sidebar, bg=PALETA['sidebar_bg'], padx=20, pady=24)
        marca.pack(fill='x')
        tk.Label(
            marca,
            text='SRA · UTP',
            font=('Segoe UI', 16, 'bold'),
            bg=PALETA['sidebar_bg'],
            fg='#FFFFFF',
            anchor='w',
        ).pack(fill='x')
        tk.Label(
            marca,
            text='Gestión y Análisis Académico',
            font=('Segoe UI', 9),
            bg=PALETA['sidebar_bg'],
            fg='#94A3B8',
            anchor='w',
        ).pack(fill='x', pady=(2, 0))

        tk.Frame(self.sidebar, bg='#1E293B', height=1).pack(fill='x', padx=16, pady=(0, 14))

        tk.Label(
            self.sidebar,
            text='MÓDULOS DEL SISTEMA',
            font=('Segoe UI', 8, 'bold'),
            bg=PALETA['sidebar_bg'],
            fg='#64748B',
            anchor='w',
            padx=22,
        ).pack(fill='x', pady=(0, 6))

        self.botones_nav = {}
        for clave, texto in self.ITEMS_MENU:
            btn = tk.Button(
                self.sidebar,
                text=texto,
                command=lambda k=clave: self.mostrar_vista(k),
                font=FUENTES['menu'],
                bg=PALETA['sidebar_bg'],
                fg=PALETA['sidebar_texto'],
                activebackground=PALETA['sidebar_activo'],
                activeforeground=PALETA['sidebar_blanco'],
                relief='flat',
                bd=0,
                anchor='w',
                padx=20,
                pady=11,
                cursor='hand2',
            )
            btn.pack(fill='x', padx=12, pady=2)
            btn.bind('<Enter>', lambda e, k=clave: self._hover_menu(k, True))
            btn.bind('<Leave>', lambda e, k=clave: self._hover_menu(k, False))
            self.botones_nav[clave] = btn

        # Pie del menú lateral con indicador de base de datos activa
        pie = tk.Frame(self.sidebar, bg='#0B1120', padx=16, pady=14)
        pie.pack(side='bottom', fill='x')
        tk.Label(
            pie,
            text='● Base SQL Activa',
            font=('Segoe UI', 9, 'bold'),
            bg='#0B1120',
            fg='#22C55E',
            anchor='w',
        ).pack(fill='x')
        tk.Label(
            pie,
            text='rendimiento_academico.db',
            font=('Consolas', 8),
            bg='#0B1120',
            fg='#94A3B8',
            anchor='w',
        ).pack(fill='x', pady=(2, 0))

    def _hover_menu(self, clave, entrando):
        if getattr(self, 'vista_activa', None) == clave:
            return
        self.botones_nav[clave].configure(
            bg=PALETA['sidebar_hover'] if entrando else PALETA['sidebar_bg'],
            fg='#FFFFFF' if entrando else PALETA['sidebar_texto'],
        )

    def _inicializar_vistas(self):
        self.vistas = {
            'inicio': VistaInicio(self.area_principal, self.mostrar_vista),
            'estudiante': VistaModulo(self.area_principal, 'estudiante', 'Gestión de Estudiantes'),
            'curso': VistaModulo(self.area_principal, 'curso', 'Gestión de Cursos'),
            'calificacion': VistaModulo(self.area_principal, 'calificacion', 'Registro de Calificaciones'),
            'asistencia': VistaModulo(self.area_principal, 'asistencia', 'Control de Asistencias'),
            'analisis': VistaAnalisis(self.area_principal),
        }
        self.vista_activa = None

    def mostrar_vista(self, clave):
        if self.vista_activa and self.vista_activa in self.vistas:
            self.vistas[self.vista_activa].pack_forget()

        self.vista_activa = clave
        for k, btn in self.botones_nav.items():
            if k == clave:
                btn.configure(bg=PALETA['sidebar_activo'], fg=PALETA['sidebar_blanco'])
            else:
                btn.configure(bg=PALETA['sidebar_bg'], fg=PALETA['sidebar_texto'])

        vista = self.vistas[clave]
        vista.refrescar()
        vista.pack(fill='both', expand=True)


def iniciar_aplicacion():
    root = tk.Tk()
    AplicacionAcademica(root)
    root.mainloop()
