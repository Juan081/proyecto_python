from datetime import date
from pathlib import Path
import sys
import tkinter as tk
from tkinter import messagebox

RAIZ_PROYECTO = str(Path(__file__).resolve().parent.parent)
if RAIZ_PROYECTO not in sys.path:
    sys.path.insert(0, RAIZ_PROYECTO)

from controladores import sistema_controlador as ctl
from vistas.estilos import (
    PALETA,
    FUENTES,
    BotonModerno,
    centrar_ventana,
    configurar_estilos_ttk,
    dibujar_rect_redondeado,
)
from vistas.modulos import (
    VistaInicio,
    VistaModulo,
    VistaCalificaciones,
    VistaAsistencias,
    VistaAnalisis,
)


class ItemMenuLateral(tk.Canvas):
    """Botón de navegación lateral con esquinas moderadamente redondeadas (radio=7px)."""

    def __init__(self, padre, icono, texto, comando):
        super().__init__(
            padre,
            height=40,
            bg=PALETA['sidebar_bg'],
            highlightthickness=0,
            bd=0,
            cursor='hand2',
        )
        self.icono = icono
        self.texto = texto
        self.comando = comando
        self.activo = False
        self.hover = False

        self.bind('<Configure>', self._dibujar)
        self.bind('<Enter>', self._entrar)
        self.bind('<Leave>', self._salir)
        self.bind('<ButtonRelease-1>', lambda _: self.comando())

    def set_activo(self, valor):
        self.activo = valor
        self._dibujar()

    def _entrar(self, _=None):
        self.hover = True
        self._dibujar()

    def _salir(self, _=None):
        self.hover = False
        self._dibujar()

    def _dibujar(self, _=None):
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 10 or h < 10:
            return
        self.delete('all')

        if self.activo:
            dibujar_rect_redondeado(
                self, 2, 2, w - 2, h - 2, r=7,
                fill=PALETA['sidebar_activo'], outline=PALETA['sidebar_activo']
            )
            fg = PALETA['sidebar_blanco']
        elif self.hover:
            dibujar_rect_redondeado(
                self, 2, 2, w - 2, h - 2, r=7,
                fill=PALETA['sidebar_hover'], outline=PALETA['sidebar_hover']
            )
            fg = '#E2E8F0'
        else:
            fg = PALETA['sidebar_texto']

        self.create_text(18, h // 2, text=self.icono, fill=fg, font=('Segoe UI', 11), anchor='w')
        self.create_text(42, h // 2, text=self.texto, fill=fg, font=FUENTES['menu'], anchor='w')


class AplicacionAcademica:
    """Ventana principal unificada con barra superior, menú lateral redondeado y área dinámica."""

    ITEMS_MENU = [
        ('inicio', '◈', 'Panel General'),
        ('estudiante', '◎', 'Estudiantes'),
        ('curso', '▣', 'Cursos'),
        ('calificacion', '★', 'Calificaciones'),
        ('asistencia', '✓', 'Asistencias'),
        ('analisis', '▤', 'Análisis Académico'),
    ]

    def __init__(self, root):
        self.root = root
        self.root.title('Sistema de Análisis de Rendimiento Académico')
        self.root.minsize(1100, 670)
        self.root.configure(bg=PALETA['fondo_app'])
        self._cargar_icono()
        configurar_estilos_ttk(self.root)
        centrar_ventana(self.root, 1240, 740)

        # Sidebar fijo a la izquierda
        self.sidebar = tk.Frame(self.root, bg=PALETA['sidebar_bg'], width=248)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)

        # Contenedor derecho (Topbar + Área de vistas)
        self.columna_derecha = tk.Frame(self.root, bg=PALETA['fondo_app'])
        self.columna_derecha.pack(side='left', fill='both', expand=True)

        self._construir_sidebar()
        self._construir_topbar()

        self.area_principal = tk.Frame(self.columna_derecha, bg=PALETA['fondo_app'])
        self.area_principal.pack(fill='both', expand=True)

        self._inicializar_vistas()
        self.mostrar_vista('inicio')

    def _cargar_icono(self):
        base = Path(getattr(sys, '_MEIPASS', RAIZ_PROYECTO))
        ruta_ico = base / 'icono.ico'
        if ruta_ico.exists():
            try:
                self.root.iconbitmap(str(ruta_ico))
            except tk.TclError:
                pass

    def _construir_sidebar(self):
        marca = tk.Frame(self.sidebar, bg=PALETA['sidebar_bg'], padx=20, pady=22)
        marca.pack(fill='x')

        fila_logo = tk.Frame(marca, bg=PALETA['sidebar_bg'])
        fila_logo.pack(fill='x')
        tk.Label(
            fila_logo,
            text='SRA · UTP',
            font=('Segoe UI', 16, 'bold'),
            bg=PALETA['sidebar_bg'],
            fg='#FFFFFF',
            anchor='w',
        ).pack(side='left')
        tk.Label(
            fila_logo,
            text='SQL',
            font=('Segoe UI', 8, 'bold'),
            bg='#1E3A8A',
            fg='#93C5FD',
            padx=6,
            pady=1,
        ).pack(side='right')

        tk.Label(
            marca,
            text='Gestión y Análisis Académico',
            font=('Segoe UI', 9),
            bg=PALETA['sidebar_bg'],
            fg='#64748B',
            anchor='w',
        ).pack(fill='x', pady=(3, 0))

        tk.Frame(self.sidebar, bg='#1E293B', height=1).pack(fill='x', padx=18, pady=(0, 14))

        tk.Label(
            self.sidebar,
            text='NAVEGACIÓN PRINCIPAL',
            font=('Segoe UI', 8, 'bold'),
            bg=PALETA['sidebar_bg'],
            fg='#475569',
            anchor='w',
            padx=22,
        ).pack(fill='x', pady=(0, 6))

        self.botones_nav = {}
        self.titulos_nav = {}
        for clave, icono, texto in self.ITEMS_MENU:
            self.titulos_nav[clave] = texto
            item = ItemMenuLateral(self.sidebar, icono, texto, lambda k=clave: self.mostrar_vista(k))
            item.pack(fill='x', padx=14, pady=2)
            self.botones_nav[clave] = item

        # Pie de estado SQLite
        pie = tk.Frame(self.sidebar, bg='#070C17', padx=18, pady=14)
        pie.pack(side='bottom', fill='x')
        tk.Label(
            pie,
            text='● Base de Datos Conectada',
            font=('Segoe UI', 9, 'bold'),
            bg='#070C17',
            fg='#22C55E',
            anchor='w',
        ).pack(fill='x')
        self.lbl_resumen_bd = tk.Label(
            pie,
            text='rendimiento_academico.db',
            font=('Consolas', 8),
            bg='#070C17',
            fg='#94A3B8',
            anchor='w',
        )
        self.lbl_resumen_bd.pack(fill='x', pady=(2, 0))

    def _construir_topbar(self):
        topbar = tk.Frame(self.columna_derecha, bg=PALETA['topbar_bg'], height=54, padx=26)
        topbar.pack(fill='x')
        topbar.pack_propagate(False)

        self.lbl_ruta = tk.Label(
            topbar,
            text='Sistema Académico  ›  Panel General',
            font=FUENTES['etiqueta'],
            bg=PALETA['topbar_bg'],
            fg=PALETA['texto_secundario'],
        )
        self.lbl_ruta.pack(side='left')

        acciones_top = tk.Frame(topbar, bg=PALETA['topbar_bg'])
        acciones_top.pack(side='right')

        BotonModerno(
            acciones_top,
            'Cargar datos ejemplo',
            self._accion_cargar_demo,
            variante='secundario',
            padx=12,
            pady=5,
            radio=6,
            bg_contenedor=PALETA['topbar_bg'],
        ).pack(side='right', padx=(10, 0))

        tk.Label(
            acciones_top,
            text=f'Fecha: {date.today().isoformat()}',
            font=FUENTES['subtitulo'],
            bg='#F8FAFC',
            fg=PALETA['texto_secundario'],
            padx=10,
            pady=4,
        ).pack(side='right')

        tk.Frame(self.columna_derecha, bg=PALETA['borde'], height=1).pack(fill='x')

    def _accion_cargar_demo(self):
        if messagebox.askyesno(
            'Cargar datos de demostración',
            '¿Deseas insertar estudiantes, cursos, calificaciones y asistencias de prueba en la base de datos?',
        ):
            ok, msg = ctl.cargar_demo()
            if ok:
                self.mostrar_vista(self.vista_activa)
                messagebox.showinfo('Datos de ejemplo', msg)

    def _inicializar_vistas(self):
        self.vistas = {
            'inicio': VistaInicio(self.area_principal, self.mostrar_vista),
            'estudiante': VistaModulo(self.area_principal, 'estudiante', 'Gestión de Estudiantes'),
            'curso': VistaModulo(self.area_principal, 'curso', 'Gestión de Cursos'),
            'calificacion': VistaCalificaciones(self.area_principal),
            'asistencia': VistaAsistencias(self.area_principal),
            'analisis': VistaAnalisis(self.area_principal),
        }
        self.vista_activa = None

    def mostrar_vista(self, clave):
        if self.vista_activa and self.vista_activa in self.vistas:
            self.vistas[self.vista_activa].pack_forget()

        self.vista_activa = clave
        for k, btn in self.botones_nav.items():
            btn.set_activo(k == clave)

        nombre_seccion = self.titulos_nav.get(clave, '')
        self.lbl_ruta.configure(text=f'Sistema Académico  ›  {nombre_seccion}')

        vista = self.vistas[clave]
        vista.refrescar()
        vista.pack(fill='both', expand=True)

        total_est = len(ctl.obtener('estudiante'))
        total_cur = len(ctl.obtener('curso'))
        self.lbl_resumen_bd.configure(text=f'SQLite · {total_est} est. | {total_cur} cursos')


def iniciar_aplicacion():
    root = tk.Tk()
    AplicacionAcademica(root)
    root.mainloop()


if __name__ == '__main__':
    iniciar_aplicacion()
