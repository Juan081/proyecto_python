from datetime import date, datetime, timedelta
from pathlib import Path
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

RAIZ_PROYECTO = str(Path(__file__).resolve().parent.parent)
if RAIZ_PROYECTO not in sys.path:
    sys.path.insert(0, RAIZ_PROYECTO)

from controladores import sistema_controlador as ctl
from vistas.estilos import (
    PALETA,
    FUENTES,
    BotonModerno,
    CampoRedondeado,
    SelectorRedondeado,
    Tarjeta,
    dibujar_rect_redondeado,
)

CONFIG = {
    'estudiante': {
        'subtitulo': 'Registro, edición y directorio general de estudiantes matriculados',
        'campos': [
            ('Código del estudiante *', 'codigo', 'entry', 'Ej. U202401'),
            ('Nombres *', 'nombres', 'entry', 'Ej. Valeria'),
            ('Apellidos *', 'apellidos', 'entry', 'Ej. Mendoza Ríos'),
            ('Carrera profesional', 'carrera', 'entry', 'Ej. Ingeniería de Software'),
        ],
        'cols': ['codigo', 'nombres', 'apellidos', 'carrera'],
        'heads': ['Código', 'Nombres', 'Apellidos', 'Carrera'],
    },
    'curso': {
        'subtitulo': 'Catálogo de asignaturas, docentes responsables y créditos académicos',
        'campos': [
            ('Código del curso *', 'codigo', 'entry', 'Ej. SI68'),
            ('Nombre de la asignatura *', 'nombre', 'entry', 'Ej. Lenguajes de Programación'),
            ('Docente asignado', 'docente', 'entry', 'Ej. Ing. Carlos Ramírez'),
            ('Créditos *', 'creditos', 'entry', 'Ej. 4'),
        ],
        'cols': ['codigo', 'nombre', 'docente', 'creditos'],
        'heads': ['Código', 'Asignatura', 'Docente', 'Créditos'],
    },
}


def dialog_exportar_excel(curso_filtro=None, nombre_sugerido='reporte_rendimiento_academico.xlsx'):
    """Abre el diálogo para guardar el libro Excel (.xlsx) multipestaña."""
    ruta = filedialog.asksaveasfilename(
        title='Exportar reporte en Excel (.xlsx)',
        defaultextension='.xlsx',
        initialfile=nombre_sugerido,
        filetypes=[('Libro de Microsoft Excel', '*.xlsx')],
    )
    if ruta:
        try:
            ctl.exportar_reporte_excel(ruta, codigo_curso_asistencia=curso_filtro)
            messagebox.showinfo(
                'Reporte Excel generado',
                f'Archivo Excel guardado correctamente en:\n{ruta}\n\n'
                'Incluye hojas de: Consolidado, Evaluaciones, Matriz Día a Día e Historial.',
            )
        except PermissionError:
            messagebox.showwarning(
                'Archivo en uso',
                'Cierra primero el archivo Excel si lo tienes abierto e inténtalo de nuevo.',
            )
        except Exception as exc:
            messagebox.showerror('Error al exportar', f'No se pudo generar el Excel:\n{exc}')


class VistaBase(tk.Frame):
    """Clase base (Herencia - Semana 15) para todas las pantallas integradas del sistema."""

    def __init__(self, padre, titulo, subtitulo=''):
        super().__init__(padre, bg=PALETA['fondo_app'])
        self.cabecera = tk.Frame(self, bg=PALETA['fondo_app'])
        self.cabecera.pack(fill='x', padx=26, pady=(16, 10))

        bloque_izq = tk.Frame(self.cabecera, bg=PALETA['fondo_app'])
        bloque_izq.pack(side='left', fill='x', expand=True)

        tk.Label(
            bloque_izq,
            text=titulo,
            font=FUENTES['titulo_vista'],
            bg=PALETA['fondo_app'],
            fg=PALETA['texto_principal'],
            anchor='w',
        ).pack(anchor='w')

        if subtitulo:
            tk.Label(
                bloque_izq,
                text=subtitulo,
                font=FUENTES['subtitulo'],
                bg=PALETA['fondo_app'],
                fg=PALETA['texto_secundario'],
                anchor='w',
            ).pack(anchor='w', pady=(2, 0))

        self.acciones_cabecera = tk.Frame(self.cabecera, bg=PALETA['fondo_app'])
        self.acciones_cabecera.pack(side='right')

        self.cuerpo = tk.Frame(self, bg=PALETA['fondo_app'])
        self.cuerpo.pack(fill='both', expand=True, padx=26, pady=(0, 18))

    def refrescar(self):
        """Método polimórfico sobrescrito por cada vista hija."""
        pass


class VistaInicio(VistaBase):
    """Subclase de VistaBase que presenta el panel general de control y gráfico por curso."""

    def __init__(self, padre, navegar_callback):
        super().__init__(
            padre,
            'Panel de Control Académico',
            'Indicadores generales en tiempo real, rendimiento por asignatura y actividad reciente',
        )
        self.navegar = navegar_callback
        self.lbl_kpis = {}

        BotonModerno(
            self.acciones_cabecera,
            'Exportar Excel (.xlsx)',
            lambda: dialog_exportar_excel(),
            variante='exito',
            padx=14,
            pady=6,
            radio=6,
        ).pack(side='right')

        fila_kpis = tk.Frame(self.cuerpo, bg=PALETA['fondo_app'])
        fila_kpis.pack(fill='x', pady=(0, 14))
        for i in range(4):
            fila_kpis.columnconfigure(i, weight=1, uniform='kpi')

        definicion_kpis = [
            ('estudiantes', 'ESTUDIANTES MATRICULADOS', PALETA['primario'], '#DBEAFE', 'estudiante'),
            ('cursos', 'CURSOS ACTIVOS', PALETA['acento_morado'], '#EDE9FE', 'curso'),
            ('promedio', 'PROMEDIO GENERAL', PALETA['exito'], '#DCFCE7', 'analisis'),
            ('asistencias', 'SESIONES REGISTRADAS', PALETA['acento_ambar'], '#FEF3C7', 'asistencia'),
        ]
        for idx, (clave, titulo, color, bg_suave, destino) in enumerate(definicion_kpis):
            card = Tarjeta(fila_kpis, padding=16, radio=9)
            card.grid(row=0, column=idx, sticky='nsew', padx=(0 if idx == 0 else 7, 0 if idx == 3 else 7))

            fila_top = tk.Frame(card, bg=PALETA['tarjeta_bg'])
            fila_top.pack(fill='x')
            tk.Label(
                fila_top,
                text=titulo,
                font=FUENTES['kpi_titulo'],
                bg=PALETA['tarjeta_bg'],
                fg=PALETA['texto_secundario'],
            ).pack(side='left')
            indicador = tk.Canvas(fila_top, width=10, height=10, bg=PALETA['tarjeta_bg'], highlightthickness=0)
            indicador.pack(side='right')
            indicador.create_oval(1, 1, 9, 9, fill=color, outline=color)

            lbl_val = tk.Label(
                card,
                text='0',
                font=FUENTES['kpi_valor'],
                bg=PALETA['tarjeta_bg'],
                fg=PALETA['texto_principal'],
            )
            lbl_val.pack(anchor='w', pady=(6, 6))
            self.lbl_kpis[clave] = lbl_val

            link = tk.Label(
                card,
                text='Ir al módulo  →',
                font=('Segoe UI', 9, 'bold'),
                bg=bg_suave,
                fg=color,
                padx=8,
                pady=2,
                cursor='hand2',
            )
            link.pack(anchor='w')
            link.bind('<Button-1>', lambda _, d=destino: self.navegar(d))

        inferior = tk.Frame(self.cuerpo, bg=PALETA['fondo_app'])
        inferior.pack(fill='both', expand=True)
        inferior.columnconfigure(0, weight=3)
        inferior.columnconfigure(1, weight=2)
        inferior.rowconfigure(0, weight=1)

        card_tabla = Tarjeta(inferior, padding=18, radio=9)
        card_tabla.grid(row=0, column=0, sticky='nsew', padx=(0, 8))
        enc_t = tk.Frame(card_tabla, bg=PALETA['tarjeta_bg'])
        enc_t.pack(fill='x', pady=(0, 10))
        tk.Label(
            enc_t,
            text='Últimas calificaciones registradas',
            font=FUENTES['seccion'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_principal'],
        ).pack(side='left')
        BotonModerno(enc_t, '+ Registrar nota', lambda: self.navegar('calificacion'), variante='primario', padx=12, pady=5).pack(side='right')

        cont_rec = tk.Frame(card_tabla, bg=PALETA['tarjeta_bg'], highlightbackground=PALETA['borde'], highlightthickness=1)
        cont_rec.pack(fill='both', expand=True)
        cont_rec.columnconfigure(0, weight=1)
        cont_rec.rowconfigure(0, weight=1)

        cols = ('codigo_estudiante', 'codigo_curso', 'promedio', 'estado')
        self.tabla_recientes = ttk.Treeview(cont_rec, columns=cols, show='headings', style='Moderno.Treeview', height=8)
        sc_rec = ttk.Scrollbar(cont_rec, orient='vertical', command=self.tabla_recientes.yview)
        self.tabla_recientes.configure(yscrollcommand=sc_rec.set)
        for c, h in zip(cols, ('Estudiante', 'Curso', 'Promedio Final', 'Condición')):
            self.tabla_recientes.heading(c, text=h)
            self.tabla_recientes.column(c, anchor='center', width=115)
        self.tabla_recientes.tag_configure('par', background='#FFFFFF')
        self.tabla_recientes.tag_configure('impar', background='#F8FAFC')
        self.tabla_recientes.tag_configure('aprobado', foreground=PALETA['exito'])
        self.tabla_recientes.tag_configure('desaprobado', foreground=PALETA['peligro'])
        self.tabla_recientes.grid(row=0, column=0, sticky='nsew')
        sc_rec.grid(row=0, column=1, sticky='ns')

        card_grafico = Tarjeta(inferior, padding=18, radio=9)
        card_grafico.grid(row=0, column=1, sticky='nsew', padx=(8, 0))
        tk.Label(
            card_grafico,
            text='Promedio por Curso (Escala 0 - 20)',
            font=FUENTES['seccion'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_principal'],
        ).pack(anchor='w', pady=(0, 4))
        tk.Label(
            card_grafico,
            text='Comparativa visual en vivo según notas registradas',
            font=FUENTES['pequena'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_secundario'],
        ).pack(anchor='w', pady=(0, 10))

        self.canvas_cursos = tk.Canvas(card_grafico, bg=PALETA['tarjeta_bg'], highlightthickness=0, bd=0)
        self.canvas_cursos.pack(fill='both', expand=True)
        self.canvas_cursos.bind('<Configure>', lambda _: self._dibujar_grafico_cursos())
        self._datos_grafico_cursos = []

    def _dibujar_grafico_cursos(self):
        c = self.canvas_cursos
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 40 or h < 40:
            return
        c.delete('all')

        if not self._datos_grafico_cursos:
            c.create_text(
                w // 2,
                h // 2,
                text='Aún no hay calificaciones para graficar.\nUsa "Cargar datos ejemplo" arriba o registra notas.',
                fill=PALETA['texto_secundario'],
                font=FUENTES['subtitulo'],
                justify='center',
            )
            return

        margen_top = 10
        alto_fila = min(52, max(36, (h - 18) // len(self._datos_grafico_cursos)))
        for idx, (etiqueta, promedio) in enumerate(self._datos_grafico_cursos[:6]):
            y = margen_top + idx * alto_fila
            c.create_text(4, y + 8, text=etiqueta, anchor='w', fill=PALETA['texto_principal'], font=FUENTES['etiqueta'])
            c.create_text(w - 6, y + 8, text=f'{promedio:.2f}', anchor='e', fill=PALETA['texto_principal'], font=FUENTES['etiqueta'])
            y_bar = y + 20
            dibujar_rect_redondeado(c, 4, y_bar, w - 6, y_bar + 11, r=5, fill='#F1F5F9', outline='#E2E8F0')
            ancho_val = max(10, int((promedio / 20.0) * (w - 10)))
            color_b = PALETA['exito'] if promedio >= 11 else PALETA['peligro']
            dibujar_rect_redondeado(c, 4, y_bar, min(w - 6, 4 + ancho_val), y_bar + 11, r=5, fill=color_b, outline=color_b)

    def refrescar(self):
        estudiantes = ctl.obtener('estudiante')
        cursos = ctl.obtener('curso')
        calificaciones = ctl.obtener('calificacion')
        asistencias = ctl.obtener('asistencia')
        stats = ctl.calcular_estadisticas_numpy(calificaciones)

        self.lbl_kpis['estudiantes'].configure(text=str(len(estudiantes)))
        self.lbl_kpis['cursos'].configure(text=str(len(cursos)))
        self.lbl_kpis['promedio'].configure(text=f"{stats['promedio_general']:.2f}" if stats else '—')
        self.lbl_kpis['asistencias'].configure(text=str(len(asistencias)))

        for item in self.tabla_recientes.get_children():
            self.tabla_recientes.delete(item)
        for idx, r in enumerate(reversed(calificaciones[-10:])):
            est_tag = 'aprobado' if r['estado'] == 'Aprobado' else 'desaprobado'
            fila_tag = 'par' if idx % 2 == 0 else 'impar'
            self.tabla_recientes.insert(
                '',
                'end',
                values=(r['codigo_estudiante'], r['codigo_curso'], f"{r['promedio']:.2f}", f"● {r['estado']}"),
                tags=(fila_tag, est_tag),
            )

        mapa_nombres = {cu['codigo']: cu['nombre'] for cu in cursos}
        agrupado = {}
        for cal in calificaciones:
            agrupado.setdefault(cal['codigo_curso'], []).append(cal['promedio'])
        self._datos_grafico_cursos = [
            (f"{cod} · {mapa_nombres.get(cod, cod)[:22]}", sum(vals) / len(vals))
            for cod, vals in agrupado.items()
        ]
        self._dibujar_grafico_cursos()


class VistaModulo(VistaBase):
    """Subclase de VistaBase para módulos maestros (Estudiantes y Cursos)."""

    def __init__(self, padre, tipo, titulo):
        self.tipo = tipo
        self.cfg = CONFIG[tipo]
        super().__init__(padre, titulo, self.cfg['subtitulo'])

        BotonModerno(
            self.acciones_cabecera,
            'Exportar Excel (.xlsx)',
            lambda: dialog_exportar_excel(),
            variante='exito',
            padx=12,
            pady=5,
            radio=6,
        ).pack(side='right', padx=(10, 0))

        self.lbl_contador = tk.Label(
            self.acciones_cabecera,
            text='0 registros',
            font=FUENTES['etiqueta'],
            bg='#DBEAFE',
            fg=PALETA['primario'],
            padx=12,
            pady=5,
        )
        self.lbl_contador.pack(side='right')

        self.cuerpo.columnconfigure(0, weight=0, minsize=340)
        self.cuerpo.columnconfigure(1, weight=1)
        self.cuerpo.rowconfigure(0, weight=1)

        card_form = Tarjeta(self.cuerpo, padding=20, radio=9)
        card_form.grid(row=0, column=0, sticky='nsew', padx=(0, 12))

        tk.Label(card_form, text='Datos del Registro', font=FUENTES['seccion'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_principal']).pack(anchor='w')
        tk.Label(card_form, text='Haz clic en una fila para cargarla y editarla', font=FUENTES['pequena'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_secundario']).pack(anchor='w', pady=(2, 10))

        self.entradas = {}
        for label, key, _, ph in self.cfg['campos']:
            tk.Label(card_form, text=label, font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(6, 3))
            widget = CampoRedondeado(card_form, placeholder=ph, alto=36, radio=6)
            widget.pack(fill='x', pady=(0, 3))
            self.entradas[key] = widget

        panel_btns = tk.Frame(card_form, bg=PALETA['tarjeta_bg'])
        panel_btns.pack(fill='x', pady=(16, 0))
        BotonModerno(panel_btns, 'Guardar nuevo', self.registrar, variante='primario', radio=6).pack(fill='x', pady=(0, 8))

        fila_sec = tk.Frame(panel_btns, bg=PALETA['tarjeta_bg'])
        fila_sec.pack(fill='x')
        fila_sec.columnconfigure(0, weight=1)
        fila_sec.columnconfigure(1, weight=1)
        BotonModerno(fila_sec, 'Actualizar', self.actualizar_registro, variante='exito', radio=6).grid(row=0, column=0, sticky='ew', padx=(0, 4))
        BotonModerno(fila_sec, 'Limpiar', self.limpiar, variante='secundario', radio=6).grid(row=0, column=1, sticky='ew', padx=(4, 0))

        card_tabla = Tarjeta(self.cuerpo, padding=18, radio=9)
        card_tabla.grid(row=0, column=1, sticky='nsew')

        barra_sup = tk.Frame(card_tabla, bg=PALETA['tarjeta_bg'])
        barra_sup.pack(fill='x', pady=(0, 12))

        self.var_busqueda = tk.StringVar()
        self.campo_buscar = CampoRedondeado(
            barra_sup,
            textvariable=self.var_busqueda,
            placeholder='Buscar por código o nombre...',
            prefijo='🔍',
            bg_contenedor=PALETA['tarjeta_bg'],
            alto=35,
            radio=6,
            ancho=290,
        )
        self.campo_buscar.pack(side='left')

        BotonModerno(barra_sup, 'Eliminar fila', self.eliminar, variante='peligro', padx=12, pady=6, radio=6).pack(side='right')
        BotonModerno(barra_sup, 'Refrescar', self.refrescar, variante='secundario', padx=12, pady=6, radio=6).pack(side='right', padx=8)

        contenedor_tv = tk.Frame(card_tabla, bg=PALETA['tarjeta_bg'], highlightbackground=PALETA['borde'], highlightthickness=1)
        contenedor_tv.pack(fill='both', expand=True)
        contenedor_tv.columnconfigure(0, weight=1)
        contenedor_tv.rowconfigure(0, weight=1)

        self.tabla = ttk.Treeview(contenedor_tv, columns=self.cfg['cols'], show='headings', style='Moderno.Treeview')
        scroll_y = ttk.Scrollbar(contenedor_tv, orient='vertical', command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll_y.set)

        for col, head in zip(self.cfg['cols'], self.cfg['heads']):
            self.tabla.heading(col, text=head)
            self.tabla.column(col, width=max(75, 510 // len(self.cfg['cols'])), minwidth=65, anchor='center', stretch=True)

        self.tabla.tag_configure('par', background='#FFFFFF')
        self.tabla.tag_configure('impar', background='#F8FAFC')
        self.tabla.bind('<<TreeviewSelect>>', self._al_seleccionar_fila)

        self.tabla.grid(row=0, column=0, sticky='nsew')
        scroll_y.grid(row=0, column=1, sticky='ns')

        self._indices_visibles = []
        self._registros_cache = []
        self.var_busqueda.trace_add('write', lambda *_: self._poblar_tabla())
        self.refrescar()

    def _al_seleccionar_fila(self, _=None):
        sel = self.tabla.selection()
        if not sel:
            return
        pos = self.tabla.index(sel[0])
        if pos >= len(self._indices_visibles):
            return
        registro = self._registros_cache[self._indices_visibles[pos]]
        for key, widget in self.entradas.items():
            if key in registro:
                widget.set(registro[key])

    def registrar(self):
        d = {k: w.get().strip() for k, w in self.entradas.items()}
        ok, msg = ctl.registrar(self.tipo, d)
        (messagebox.showinfo if ok else messagebox.showwarning)('Sistema Académico', msg)
        if ok:
            self.limpiar()
            self.refrescar()

    def actualizar_registro(self):
        d = {k: w.get().strip() for k, w in self.entradas.items()}
        ok, msg = ctl.actualizar(self.tipo, d)
        (messagebox.showinfo if ok else messagebox.showwarning)('Actualizar registro', msg)
        if ok:
            self.refrescar()

    def _poblar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        self._registros_cache = ctl.obtener(self.tipo)
        filtro = self.campo_buscar.get().strip().lower()
        self._indices_visibles = []

        fila_visual = 0
        for idx_real, r in enumerate(self._registros_cache):
            valores = [r.get(c, '') for c in self.cfg['cols']]
            if filtro and not any(filtro in str(v).lower() for v in valores):
                continue
            self._indices_visibles.append(idx_real)
            tag = 'par' if fila_visual % 2 == 0 else 'impar'
            self.tabla.insert('', 'end', values=valores, tags=(tag,))
            fila_visual += 1

        total = len(self._registros_cache)
        self.lbl_contador.configure(text=f"{total} {'registro' if total == 1 else 'registros'}")

    def refrescar(self):
        self._poblar_tabla()

    def eliminar(self):
        sel = self.tabla.selection()
        if not sel:
            messagebox.showwarning('Eliminar', 'Selecciona una fila de la tabla para eliminar.')
            return
        indice_real = self._indices_visibles[self.tabla.index(sel[0])]
        if messagebox.askyesno('Confirmar eliminación', '¿Deseas eliminar permanentemente el registro seleccionado?'):
            if ctl.borrar(self.tipo, indice_real):
                self.limpiar()
                self.refrescar()
                messagebox.showinfo('Eliminar', 'Registro eliminado correctamente.')

    def limpiar(self):
        for sel_id in self.tabla.selection():
            self.tabla.selection_remove(sel_id)
        for w in self.entradas.values():
            w.set('')


class VistaCalificaciones(VistaBase):
    """Subclase de VistaBase con soporte de múltiples tipos de evaluaciones y pesos configurables."""

    def __init__(self, padre):
        super().__init__(
            padre,
            'Registro de Calificaciones y Evaluaciones',
            'Registra cualquier tipo de examen (Prácticas, Parcial, Laboratorio, Proyecto, Final) con su peso % y cálculo NumPy',
        )
        self.pesos_sugeridos = ctl.tipos_evaluacion_sugeridos()
        self.modo_consolidado = False

        BotonModerno(
            self.acciones_cabecera,
            'Exportar Excel (.xlsx)',
            lambda: dialog_exportar_excel(nombre_sugerido='reporte_calificaciones.xlsx'),
            variante='exito',
            padx=12,
            pady=5,
            radio=6,
        ).pack(side='right', padx=(10, 0))

        self.lbl_contador = tk.Label(
            self.acciones_cabecera,
            text='0 evaluaciones',
            font=FUENTES['etiqueta'],
            bg='#DBEAFE',
            fg=PALETA['primario'],
            padx=12,
            pady=5,
        )
        self.lbl_contador.pack(side='right')

        self.cuerpo.columnconfigure(0, weight=0, minsize=345)
        self.cuerpo.columnconfigure(1, weight=1)
        self.cuerpo.rowconfigure(0, weight=1)

        # Formulario izquierdo
        card_form = Tarjeta(self.cuerpo, padding=18, radio=9)
        card_form.grid(row=0, column=0, sticky='nsew', padx=(0, 12))

        tk.Label(card_form, text='Evaluación Académica', font=FUENTES['seccion'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_principal']).pack(anchor='w')
        tk.Label(card_form, text='Elige un tipo de examen o escribe uno nuevo', font=FUENTES['pequena'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_secundario']).pack(anchor='w', pady=(2, 8))

        tk.Label(card_form, text='Estudiante *', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(5, 2))
        self.sel_estudiante = SelectorRedondeado(card_form, readonly=False, alto=35, radio=6)
        self.sel_estudiante.pack(fill='x', pady=(0, 2))

        tk.Label(card_form, text='Curso *', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(5, 2))
        self.sel_curso = SelectorRedondeado(card_form, readonly=False, alto=35, radio=6)
        self.sel_curso.pack(fill='x', pady=(0, 2))

        tk.Label(card_form, text='Tipo de Evaluación / Examen *', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(5, 2))
        self.sel_tipo = SelectorRedondeado(
            card_form,
            values=list(self.pesos_sugeridos.keys()),
            readonly=False,
            alto=35,
            radio=6,
            on_select=self._autocompletar_peso,
        )
        self.sel_tipo.set('Práctica 1')
        self.sel_tipo.pack(fill='x', pady=(0, 2))

        fila_pn = tk.Frame(card_form, bg=PALETA['tarjeta_bg'])
        fila_pn.pack(fill='x', pady=(5, 2))
        fila_pn.columnconfigure(0, weight=1)
        fila_pn.columnconfigure(1, weight=1)

        col_p = tk.Frame(fila_pn, bg=PALETA['tarjeta_bg'])
        col_p.grid(row=0, column=0, sticky='ew', padx=(0, 5))
        tk.Label(col_p, text='Peso (%) *', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(0, 2))
        self.ent_peso = CampoRedondeado(col_p, placeholder='Ej. 30', alto=35, radio=6)
        self.ent_peso.set('30')
        self.ent_peso.pack(fill='x')

        col_n = tk.Frame(fila_pn, bg=PALETA['tarjeta_bg'])
        col_n.grid(row=0, column=1, sticky='ew', padx=(5, 0))
        tk.Label(col_n, text='Nota (0 - 20) *', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(0, 2))
        self.ent_nota = CampoRedondeado(col_n, placeholder='Ej. 16', alto=35, radio=6)
        self.ent_nota.pack(fill='x')

        tk.Label(
            card_form,
            text='NumPy recalcula el promedio ponderado del curso\nsegún todas las evaluaciones registradas del alumno.',
            font=FUENTES['pequena'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_secundario'],
            justify='left',
        ).pack(anchor='w', pady=(8, 2))

        panel_btns = tk.Frame(card_form, bg=PALETA['tarjeta_bg'])
        panel_btns.pack(fill='x', pady=(12, 0))
        BotonModerno(panel_btns, 'Guardar evaluación', self.guardar, variante='primario', radio=6).pack(fill='x', pady=(0, 8))
        fila_sec = tk.Frame(panel_btns, bg=PALETA['tarjeta_bg'])
        fila_sec.pack(fill='x')
        fila_sec.columnconfigure(0, weight=1)
        fila_sec.columnconfigure(1, weight=1)
        BotonModerno(fila_sec, 'Actualizar', self.guardar, variante='exito', radio=6).grid(row=0, column=0, sticky='ew', padx=(0, 4))
        BotonModerno(fila_sec, 'Limpiar', self.limpiar, variante='secundario', radio=6).grid(row=0, column=1, sticky='ew', padx=(4, 0))

        # Tarjeta derecha
        card_tabla = Tarjeta(self.cuerpo, padding=18, radio=9)
        card_tabla.grid(row=0, column=1, sticky='nsew')

        barra_sup = tk.Frame(card_tabla, bg=PALETA['tarjeta_bg'])
        barra_sup.pack(fill='x', pady=(0, 12))

        self.var_busqueda = tk.StringVar()
        self.campo_buscar = CampoRedondeado(
            barra_sup,
            textvariable=self.var_busqueda,
            placeholder='Filtrar por estudiante, curso o examen...',
            prefijo='🔍',
            bg_contenedor=PALETA['tarjeta_bg'],
            alto=35,
            radio=6,
            ancho=255,
        )
        self.campo_buscar.pack(side='left')

        BotonModerno(barra_sup, 'Eliminar fila', self.eliminar, variante='peligro', padx=11, pady=6, radio=6).pack(side='right')
        self.btn_vista = BotonModerno(
            barra_sup,
            'Ver Promedios por Curso',
            self._alternar_modo,
            variante='secundario',
            padx=12,
            pady=6,
            radio=6,
        )
        self.btn_vista.pack(side='right', padx=8)

        self.cont_tv = tk.Frame(card_tabla, bg=PALETA['tarjeta_bg'], highlightbackground=PALETA['borde'], highlightthickness=1)
        self.cont_tv.pack(fill='both', expand=True)
        self.cont_tv.columnconfigure(0, weight=1)
        self.cont_tv.rowconfigure(0, weight=1)

        self.tabla = ttk.Treeview(self.cont_tv, show='headings', style='Moderno.Treeview')
        sc_y = ttk.Scrollbar(self.cont_tv, orient='vertical', command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=sc_y.set)
        self.tabla.tag_configure('par', background='#FFFFFF')
        self.tabla.tag_configure('impar', background='#F8FAFC')
        self.tabla.tag_configure('aprobado', foreground=PALETA['exito'])
        self.tabla.tag_configure('desaprobado', foreground=PALETA['peligro'])
        self.tabla.bind('<<TreeviewSelect>>', self._al_seleccionar)

        self.tabla.grid(row=0, column=0, sticky='nsew')
        sc_y.grid(row=0, column=1, sticky='ns')

        self._indices_visibles = []
        self._cache = []
        self._configurar_columnas()
        self.var_busqueda.trace_add('write', lambda *_: self._poblar_tabla())
        self.refrescar()

    def _autocompletar_peso(self, tipo_elegido):
        if tipo_elegido in self.pesos_sugeridos:
            peso_val = self.pesos_sugeridos[tipo_elegido]
            self.ent_peso.set(str(int(peso_val) if peso_val.is_integer() else peso_val))

    def _alternar_modo(self):
        self.modo_consolidado = not self.modo_consolidado
        self.btn_vista.set_texto('Ver Detalle de Exámenes' if self.modo_consolidado else 'Ver Promedios por Curso')
        self._configurar_columnas()
        self._poblar_tabla()

    def _configurar_columnas(self):
        if self.modo_consolidado:
            cols = ('codigo_estudiante', 'codigo_curso', 'num_evaluaciones', 'peso_total', 'promedio', 'estado')
            heads = ('Estudiante', 'Curso', 'N° Exámenes', 'Peso Acum.', 'Promedio Final', 'Condición')
            anchos = (95, 80, 95, 90, 105, 105)
        else:
            cols = ('codigo_estudiante', 'codigo_curso', 'tipo_evaluacion', 'peso', 'nota', 'promedio_curso', 'estado')
            heads = ('Estudiante', 'Curso', 'Tipo de Examen', 'Peso %', 'Nota', 'Prom. Curso', 'Condición')
            anchos = (90, 72, 135, 68, 68, 90, 95)

        self.tabla.configure(columns=cols)
        for c, h, w in zip(cols, heads, anchos):
            self.tabla.heading(c, text=h)
            self.tabla.column(c, width=w, minwidth=60, anchor='center', stretch=True)

    def _limpiar_codigo(self, texto):
        return texto.split('|', 1)[0].strip() if '|' in texto else texto.strip()

    def guardar(self):
        d = {
            'codigo_estudiante': self._limpiar_codigo(self.sel_estudiante.get()),
            'codigo_curso': self._limpiar_codigo(self.sel_curso.get()),
            'tipo_evaluacion': self.sel_tipo.get().strip(),
            'peso': self.ent_peso.get().strip(),
            'nota': self.ent_nota.get().strip(),
        }
        ok, msg = ctl.registrar('evaluacion', d)
        (messagebox.showinfo if ok else messagebox.showwarning)('Evaluaciones', msg)
        if ok:
            self.ent_nota.set('')
            self.refrescar()

    def _al_seleccionar(self, _=None):
        if self.modo_consolidado:
            return
        sel = self.tabla.selection()
        if not sel:
            return
        pos = self.tabla.index(sel[0])
        if pos >= len(self._indices_visibles):
            return
        r = self._cache[self._indices_visibles[pos]]
        self.sel_estudiante.set(r['codigo_estudiante'])
        self.sel_curso.set(r['codigo_curso'])
        self.sel_tipo.set(r['tipo_evaluacion'])
        p = float(r['peso'])
        self.ent_peso.set(str(int(p) if p.is_integer() else p))
        self.ent_nota.set(str(r['nota']))

    def _poblar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        tipo_consulta = 'calificacion' if self.modo_consolidado else 'evaluacion'
        self._cache = ctl.obtener(tipo_consulta)
        filtro = self.campo_buscar.get().strip().lower()
        self._indices_visibles = []

        fila_vis = 0
        for idx_real, r in enumerate(self._cache):
            if self.modo_consolidado:
                valores = (
                    r['codigo_estudiante'],
                    r['codigo_curso'],
                    r.get('num_evaluaciones', 3),
                    f"{r.get('peso_total', 100):.0f}%",
                    f"{r['promedio']:.2f}",
                    r['estado'],
                )
            else:
                valores = (
                    r['codigo_estudiante'],
                    r['codigo_curso'],
                    r['tipo_evaluacion'],
                    f"{r['peso']:.0f}%",
                    f"{r['nota']:.1f}",
                    f"{r['promedio_curso']:.2f}",
                    r['estado'],
                )
            if filtro and not any(filtro in str(v).lower() for v in valores):
                continue
            self._indices_visibles.append(idx_real)
            tags = ['par' if fila_vis % 2 == 0 else 'impar']
            tags.append('aprobado' if r['estado'] == 'Aprobado' else 'desaprobado')
            self.tabla.insert('', 'end', values=valores, tags=tuple(tags))
            fila_vis += 1

        total_ev = len(ctl.obtener('evaluacion'))
        self.lbl_contador.configure(text=f'{total_ev} evaluaciones')

    def refrescar(self):
        self.sel_estudiante['values'] = [f"{e['codigo']} | {e['nombres']} {e['apellidos']}" for e in ctl.obtener('estudiante')]
        self.sel_curso['values'] = [f"{c['codigo']} | {c['nombre']}" for c in ctl.obtener('curso')]
        self._poblar_tabla()

    def eliminar(self):
        sel = self.tabla.selection()
        if not sel:
            messagebox.showwarning('Eliminar', 'Selecciona una fila de la tabla.')
            return
        idx_real = self._indices_visibles[self.tabla.index(sel[0])]
        tipo_borrado = 'calificacion' if self.modo_consolidado else 'evaluacion'
        pregunta = (
            '¿Eliminar todas las evaluaciones de este estudiante en el curso?'
            if self.modo_consolidado
            else '¿Eliminar esta evaluación? El promedio del curso se recalculará automáticamente.'
        )
        if messagebox.askyesno('Confirmar eliminación', pregunta):
            if ctl.borrar(tipo_borrado, idx_real):
                self.refrescar()
                messagebox.showinfo('Eliminar', 'Registro eliminado.')

    def limpiar(self):
        for s in self.tabla.selection():
            self.tabla.selection_remove(s)
        self.sel_estudiante.set('')
        self.sel_curso.set('')
        self.sel_tipo.set('Práctica 1')
        self.ent_peso.set('30')
        self.ent_nota.set('')


class VistaAsistencias(VistaBase):
    """Subclase de VistaBase con Pase de Lista Día a Día por curso, registro individual y reporte Excel."""

    def __init__(self, padre):
        super().__init__(
            padre,
            'Control de Asistencias (Día a Día)',
            'Pasa lista completa por fecha y curso en un clic o gestiona asistencias individuales',
        )
        self.modo_diario = False
        self._lista_diaria_actual = []

        BotonModerno(
            self.acciones_cabecera,
            'Exportar Excel (.xlsx)',
            self._exportar_excel_asistencia,
            variante='exito',
            padx=12,
            pady=5,
            radio=6,
        ).pack(side='right', padx=(10, 0))

        self.lbl_contador = tk.Label(
            self.acciones_cabecera,
            text='0 registros',
            font=FUENTES['etiqueta'],
            bg='#DBEAFE',
            fg=PALETA['primario'],
            padx=12,
            pady=5,
        )
        self.lbl_contador.pack(side='right')

        # Barra superior: Pase de lista día a día
        barra_dia = Tarjeta(self.cuerpo, padding=12, radio=9)
        barra_dia.pack(fill='x', pady=(0, 12))

        fila_dia = tk.Frame(barra_dia, bg=PALETA['tarjeta_bg'])
        fila_dia.pack(fill='x')

        tk.Label(fila_dia, text='Asistencia Día a Día:', font=FUENTES['seccion'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_principal']).pack(side='left', padx=(0, 10))

        tk.Label(fila_dia, text='Curso:', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(side='left', padx=(0, 5))
        self.sel_curso_dia = SelectorRedondeado(fila_dia, readonly=False, bg_contenedor=PALETA['tarjeta_bg'], alto=34, radio=6)
        self.sel_curso_dia.configure(width=225)
        self.sel_curso_dia.pack(side='left', padx=(0, 12))

        tk.Label(fila_dia, text='Fecha:', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(side='left', padx=(0, 5))
        BotonModerno(fila_dia, '◀', lambda: self._mover_dia(-1), variante='secundario', padx=8, pady=5, radio=5, width=30).pack(side='left')
        self.ent_fecha_dia = CampoRedondeado(fila_dia, bg_contenedor=PALETA['tarjeta_bg'], alto=34, radio=6, ancho=115)
        self.ent_fecha_dia.set(date.today().isoformat())
        self.ent_fecha_dia.pack(side='left', padx=4)
        BotonModerno(fila_dia, '▶', lambda: self._mover_dia(1), variante='secundario', padx=8, pady=5, radio=5, width=30).pack(side='left')
        BotonModerno(fila_dia, 'Hoy', lambda: self._ir_hoy(), variante='secundario', padx=9, pady=5, radio=5).pack(side='left', padx=(4, 10))

        BotonModerno(fila_dia, 'Guardar día completo', self._guardar_dia_completo, variante='exito', padx=12, pady=5, radio=6).pack(side='right')
        BotonModerno(fila_dia, 'Cargar lista del día', self._cargar_modo_diario, variante='primario', padx=12, pady=5, radio=6).pack(side='right', padx=8)

        # Cuerpo inferior en 2 columnas
        zona_inf = tk.Frame(self.cuerpo, bg=PALETA['fondo_app'])
        zona_inf.pack(fill='both', expand=True)
        zona_inf.columnconfigure(0, weight=0, minsize=335)
        zona_inf.columnconfigure(1, weight=1)
        zona_inf.rowconfigure(0, weight=1)

        # Tarjeta izquierda: Formulario individual + Marcado rápido
        card_izq = Tarjeta(zona_inf, padding=18, radio=9)
        card_izq.grid(row=0, column=0, sticky='nsew', padx=(0, 12))

        tk.Label(card_izq, text='Registro Individual', font=FUENTES['seccion'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_principal']).pack(anchor='w')

        tk.Label(card_izq, text='Estudiante *', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(6, 2))
        self.sel_est_ind = SelectorRedondeado(card_izq, readonly=False, alto=34, radio=6)
        self.sel_est_ind.pack(fill='x')

        tk.Label(card_izq, text='Curso *', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(6, 2))
        self.sel_cur_ind = SelectorRedondeado(card_izq, readonly=False, alto=34, radio=6)
        self.sel_cur_ind.pack(fill='x')

        tk.Label(card_izq, text='Fecha (AAAA-MM-DD) *', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(6, 2))
        self.ent_fecha_ind = CampoRedondeado(card_izq, alto=34, radio=6)
        self.ent_fecha_ind.set(date.today().isoformat())
        self.ent_fecha_ind.pack(fill='x')

        tk.Label(card_izq, text='Estado *', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg='#334155').pack(anchor='w', pady=(6, 2))
        self.sel_estado_ind = SelectorRedondeado(card_izq, values=['Asistió', 'Tardanza', 'Falta'], readonly=True, alto=34, radio=6)
        self.sel_estado_ind.set('Asistió')
        self.sel_estado_ind.pack(fill='x')

        btns_ind = tk.Frame(card_izq, bg=PALETA['tarjeta_bg'])
        btns_ind.pack(fill='x', pady=(10, 8))
        btns_ind.columnconfigure(0, weight=1)
        btns_ind.columnconfigure(1, weight=1)
        BotonModerno(btns_ind, 'Guardar', self._registrar_individual, variante='primario', pady=6, radio=6).grid(row=0, column=0, sticky='ew', padx=(0, 4))
        BotonModerno(btns_ind, 'Actualizar', self._actualizar_individual, variante='exito', pady=6, radio=6).grid(row=0, column=1, sticky='ew', padx=(4, 0))

        tk.Frame(card_izq, bg=PALETA['borde'], height=1).pack(fill='x', pady=8)
        tk.Label(
            card_izq,
            text='Marcado Rápido (Lista del Día)\nDoble clic en una fila o usa estos botones:',
            font=FUENTES['pequena'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_secundario'],
            justify='left',
        ).pack(anchor='w', pady=(0, 6))

        fila_rap = tk.Frame(card_izq, bg=PALETA['tarjeta_bg'])
        fila_rap.pack(fill='x')
        for idx_b, (est_b, var_b) in enumerate([('Asistió', 'exito'), ('Tardanza', 'secundario'), ('Falta', 'peligro')]):
            fila_rap.columnconfigure(idx_b, weight=1)
            BotonModerno(
                fila_rap,
                est_b,
                lambda v=est_b: self._marcar_seleccionado_dia(v),
                variante=var_b,
                padx=6,
                pady=5,
                radio=5,
            ).grid(row=0, column=idx_b, sticky='ew', padx=2)

        # Tarjeta derecha: Tabla dinámica (Lista del Día o Historial)
        card_der = Tarjeta(zona_inf, padding=16, radio=9)
        card_der.grid(row=0, column=1, sticky='nsew')

        barra_tabla = tk.Frame(card_der, bg=PALETA['tarjeta_bg'])
        barra_tabla.pack(fill='x', pady=(0, 10))

        self.var_busqueda = tk.StringVar()
        self.campo_buscar = CampoRedondeado(
            barra_tabla,
            textvariable=self.var_busqueda,
            placeholder='Buscar estudiante, curso o fecha...',
            prefijo='🔍',
            bg_contenedor=PALETA['tarjeta_bg'],
            alto=34,
            radio=6,
            ancho=245,
        )
        self.campo_buscar.pack(side='left')

        self.lbl_modo = tk.Label(
            barra_tabla,
            text='Vista: Historial General',
            font=FUENTES['etiqueta'],
            bg='#F1F5F9',
            fg='#334155',
            padx=10,
            pady=4,
        )
        self.lbl_modo.pack(side='left', padx=10)

        BotonModerno(barra_tabla, 'Eliminar', self._eliminar, variante='peligro', padx=10, pady=5, radio=6).pack(side='right')
        BotonModerno(barra_tabla, 'Ver historial', self._volver_historial, variante='secundario', padx=10, pady=5, radio=6).pack(side='right', padx=6)

        cont_tv = tk.Frame(card_der, bg=PALETA['tarjeta_bg'], highlightbackground=PALETA['borde'], highlightthickness=1)
        cont_tv.pack(fill='both', expand=True)
        cont_tv.columnconfigure(0, weight=1)
        cont_tv.rowconfigure(0, weight=1)

        self.tabla = ttk.Treeview(cont_tv, show='headings', style='Moderno.Treeview')
        sc_y = ttk.Scrollbar(cont_tv, orient='vertical', command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=sc_y.set)
        self.tabla.tag_configure('par', background='#FFFFFF')
        self.tabla.tag_configure('impar', background='#F8FAFC')
        self.tabla.tag_configure('aprobado', foreground=PALETA['exito'])
        self.tabla.tag_configure('desaprobado', foreground=PALETA['peligro'])
        self.tabla.bind('<<TreeviewSelect>>', self._al_seleccionar)
        self.tabla.bind('<Double-1>', self._alternar_estado_doble_clic)

        self.tabla.grid(row=0, column=0, sticky='nsew')
        sc_y.grid(row=0, column=1, sticky='ns')

        self._indices_visibles = []
        self._cache_historial = []
        self._configurar_columnas_tabla()
        self.var_busqueda.trace_add('write', lambda *_: self._poblar_tabla())
        self.refrescar()

    def _limpiar_codigo(self, txt):
        return txt.split('|', 1)[0].strip() if '|' in txt else txt.strip()

    def _exportar_excel_asistencia(self):
        cod_curso = self._limpiar_codigo(self.sel_curso_dia.get()) if self.modo_diario else None
        sugerido = f'asistencia_dia_a_dia_{cod_curso}.xlsx' if cod_curso else 'reporte_asistencias_dia_a_dia.xlsx'
        dialog_exportar_excel(curso_filtro=cod_curso or None, nombre_sugerido=sugerido)

    def _mover_dia(self, delta_dias):
        texto_f = self.ent_fecha_dia.get().strip()
        try:
            dt = datetime.strptime(texto_f, '%Y-%m-%d').date()
        except ValueError:
            dt = date.today()
        nueva = (dt + timedelta(days=delta_dias)).isoformat()
        self.ent_fecha_dia.set(nueva)
        self.ent_fecha_ind.set(nueva)
        if self.modo_diario:
            self._cargar_modo_diario()

    def _ir_hoy(self):
        hoy = date.today().isoformat()
        self.ent_fecha_dia.set(hoy)
        self.ent_fecha_ind.set(hoy)
        if self.modo_diario:
            self._cargar_modo_diario()

    def _configurar_columnas_tabla(self):
        if self.modo_diario:
            cols = ('codigo_estudiante', 'estudiante', 'fecha', 'estado', 'registrado')
            heads = ('Código', 'Estudiante', 'Fecha', 'Estado del Día', 'Situación')
            anchos = (85, 190, 95, 110, 95)
        else:
            cols = ('codigo_estudiante', 'codigo_curso', 'fecha', 'estado')
            heads = ('Estudiante', 'Curso', 'Fecha', 'Estado')
            anchos = (115, 100, 120, 120)
        self.tabla.configure(columns=cols)
        for c, h, w in zip(cols, heads, anchos):
            self.tabla.heading(c, text=h)
            self.tabla.column(c, width=w, minwidth=65, anchor='center', stretch=True)

    def _cargar_modo_diario(self):
        cc = self._limpiar_codigo(self.sel_curso_dia.get())
        if not cc:
            cursos = ctl.obtener('curso')
            if not cursos:
                messagebox.showwarning('Asistencias', 'Registra primero al menos un curso.')
                return
            cc = cursos[0]['codigo']
            self.sel_curso_dia.set(f"{cc} | {cursos[0]['nombre']}")
        fecha_str = self.ent_fecha_dia.get().strip() or date.today().isoformat()
        self.ent_fecha_dia.set(fecha_str)

        self.modo_diario = True
        self._lista_diaria_actual = ctl.obtener_lista_diaria(cc, fecha_str)
        self.lbl_modo.configure(text=f'Lista del Día: {cc} · {fecha_str}', bg='#DBEAFE', fg=PALETA['primario'])
        self._configurar_columnas_tabla()
        self._poblar_tabla()

    def _volver_historial(self):
        self.modo_diario = False
        self.lbl_modo.configure(text='Vista: Historial General', bg='#F1F5F9', fg='#334155')
        self._configurar_columnas_tabla()
        self._poblar_tabla()

    def _marcar_seleccionado_dia(self, nuevo_estado):
        if not self.modo_diario:
            self.sel_estado_ind.set(nuevo_estado)
            return
        sel = self.tabla.selection()
        if not sel:
            for item in self._lista_diaria_actual:
                item['estado'] = nuevo_estado
        else:
            for s in sel:
                idx = self._indices_visibles[self.tabla.index(s)]
                self._lista_diaria_actual[idx]['estado'] = nuevo_estado
        self._poblar_tabla()

    def _alternar_estado_doble_clic(self, _=None):
        if not self.modo_diario:
            return
        sel = self.tabla.selection()
        if not sel:
            return
        pos_tabla = self.tabla.index(sel[0])
        idx = self._indices_visibles[pos_tabla]
        ciclo = {'Asistió': 'Tardanza', 'Tardanza': 'Falta', 'Falta': 'Asistió'}
        actual = self._lista_diaria_actual[idx]['estado']
        self._lista_diaria_actual[idx]['estado'] = ciclo.get(actual, 'Asistió')
        self._poblar_tabla()
        hijos = self.tabla.get_children()
        if pos_tabla < len(hijos):
            self.tabla.selection_set(hijos[pos_tabla])

    def _guardar_dia_completo(self):
        if not self.modo_diario or not self._lista_diaria_actual:
            self._cargar_modo_diario()
            if not self._lista_diaria_actual:
                return
        cc = self._limpiar_codigo(self.sel_curso_dia.get())
        fecha_str = self.ent_fecha_dia.get().strip()
        ok, msg = ctl.guardar_lista_diaria(cc, fecha_str, self._lista_diaria_actual)
        (messagebox.showinfo if ok else messagebox.showwarning)('Asistencia del Día', msg)
        if ok:
            self._cargar_modo_diario()
            self._actualizar_contador()

    def _registrar_individual(self):
        d = {
            'codigo_estudiante': self._limpiar_codigo(self.sel_est_ind.get()),
            'codigo_curso': self._limpiar_codigo(self.sel_cur_ind.get()),
            'fecha': self.ent_fecha_ind.get().strip(),
            'estado': self.sel_estado_ind.get().strip(),
        }
        ok, msg = ctl.registrar('asistencia', d)
        (messagebox.showinfo if ok else messagebox.showwarning)('Asistencia', msg)
        if ok:
            self.refrescar()

    def _actualizar_individual(self):
        d = {
            'codigo_estudiante': self._limpiar_codigo(self.sel_est_ind.get()),
            'codigo_curso': self._limpiar_codigo(self.sel_cur_ind.get()),
            'fecha': self.ent_fecha_ind.get().strip(),
            'estado': self.sel_estado_ind.get().strip(),
        }
        ok, msg = ctl.actualizar('asistencia', d)
        (messagebox.showinfo if ok else messagebox.showwarning)('Actualizar asistencia', msg)
        if ok:
            self.refrescar()

    def _al_seleccionar(self, _=None):
        sel = self.tabla.selection()
        if not sel:
            return
        pos = self.tabla.index(sel[0])
        if pos >= len(self._indices_visibles):
            return
        idx = self._indices_visibles[pos]
        r = self._lista_diaria_actual[idx] if self.modo_diario else self._cache_historial[idx]
        self.sel_est_ind.set(r['codigo_estudiante'])
        self.sel_cur_ind.set(r['codigo_curso'])
        self.ent_fecha_ind.set(r['fecha'])
        self.sel_estado_ind.set(r['estado'])

    def _poblar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        filtro = self.campo_buscar.get().strip().lower()
        self._indices_visibles = []

        fuente = self._lista_diaria_actual if self.modo_diario else ctl.obtener('asistencia')
        if not self.modo_diario:
            self._cache_historial = fuente

        fila_vis = 0
        for idx_real, r in enumerate(fuente):
            if self.modo_diario:
                valores = (r['codigo_estudiante'], r['estudiante'], r['fecha'], r['estado'], r['registrado'])
            else:
                valores = (r['codigo_estudiante'], r['codigo_curso'], r['fecha'], r['estado'])
            if filtro and not any(filtro in str(v).lower() for v in valores):
                continue
            self._indices_visibles.append(idx_real)
            tags = ['par' if fila_vis % 2 == 0 else 'impar']
            if r['estado'] == 'Asistió':
                tags.append('aprobado')
            elif r['estado'] == 'Falta':
                tags.append('desaprobado')
            self.tabla.insert('', 'end', values=valores, tags=tuple(tags))
            fila_vis += 1

        self._actualizar_contador()

    def _actualizar_contador(self):
        total = len(ctl.obtener('asistencia'))
        self.lbl_contador.configure(text=f"{total} {'registro' if total == 1 else 'registros'}")

    def refrescar(self):
        opciones_est = [f"{e['codigo']} | {e['nombres']} {e['apellidos']}" for e in ctl.obtener('estudiante')]
        opciones_cur = [f"{c['codigo']} | {c['nombre']}" for c in ctl.obtener('curso')]
        self.sel_est_ind['values'] = opciones_est
        self.sel_cur_ind['values'] = opciones_cur
        self.sel_curso_dia['values'] = opciones_cur
        if opciones_cur and not self.sel_curso_dia.get():
            self.sel_curso_dia.set(opciones_cur[0])
        if self.modo_diario:
            self._cargar_modo_diario()
        else:
            self._poblar_tabla()

    def _eliminar(self):
        if self.modo_diario:
            messagebox.showinfo('Lista del Día', 'Cambia a "Ver historial" para eliminar un registro guardado.')
            return
        sel = self.tabla.selection()
        if not sel:
            messagebox.showwarning('Eliminar', 'Selecciona una fila del historial.')
            return
        idx_real = self._indices_visibles[self.tabla.index(sel[0])]
        if messagebox.askyesno('Confirmar eliminación', '¿Eliminar este registro de asistencia?'):
            if ctl.borrar('asistencia', idx_real):
                self.refrescar()


class VistaAnalisis(VistaBase):
    """Subclase de VistaBase con tarjetas NumPy, comparativa visual y exportación Excel y TXT."""

    def __init__(self, padre):
        super().__init__(
            padre,
            'Análisis Estadístico del Rendimiento',
            'Indicadores descriptivos calculados con NumPy, comparativa visual y consolidado por estudiante',
        )
        BotonModerno(self.acciones_cabecera, 'Exportar (.txt)', self.exportar, variante='secundario', padx=11, pady=5, radio=6).pack(side='right', padx=(6, 0))
        BotonModerno(
            self.acciones_cabecera,
            'Exportar Excel (.xlsx)',
            lambda: dialog_exportar_excel(),
            variante='exito',
            padx=12,
            pady=5,
            radio=6,
        ).pack(side='right', padx=(8, 0))
        BotonModerno(self.acciones_cabecera, 'Actualizar datos', self.refrescar, variante='primario', padx=12, pady=5, radio=6).pack(side='right')

        fila_stats = tk.Frame(self.cuerpo, bg=PALETA['fondo_app'])
        fila_stats.pack(fill='x', pady=(0, 12))
        for i in range(5):
            fila_stats.columnconfigure(i, weight=1, uniform='stat')

        self.tarjetas_stat = {}
        defs = [
            ('promedio', 'PROMEDIO GENERAL', PALETA['primario']),
            ('mediana', 'MEDIANA', PALETA['acento_morado']),
            ('std', 'DESV. ESTÁNDAR', PALETA['acento_ambar']),
            ('rango', 'MÁXIMO / MÍNIMO', PALETA['acento_cian']),
            ('aprobacion', 'APROBADOS / RIESGO', PALETA['exito']),
        ]
        for idx, (k, tit, col) in enumerate(defs):
            c = Tarjeta(fila_stats, padding=13, radio=9)
            c.grid(row=0, column=idx, sticky='nsew', padx=(0 if idx == 0 else 5, 0 if idx == 4 else 5))
            fila_h = tk.Frame(c, bg=PALETA['tarjeta_bg'])
            fila_h.pack(fill='x')
            tk.Label(fila_h, text=tit, font=FUENTES['kpi_titulo'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_secundario']).pack(side='left')
            dot = tk.Canvas(fila_h, width=8, height=8, bg=PALETA['tarjeta_bg'], highlightthickness=0)
            dot.pack(side='right')
            dot.create_oval(1, 1, 7, 7, fill=col, outline=col)
            lbl = tk.Label(c, text='—', font=('Segoe UI', 15, 'bold'), bg=PALETA['tarjeta_bg'], fg=PALETA['texto_principal'])
            lbl.pack(anchor='w', pady=(5, 0))
            self.tarjetas_stat[k] = lbl

        card_barras = Tarjeta(self.cuerpo, padding=14, radio=9)
        card_barras.pack(fill='x', pady=(0, 12))
        self.canvas_eval = tk.Canvas(card_barras, height=58, bg=PALETA['tarjeta_bg'], highlightthickness=0, bd=0)
        self.canvas_eval.pack(fill='x')
        self.canvas_eval.bind('<Configure>', lambda _: self._dibujar_barras_eval())
        self._stats_actual = None

        panel_inf = tk.Frame(self.cuerpo, bg=PALETA['fondo_app'])
        panel_inf.pack(fill='both', expand=True)
        panel_inf.columnconfigure(0, weight=7)
        panel_inf.columnconfigure(1, weight=5)
        panel_inf.rowconfigure(0, weight=1)

        card_est = Tarjeta(panel_inf, padding=15, radio=9)
        card_est.grid(row=0, column=0, sticky='nsew', padx=(0, 8))
        enc_est = tk.Frame(card_est, bg=PALETA['tarjeta_bg'])
        enc_est.pack(fill='x', pady=(0, 8))
        tk.Label(enc_est, text='Consolidado por Estudiante', font=FUENTES['seccion'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_principal']).pack(side='left')
        tk.Label(enc_est, text='Haz clic en un alumno para ver su ficha →', font=FUENTES['pequena'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_secundario']).pack(side='right')

        cols = ('codigo', 'estudiante', 'carrera', 'promedio', 'asistencia', 'estado')
        cont_tv = tk.Frame(card_est, bg=PALETA['tarjeta_bg'], highlightbackground=PALETA['borde'], highlightthickness=1)
        cont_tv.pack(fill='both', expand=True)
        cont_tv.columnconfigure(0, weight=1)
        cont_tv.rowconfigure(0, weight=1)

        self.tabla_resumen = ttk.Treeview(cont_tv, columns=cols, show='headings', style='Moderno.Treeview', height=7)
        self.sc_tv_y = ttk.Scrollbar(cont_tv, orient='vertical', command=self.tabla_resumen.yview)
        self.sc_tv_x = ttk.Scrollbar(cont_tv, orient='horizontal', command=self.tabla_resumen.xview)
        self.tabla_resumen.configure(yscrollcommand=self.sc_tv_y.set, xscrollcommand=self.sc_tv_x.set)

        anchos = [76, 138, 108, 62, 68, 118]
        titulos = ['Código', 'Estudiante', 'Carrera', 'Prom.', 'Asist.', 'Diagnóstico']
        alineaciones = ['center', 'w', 'w', 'center', 'center', 'center']
        for col, h, w, al in zip(cols, titulos, anchos, alineaciones):
            self.tabla_resumen.heading(col, text=h)
            self.tabla_resumen.column(col, width=w, minwidth=58, anchor=al, stretch=True)
        self.tabla_resumen.tag_configure('par', background='#FFFFFF')
        self.tabla_resumen.tag_configure('impar', background='#F8FAFC')
        self.tabla_resumen.tag_configure('ok', foreground='#15803D')
        self.tabla_resumen.tag_configure('riesgo', foreground='#B91C1C')
        self.tabla_resumen.bind('<<TreeviewSelect>>', self._mostrar_ficha_estudiante)

        self.tabla_resumen.grid(row=0, column=0, sticky='nsew')
        self.sc_tv_y.grid(row=0, column=1, sticky='ns')
        self.sc_tv_x.grid(row=1, column=0, sticky='ew')

        card_txt = Tarjeta(panel_inf, padding=15, radio=9)
        card_txt.grid(row=0, column=1, sticky='nsew', padx=(8, 0))
        enc_txt = tk.Frame(card_txt, bg=PALETA['tarjeta_bg'])
        enc_txt.pack(fill='x', pady=(0, 8))
        self.lbl_titulo_informe = tk.Label(
            enc_txt,
            text='Informe Técnico Completo',
            font=FUENTES['seccion'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_principal'],
        )
        self.lbl_titulo_informe.pack(side='left')
        BotonModerno(enc_txt, 'Ver general', self._mostrar_informe_general, variante='secundario', padx=10, pady=3, radio=5).pack(side='right')

        cont_txt = tk.Frame(card_txt, bg='#F8FAFC', highlightbackground=PALETA['borde'], highlightthickness=1)
        cont_txt.pack(fill='both', expand=True)
        cont_txt.columnconfigure(0, weight=1)
        cont_txt.rowconfigure(0, weight=1)

        self.texto = tk.Text(
            cont_txt,
            width=1,
            height=1,
            font=FUENTES['mono'],
            bg='#F8FAFC',
            fg=PALETA['texto_principal'],
            relief='flat',
            padx=10,
            pady=10,
            wrap='word',
        )
        self.sc_txt = ttk.Scrollbar(cont_txt, orient='vertical', command=self.texto.yview)
        self.texto.configure(yscrollcommand=self.sc_txt.set)
        self.texto.grid(row=0, column=0, sticky='nsew')
        self.sc_txt.grid(row=0, column=1, sticky='ns')

        self.refrescar()

    def _dibujar_barras_eval(self):
        cv = self.canvas_eval
        w = cv.winfo_width()
        h = cv.winfo_height()
        if w < 60 or h < 30:
            return
        cv.delete('all')
        if not self._stats_actual:
            cv.create_text(w // 2, h // 2, text='Sin datos de evaluación aún para mostrar comparativa.', fill=PALETA['texto_secundario'], font=FUENTES['subtitulo'])
            return

        items = [
            ('Media Práctica 1', self._stats_actual['media_p1'], PALETA['primario']),
            ('Media Práctica 2', self._stats_actual['media_p2'], PALETA['acento_morado']),
            ('Media Examen / Proyecto', self._stats_actual['media_examen'], PALETA['exito']),
        ]
        ancho_col = w // 3
        for i, (titulo, valor, color) in enumerate(items):
            x0 = i * ancho_col + 8
            x1 = (i + 1) * ancho_col - 14
            cv.create_text(x0, 12, text=titulo, anchor='w', fill=PALETA['texto_secundario'], font=FUENTES['etiqueta'])
            cv.create_text(x1, 12, text=f'{valor:.2f} / 20', anchor='e', fill=PALETA['texto_principal'], font=FUENTES['etiqueta'])
            dibujar_rect_redondeado(cv, x0, 26, x1, 42, r=5, fill='#F1F5F9', outline='#E2E8F0')
            ancho_lleno = max(8, int((valor / 20.0) * (x1 - x0)))
            dibujar_rect_redondeado(cv, x0, 26, min(x1, x0 + ancho_lleno), 42, r=5, fill=color, outline=color)

    def refrescar(self):
        estudiantes = ctl.obtener('estudiante')
        calificaciones = ctl.obtener('calificacion')
        asistencias = ctl.obtener('asistencia')
        stats = ctl.calcular_estadisticas_numpy(calificaciones)
        self._stats_actual = stats

        if stats:
            self.tarjetas_stat['promedio'].configure(text=f"{stats['promedio_general']:.2f}")
            self.tarjetas_stat['mediana'].configure(text=f"{stats['mediana']:.2f}")
            self.tarjetas_stat['std'].configure(text=f"{stats['desviacion_estandar']:.2f}")
            self.tarjetas_stat['rango'].configure(text=f"{stats['nota_maxima']:.1f} / {stats['nota_minima']:.1f}")
            self.tarjetas_stat['aprobacion'].configure(text=f"{stats['aprobados']} / {stats['desaprobados']}")
        else:
            for lbl in self.tarjetas_stat.values():
                lbl.configure(text='—')

        self._dibujar_barras_eval()

        for item in self.tabla_resumen.get_children():
            self.tabla_resumen.delete(item)

        for idx, e in enumerate(estudiantes):
            notas_est = [c['promedio'] for c in calificaciones if c['codigo_estudiante'] == e['codigo']]
            prom = sum(notas_est) / len(notas_est) if notas_est else None
            asis_est = [a for a in asistencias if a['codigo_estudiante'] == e['codigo']]
            porc_asis = (
                round(sum(a['estado'] in ('Asistió', 'Tardanza') for a in asis_est) / len(asis_est) * 100, 1)
                if asis_est
                else 0.0
            )
            estado = 'Sin calificaciones' if prom is None else ('Aprobado' if prom >= 11 else 'En riesgo académico')
            tags = ['par' if idx % 2 == 0 else 'impar']
            if estado == 'Aprobado':
                tags.append('ok')
            elif estado == 'En riesgo académico':
                tags.append('riesgo')
            carrera_corta = (e['carrera'] or '—').replace('Ingeniería de ', 'Ing. ')
            self.tabla_resumen.insert(
                '',
                'end',
                values=(
                    e['codigo'],
                    f"{e['nombres']} {e['apellidos']}",
                    carrera_corta,
                    f'{prom:.2f}' if prom is not None else 'Sin notas',
                    f'{porc_asis}%',
                    estado,
                ),
                tags=tuple(tags),
            )

        self._poner_texto_informe('Informe Técnico Completo', ctl.resumen())

    def _poner_texto_informe(self, titulo, contenido):
        self.lbl_titulo_informe.configure(text=titulo)
        self.texto.configure(state='normal')
        self.texto.delete('1.0', tk.END)
        self.texto.insert('1.0', contenido)
        self.texto.configure(state='disabled')

    def _mostrar_informe_general(self):
        for sel_id in self.tabla_resumen.selection():
            self.tabla_resumen.selection_remove(sel_id)
        self._poner_texto_informe('Informe Técnico Completo', ctl.resumen())

    def _mostrar_ficha_estudiante(self, _=None):
        sel = self.tabla_resumen.selection()
        if not sel:
            return
        codigo = self.tabla_resumen.item(sel[0], 'values')[0]
        estudiantes = {e['codigo']: e for e in ctl.obtener('estudiante')}
        if codigo not in estudiantes:
            return
        est = estudiantes[codigo]
        cursos_map = {c['codigo']: c['nombre'] for c in ctl.obtener('curso')}
        cals = [c for c in ctl.obtener('calificacion') if c['codigo_estudiante'] == codigo]
        evals = [ev for ev in ctl.obtener('evaluacion') if ev['codigo_estudiante'] == codigo]
        asis = [a for a in ctl.obtener('asistencia') if a['codigo_estudiante'] == codigo]

        prom = sum(c['promedio'] for c in cals) / len(cals) if cals else None
        porc = round(sum(a['estado'] in ('Asistió', 'Tardanza') for a in asis) / len(asis) * 100, 2) if asis else 0.0
        diag = 'Sin calificaciones' if prom is None else ('Aprobado' if prom >= 11 else 'En riesgo académico')

        lineas = [
            f'FICHA ACADÉMICA: {codigo}',
            '=' * 42,
            f"Estudiante: {est['nombres']} {est['apellidos']}",
            f"Carrera:    {est['carrera'] or 'No especificada'}",
            f"Promedio:   {f'{prom:.2f}' if prom is not None else 'Sin notas'}",
            f"Asistencia: {porc}% ({len(asis)} sesiones)",
            f"Estado:     {diag}",
            '',
            'EVALUACIONES Y PROMEDIOS POR CURSO',
            '-' * 42,
        ]
        if cals:
            for c in cals:
                cc = c['codigo_curso']
                nom_c = cursos_map.get(cc, cc)
                lineas.append(f"[{cc}] {nom_c} -> Promedio: {c['promedio']:.2f} ({c['estado']})")
                for ev in [x for x in evals if x['codigo_curso'] == cc]:
                    lineas.append(f"   • {ev['tipo_evaluacion']} ({ev['peso']:.0f}%): {ev['nota']}")
        else:
            lineas.append('Sin calificaciones registradas.')

        lineas += ['', 'HISTORIAL DE ASISTENCIAS', '-' * 42]
        if asis:
            for a in asis:
                nom_c = cursos_map.get(a['codigo_curso'], a['codigo_curso'])
                lineas.append(f"  {a['fecha']} | {a['codigo_curso']} ({nom_c}) -> {a['estado']}")
        else:
            lineas.append('Sin asistencias registradas.')

        self._poner_texto_informe(f'Ficha Individual · {codigo}', '\n'.join(lineas))

    def exportar(self):
        contenido_actual = self.texto.get('1.0', 'end-1c') or ctl.resumen()
        ruta = filedialog.asksaveasfilename(
            title='Exportar reporte académico',
            defaultextension='.txt',
            initialfile='reporte_rendimiento_academico.txt',
            filetypes=[('Archivo de texto', '*.txt')],
        )
        if ruta:
            with open(ruta, 'w', encoding='utf-8') as archivo:
                archivo.write(contenido_actual)
            messagebox.showinfo('Exportación exitosa', f'Reporte guardado en:\n{ruta}')


# Alias de compatibilidad
VentanaBase = VistaBase
VentanaModulo = VistaModulo
VentanaAnalisis = VistaAnalisis
