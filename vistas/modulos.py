from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from controladores import sistema_controlador as ctl
from vistas.estilos import PALETA, FUENTES, BotonModerno, Tarjeta

CONFIG = {
    'estudiante': {
        'subtitulo': 'Registro y directorio general de estudiantes matriculados',
        'campos': [
            ('Código del estudiante *', 'codigo', 'entry'),
            ('Nombres *', 'nombres', 'entry'),
            ('Apellidos *', 'apellidos', 'entry'),
            ('Carrera profesional', 'carrera', 'entry'),
        ],
        'cols': ['codigo', 'nombres', 'apellidos', 'carrera'],
        'heads': ['Código', 'Nombres', 'Apellidos', 'Carrera'],
    },
    'curso': {
        'subtitulo': 'Catálogo de asignaturas, docentes responsables y créditos académicos',
        'campos': [
            ('Código del curso *', 'codigo', 'entry'),
            ('Nombre de la asignatura *', 'nombre', 'entry'),
            ('Docente asignado', 'docente', 'entry'),
            ('Créditos *', 'creditos', 'entry'),
        ],
        'cols': ['codigo', 'nombre', 'docente', 'creditos'],
        'heads': ['Código', 'Asignatura', 'Docente', 'Créditos'],
    },
    'calificacion': {
        'subtitulo': 'Evaluación ponderada: Práctica 1 (30%) + Práctica 2 (30%) + Examen Final (40%)',
        'campos': [
            ('Estudiante *', 'codigo_estudiante', 'combo_estudiante'),
            ('Curso *', 'codigo_curso', 'combo_curso'),
            ('Práctica 1 (0 - 20) *', 'nota1', 'entry'),
            ('Práctica 2 (0 - 20) *', 'nota2', 'entry'),
            ('Examen Final (0 - 20) *', 'examen', 'entry'),
        ],
        'cols': ['codigo_estudiante', 'codigo_curso', 'nota1', 'nota2', 'examen', 'promedio', 'estado'],
        'heads': ['Estudiante', 'Curso', 'P1 (30%)', 'P2 (30%)', 'Examen (40%)', 'Promedio', 'Condición'],
    },
    'asistencia': {
        'subtitulo': 'Control de asistencia por sesión (Asistió y Tardanza contabilizan como presencia)',
        'campos': [
            ('Estudiante *', 'codigo_estudiante', 'combo_estudiante'),
            ('Curso *', 'codigo_curso', 'combo_curso'),
            ('Fecha (AAAA-MM-DD) *', 'fecha', 'fecha'),
            ('Estado de asistencia *', 'estado', 'combo_estado'),
        ],
        'cols': ['codigo_estudiante', 'codigo_curso', 'fecha', 'estado'],
        'heads': ['Estudiante', 'Curso', 'Fecha', 'Estado'],
    },
}


class VistaBase(tk.Frame):
    """Clase base (Herencia - Semana 15) para todas las pantallas integradas del sistema."""

    def __init__(self, padre, titulo, subtitulo=''):
        super().__init__(padre, bg=PALETA['fondo_app'])
        self.cabecera = tk.Frame(self, bg=PALETA['fondo_app'])
        self.cabecera.pack(fill='x', padx=26, pady=(22, 14))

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
        self.cuerpo.pack(fill='both', expand=True, padx=26, pady=(0, 22))

    def refrescar(self):
        """Método polimórfico sobrescrito por cada vista hija al mostrarse en pantalla."""
        pass


class VistaInicio(VistaBase):
    """Subclase de VistaBase que presenta el panel general de bienvenida e indicadores."""

    def __init__(self, padre, navegar_callback):
        super().__init__(
            padre,
            'Panel de Control Académico',
            'Resumen en tiempo real del sistema y accesos rápidos a cada módulo',
        )
        self.navegar = navegar_callback
        self.lbl_kpis = {}

        # Fila de tarjetas KPI
        fila_kpis = tk.Frame(self.cuerpo, bg=PALETA['fondo_app'])
        fila_kpis.pack(fill='x', pady=(0, 16))
        for i in range(4):
            fila_kpis.columnconfigure(i, weight=1, uniform='kpi')

        definicion_kpis = [
            ('estudiantes', 'ESTUDIANTES', PALETA['primario'], 'estudiante'),
            ('cursos', 'CURSOS ACTIVOS', PALETA['acento_morado'], 'curso'),
            ('promedio', 'PROMEDIO GENERAL', PALETA['exito'], 'analisis'),
            ('asistencias', 'ASISTENCIAS REG.', PALETA['acento_ambar'], 'asistencia'),
        ]
        for idx, (clave, titulo, color, destino) in enumerate(definicion_kpis):
            card = Tarjeta(fila_kpis, padding=16)
            card.grid(row=0, column=idx, sticky='nsew', padx=(0 if idx == 0 else 8, 0 if idx == 3 else 8))
            franja = tk.Frame(card, bg=color, height=4)
            franja.pack(fill='x', pady=(0, 10))
            tk.Label(card, text=titulo, font=FUENTES['kpi_titulo'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_secundario']).pack(anchor='w')
            lbl_val = tk.Label(card, text='0', font=FUENTES['kpi_valor'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_principal'])
            lbl_val.pack(anchor='w', pady=(4, 8))
            self.lbl_kpis[clave] = lbl_val
            link = tk.Label(
                card,
                text='Abrir módulo →',
                font=('Segoe UI', 9, 'bold'),
                bg=PALETA['tarjeta_bg'],
                fg=color,
                cursor='hand2',
            )
            link.pack(anchor='w')
            link.bind('<Button-1>', lambda _, d=destino: self.navegar(d))

        # Sección inferior: Flujo recomendado + Vista rápida de rendimiento
        inferior = tk.Frame(self.cuerpo, bg=PALETA['fondo_app'])
        inferior.pack(fill='both', expand=True)
        inferior.columnconfigure(0, weight=3)
        inferior.columnconfigure(1, weight=2)
        inferior.rowconfigure(0, weight=1)

        # Tabla rápida de calificaciones recientes
        card_tabla = Tarjeta(inferior, padding=18)
        card_tabla.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        enc_t = tk.Frame(card_tabla, bg=PALETA['tarjeta_bg'])
        enc_t.pack(fill='x', pady=(0, 10))
        tk.Label(
            enc_t,
            text='Últimas calificaciones registradas',
            font=FUENTES['seccion'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_principal'],
        ).pack(side='left')
        BotonModerno(enc_t, 'Nueva calificación', lambda: self.navegar('calificacion'), variante='primario', padx=12, pady=4).pack(side='right')

        cols = ('codigo_estudiante', 'codigo_curso', 'promedio', 'estado')
        self.tabla_recientes = ttk.Treeview(card_tabla, columns=cols, show='headings', style='Moderno.Treeview', height=8)
        for c, h in zip(cols, ('Estudiante', 'Curso', 'Promedio Final', 'Condición')):
            self.tabla_recientes.heading(c, text=h)
            self.tabla_recientes.column(c, anchor='center', width=120)
        self.tabla_recientes.tag_configure('aprobado', foreground=PALETA['exito'])
        self.tabla_recientes.tag_configure('desaprobado', foreground=PALETA['peligro'])
        self.tabla_recientes.pack(fill='both', expand=True)

        # Guía de flujo y estado de base de datos
        card_guia = Tarjeta(inferior, padding=18)
        card_guia.grid(row=0, column=1, sticky='nsew', padx=(10, 0))
        tk.Label(
            card_guia,
            text='Flujo de Gestión Académica',
            font=FUENTES['seccion'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_principal'],
        ).pack(anchor='w', pady=(0, 10))

        pasos = [
            ('1. Estudiantes', 'Registra el código único, nombre completo y carrera.', 'estudiante'),
            ('2. Cursos', 'Crea las asignaturas indicando docente y créditos.', 'curso'),
            ('3. Calificaciones', 'Ingresa P1, P2 y Examen; el promedio se calcula con NumPy.', 'calificacion'),
            ('4. Asistencias', 'Registra asistencia por sesión y fecha.', 'asistencia'),
            ('5. Análisis Académico', 'Consulta métricas descriptivas y exporta reportes.', 'analisis'),
        ]
        for titulo_p, desc_p, clave_p in pasos:
            fila_p = tk.Frame(card_guia, bg='#F8FAFC', padx=10, pady=7, cursor='hand2')
            fila_p.pack(fill='x', pady=4)
            lbl_t = tk.Label(fila_p, text=titulo_p, font=FUENTES['etiqueta'], bg='#F8FAFC', fg=PALETA['primario'], cursor='hand2')
            lbl_t.pack(anchor='w')
            lbl_d = tk.Label(fila_p, text=desc_p, font=('Segoe UI', 9), bg='#F8FAFC', fg=PALETA['texto_secundario'], cursor='hand2')
            lbl_d.pack(anchor='w')
            for w in (fila_p, lbl_t, lbl_d):
                w.bind('<Button-1>', lambda _, k=clave_p: self.navegar(k))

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
        for r in reversed(calificaciones[-10:]):
            tag = 'aprobado' if r['estado'] == 'Aprobado' else 'desaprobado'
            self.tabla_recientes.insert(
                '',
                'end',
                values=(r['codigo_estudiante'], r['codigo_curso'], f"{r['promedio']:.2f}", r['estado']),
                tags=(tag,),
            )


class VistaModulo(VistaBase):
    """Subclase de VistaBase para gestionar CRUD con formulario lateral y tabla con buscador."""

    def __init__(self, padre, tipo, titulo):
        self.tipo = tipo
        self.cfg = CONFIG[tipo]
        super().__init__(padre, titulo, self.cfg['subtitulo'])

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

        self.cuerpo.columnconfigure(0, weight=0, minsize=330)
        self.cuerpo.columnconfigure(1, weight=1)
        self.cuerpo.rowconfigure(0, weight=1)

        # Panel izquierdo: Formulario en tarjeta
        card_form = Tarjeta(self.cuerpo, padding=20)
        card_form.grid(row=0, column=0, sticky='nsew', padx=(0, 12))

        tk.Label(
            card_form,
            text='Formulario de Registro',
            font=FUENTES['seccion'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_principal'],
        ).pack(anchor='w', pady=(0, 12))

        self.entradas = {}
        self.tipos_campo = {}
        for label, key, tipo_widget in self.cfg['campos']:
            tk.Label(
                card_form,
                text=label,
                font=FUENTES['etiqueta'],
                bg=PALETA['tarjeta_bg'],
                fg='#334155',
            ).pack(anchor='w', pady=(6, 3))

            self.tipos_campo[key] = tipo_widget
            if tipo_widget in ('combo_estudiante', 'combo_curso'):
                widget = ttk.Combobox(card_form, style='Moderno.TCombobox', width=34)
                widget.pack(fill='x', pady=(0, 4))
            elif tipo_widget == 'combo_estado':
                widget = ttk.Combobox(
                    card_form,
                    values=['Asistió', 'Tardanza', 'Falta'],
                    state='readonly',
                    style='Moderno.TCombobox',
                    width=34,
                )
                widget.set('Asistió')
                widget.pack(fill='x', pady=(0, 4))
            else:
                widget = tk.Entry(
                    card_form,
                    font=FUENTES['normal'],
                    bg='#FFFFFF',
                    fg=PALETA['texto_principal'],
                    relief='solid',
                    bd=1,
                    highlightthickness=1,
                    highlightcolor=PALETA['primario'],
                    highlightbackground='#CBD5E1',
                )
                widget.pack(fill='x', ipady=5, pady=(0, 4))
                if tipo_widget == 'fecha':
                    widget.insert(0, date.today().isoformat())
            self.entradas[key] = widget

        if tipo == 'calificacion':
            tk.Label(
                card_form,
                text='Nota mínima aprobatoria: 11.00\nSi el estudiante ya tiene nota en el curso, se actualizará.',
                font=('Segoe UI', 8),
                bg=PALETA['tarjeta_bg'],
                fg=PALETA['texto_secundario'],
                justify='left',
            ).pack(anchor='w', pady=(6, 2))

        panel_btns = tk.Frame(card_form, bg=PALETA['tarjeta_bg'])
        panel_btns.pack(fill='x', pady=(16, 0))
        BotonModerno(panel_btns, 'Guardar registro', self.registrar, variante='primario').pack(fill='x', pady=(0, 8))
        BotonModerno(panel_btns, 'Limpiar campos', self.limpiar, variante='secundario').pack(fill='x')

        # Panel derecho: Buscador + Tabla con Scrollbar + Acción eliminar
        card_tabla = Tarjeta(self.cuerpo, padding=18)
        card_tabla.grid(row=0, column=1, sticky='nsew')

        barra_sup = tk.Frame(card_tabla, bg=PALETA['tarjeta_bg'])
        barra_sup.pack(fill='x', pady=(0, 12))

        tk.Label(barra_sup, text='Buscar:', font=FUENTES['etiqueta'], bg=PALETA['tarjeta_bg'], fg=PALETA['texto_secundario']).pack(side='left', padx=(0, 6))
        self.var_busqueda = tk.StringVar()
        self.var_busqueda.trace_add('write', lambda *_: self._poblar_tabla())
        ent_buscar = tk.Entry(
            barra_sup,
            textvariable=self.var_busqueda,
            font=FUENTES['normal'],
            width=28,
            relief='solid',
            bd=1,
            highlightthickness=1,
            highlightcolor=PALETA['primario'],
            highlightbackground='#CBD5E1',
        )
        ent_buscar.pack(side='left', ipady=4)

        BotonModerno(barra_sup, 'Eliminar seleccionado', self.eliminar, variante='peligro', padx=12, pady=5).pack(side='right')
        BotonModerno(barra_sup, 'Refrescar', self.refrescar, variante='secundario', padx=12, pady=5).pack(side='right', padx=8)

        contenedor_tv = tk.Frame(card_tabla, bg=PALETA['tarjeta_bg'])
        contenedor_tv.pack(fill='both', expand=True)

        self.tabla = ttk.Treeview(
            contenedor_tv,
            columns=self.cfg['cols'],
            show='headings',
            style='Moderno.Treeview',
        )
        scroll_y = ttk.Scrollbar(contenedor_tv, orient='vertical', command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll_y.set)

        for col, head in zip(self.cfg['cols'], self.cfg['heads']):
            self.tabla.heading(col, text=head)
            self.tabla.column(col, width=max(85, 580 // len(self.cfg['cols'])), anchor='center')

        self.tabla.tag_configure('par', background='#FFFFFF')
        self.tabla.tag_configure('impar', background='#F8FAFC')
        self.tabla.tag_configure('aprobado', foreground=PALETA['exito'])
        self.tabla.tag_configure('desaprobado', foreground=PALETA['peligro'])

        self.tabla.pack(side='left', fill='both', expand=True)
        scroll_y.pack(side='right', fill='y')

        self._indices_visibles = []
        self.refrescar()

    def _extraer_valor(self, key, widget):
        texto = widget.get().strip()
        if self.tipos_campo.get(key) in ('combo_estudiante', 'combo_curso') and '|' in texto:
            return texto.split('|', 1)[0].strip()
        return texto

    def _actualizar_selectores(self):
        if 'codigo_estudiante' in self.entradas and self.tipos_campo.get('codigo_estudiante') == 'combo_estudiante':
            opciones_est = [f"{e['codigo']} | {e['nombres']} {e['apellidos']}" for e in ctl.obtener('estudiante')]
            self.entradas['codigo_estudiante']['values'] = opciones_est
        if 'codigo_curso' in self.entradas and self.tipos_campo.get('codigo_curso') == 'combo_curso':
            opciones_cur = [f"{c['codigo']} | {c['nombre']}" for c in ctl.obtener('curso')]
            self.entradas['codigo_curso']['values'] = opciones_cur

    def registrar(self):
        d = {k: self._extraer_valor(k, w) for k, w in self.entradas.items()}
        ok, msg = ctl.registrar(self.tipo, d)
        (messagebox.showinfo if ok else messagebox.showwarning)('Sistema Académico', msg)
        if ok:
            self.limpiar()
            self.refrescar()

    def _poblar_tabla(self):
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        registros = ctl.obtener(self.tipo)
        filtro = self.var_busqueda.get().strip().lower()
        self._indices_visibles = []

        fila_visual = 0
        for idx_real, r in enumerate(registros):
            valores = [r.get(c, '') for c in self.cfg['cols']]
            if filtro and not any(filtro in str(v).lower() for v in valores):
                continue
            self._indices_visibles.append(idx_real)
            tags = ['par' if fila_visual % 2 == 0 else 'impar']
            if r.get('estado') in ('Aprobado', 'Asistió'):
                tags.append('aprobado')
            elif r.get('estado') in ('Desaprobado', 'Falta'):
                tags.append('desaprobado')
            self.tabla.insert('', 'end', values=valores, tags=tuple(tags))
            fila_visual += 1

        total = len(registros)
        sufijo = 'registro' if total == 1 else 'registros'
        self.lbl_contador.configure(text=f'{total} {sufijo}')

    def refrescar(self):
        self._actualizar_selectores()
        self._poblar_tabla()

    def eliminar(self):
        sel = self.tabla.selection()
        if not sel:
            messagebox.showwarning('Eliminar', 'Selecciona una fila de la tabla para eliminar.')
            return
        pos_tabla = self.tabla.index(sel[0])
        indice_real = self._indices_visibles[pos_tabla]
        if messagebox.askyesno('Confirmar eliminación', '¿Deseas eliminar permanentemente el registro seleccionado?'):
            if ctl.borrar(self.tipo, indice_real):
                self.refrescar()
                messagebox.showinfo('Eliminar', 'Registro eliminado correctamente.')
            else:
                messagebox.showwarning('Eliminar', 'No se pudo eliminar el registro.')

    def limpiar(self):
        for key, w in self.entradas.items():
            tipo_w = self.tipos_campo[key]
            if tipo_w == 'combo_estado':
                w.set('Asistió')
            elif tipo_w in ('combo_estudiante', 'combo_curso'):
                w.set('')
            elif tipo_w == 'fecha':
                w.delete(0, tk.END)
                w.insert(0, date.today().isoformat())
            else:
                w.delete(0, tk.END)


class VistaAnalisis(VistaBase):
    """Subclase de VistaBase para visualizar indicadores NumPy y exportar el reporte."""

    def __init__(self, padre):
        super().__init__(
            padre,
            'Análisis Estadístico del Rendimiento',
            'Indicadores descriptivos calculados con NumPy y consolidado integral por estudiante',
        )
        BotonModerno(self.acciones_cabecera, 'Exportar reporte (.txt)', self.exportar, variante='exito').pack(side='right', padx=(8, 0))
        BotonModerno(self.acciones_cabecera, 'Actualizar análisis', self.refrescar, variante='primario').pack(side='right')

        # Tarjetas superiores de métricas NumPy
        fila_stats = tk.Frame(self.cuerpo, bg=PALETA['fondo_app'])
        fila_stats.pack(fill='x', pady=(0, 14))
        for i in range(5):
            fila_stats.columnconfigure(i, weight=1, uniform='stat')

        self.tarjetas_stat = {}
        defs = [
            ('promedio', 'PROMEDIO GENERAL', PALETA['primario']),
            ('mediana', 'MEDIANA', PALETA['acento_morado']),
            ('std', 'DESV. ESTÁNDAR', PALETA['acento_ambar']),
            ('rango', 'MÁXIMO / MÍNIMO', '#0284C7'),
            ('aprobacion', 'APROBADOS / RIESGO', PALETA['exito']),
        ]
        for idx, (k, tit, col) in enumerate(defs):
            c = Tarjeta(fila_stats, padding=12)
            c.grid(row=0, column=idx, sticky='nsew', padx=(0 if idx == 0 else 6, 0 if idx == 4 else 6))
            tk.Frame(c, bg=col, height=3).pack(fill='x', pady=(0, 8))
            tk.Label(c, text=tit, font=('Segoe UI', 8, 'bold'), bg=PALETA['tarjeta_bg'], fg=PALETA['texto_secundario']).pack(anchor='w')
            lbl = tk.Label(c, text='—', font=('Segoe UI', 15, 'bold'), bg=PALETA['tarjeta_bg'], fg=PALETA['texto_principal'])
            lbl.pack(anchor='w', pady=(4, 0))
            self.tarjetas_stat[k] = lbl

        # Panel dividido: Tabla por estudiante (izquierda) + Reporte detallado en texto (derecha)
        panel_inf = tk.Frame(self.cuerpo, bg=PALETA['fondo_app'])
        panel_inf.pack(fill='both', expand=True)
        panel_inf.columnconfigure(0, weight=3)
        panel_inf.columnconfigure(1, weight=2)
        panel_inf.rowconfigure(0, weight=1)

        card_est = Tarjeta(panel_inf, padding=16)
        card_est.grid(row=0, column=0, sticky='nsew', padx=(0, 8))
        tk.Label(
            card_est,
            text='Consolidado por Estudiante',
            font=FUENTES['seccion'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_principal'],
        ).pack(anchor='w', pady=(0, 10))

        cols = ('codigo', 'estudiante', 'carrera', 'promedio', 'asistencia', 'estado')
        cont_tv = tk.Frame(card_est, bg=PALETA['tarjeta_bg'])
        cont_tv.pack(fill='both', expand=True)
        self.tabla_resumen = ttk.Treeview(cont_tv, columns=cols, show='headings', style='Moderno.Treeview')
        sc_tv = ttk.Scrollbar(cont_tv, orient='vertical', command=self.tabla_resumen.yview)
        self.tabla_resumen.configure(yscrollcommand=sc_tv.set)
        anchos = [75, 165, 120, 85, 95, 130]
        titulos = ['Código', 'Estudiante', 'Carrera', 'Promedio', 'Asistencia', 'Diagnóstico']
        for col, h, w in zip(cols, titulos, anchos):
            self.tabla_resumen.heading(col, text=h)
            self.tabla_resumen.column(col, width=w, anchor='center')
        self.tabla_resumen.tag_configure('ok', foreground=PALETA['exito'])
        self.tabla_resumen.tag_configure('riesgo', foreground=PALETA['peligro'])
        self.tabla_resumen.pack(side='left', fill='both', expand=True)
        sc_tv.pack(side='right', fill='y')

        card_txt = Tarjeta(panel_inf, padding=16)
        card_txt.grid(row=0, column=1, sticky='nsew', padx=(8, 0))
        tk.Label(
            card_txt,
            text='Informe Técnico Completo',
            font=FUENTES['seccion'],
            bg=PALETA['tarjeta_bg'],
            fg=PALETA['texto_principal'],
        ).pack(anchor='w', pady=(0, 10))

        cont_txt = tk.Frame(card_txt, bg='#F8FAFC')
        cont_txt.pack(fill='both', expand=True)
        self.texto = tk.Text(
            cont_txt,
            font=('Consolas', 9),
            bg='#F8FAFC',
            fg=PALETA['texto_principal'],
            relief='flat',
            padx=10,
            pady=10,
            wrap='word',
        )
        sc_txt = ttk.Scrollbar(cont_txt, orient='vertical', command=self.texto.yview)
        self.texto.configure(yscrollcommand=sc_txt.set)
        self.texto.pack(side='left', fill='both', expand=True)
        sc_txt.pack(side='right', fill='y')

        self.refrescar()

    def refrescar(self):
        estudiantes = ctl.obtener('estudiante')
        calificaciones = ctl.obtener('calificacion')
        asistencias = ctl.obtener('asistencia')
        stats = ctl.calcular_estadisticas_numpy(calificaciones)

        if stats:
            self.tarjetas_stat['promedio'].configure(text=f"{stats['promedio_general']:.2f}")
            self.tarjetas_stat['mediana'].configure(text=f"{stats['mediana']:.2f}")
            self.tarjetas_stat['std'].configure(text=f"{stats['desviacion_estandar']:.2f}")
            self.tarjetas_stat['rango'].configure(text=f"{stats['nota_maxima']:.1f} / {stats['nota_minima']:.1f}")
            self.tarjetas_stat['aprobacion'].configure(text=f"{stats['aprobados']} / {stats['desaprobados']}")
        else:
            for lbl in self.tarjetas_stat.values():
                lbl.configure(text='—')

        for item in self.tabla_resumen.get_children():
            self.tabla_resumen.delete(item)

        for e in estudiantes:
            notas_est = [c['promedio'] for c in calificaciones if c['codigo_estudiante'] == e['codigo']]
            prom = sum(notas_est) / len(notas_est) if notas_est else None
            asis_est = [a for a in asistencias if a['codigo_estudiante'] == e['codigo']]
            porc_asis = (
                round(sum(a['estado'] in ('Asistió', 'Tardanza') for a in asis_est) / len(asis_est) * 100, 1)
                if asis_est
                else 0.0
            )
            estado = 'Sin calificaciones' if prom is None else ('Aprobado' if prom >= 11 else 'En riesgo académico')
            tag = 'ok' if estado == 'Aprobado' else ('riesgo' if estado == 'En riesgo académico' else '')
            self.tabla_resumen.insert(
                '',
                'end',
                values=(
                    e['codigo'],
                    f"{e['nombres']} {e['apellidos']}",
                    e['carrera'] or '—',
                    f'{prom:.2f}' if prom is not None else 'Sin notas',
                    f'{porc_asis}%',
                    estado,
                ),
                tags=(tag,) if tag else (),
            )

        self.texto.configure(state='normal')
        self.texto.delete('1.0', tk.END)
        self.texto.insert('1.0', ctl.resumen())
        self.texto.config(state='disabled')

    def exportar(self):
        ruta = filedialog.asksaveasfilename(
            title='Exportar reporte académico',
            defaultextension='.txt',
            initialfile='reporte_rendimiento_academico.txt',
            filetypes=[('Archivo de texto', '*.txt')],
        )
        if ruta:
            with open(ruta, 'w', encoding='utf-8') as archivo:
                archivo.write(ctl.resumen())
            messagebox.showinfo('Exportación exitosa', f'Reporte guardado en:\n{ruta}')


# Alias de compatibilidad
VentanaBase = VistaBase
VentanaModulo = VistaModulo
VentanaAnalisis = VistaAnalisis
