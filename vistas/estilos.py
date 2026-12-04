import tkinter as tk
from tkinter import ttk

# Paleta corporativa moderna con contrastes limpios
PALETA = {
    'sidebar_bg': '#0B1120',       # Azul noche profundo
    'sidebar_hover': '#172033',    # Hover sutil en menú lateral
    'sidebar_activo': '#2563EB',   # Azul real activo
    'sidebar_texto': '#94A3B8',    # Texto inactivo lateral
    'sidebar_blanco': '#FFFFFF',   # Texto activo lateral
    'topbar_bg': '#FFFFFF',        # Barra superior blanca
    'fondo_app': '#F1F5F9',        # Fondo general gris azulado suave
    'tarjeta_bg': '#FFFFFF',       # Superficie de tarjetas
    'tarjeta_sombra': '#E2E8F0',   # Sombra sutil inferior
    'borde': '#E2E8F0',            # Borde de tarjetas
    'input_bg': '#F8FAFC',         # Fondo reposo de inputs
    'input_focus_bg': '#FFFFFF',   # Fondo activo de inputs
    'input_borde': '#CBD5E1',      # Borde reposo de inputs
    'input_hover': '#94A3B8',      # Borde hover de inputs
    'input_focus': '#2563EB',      # Borde activo de inputs
    'input_anillo': '#DBEAFE',     # Anillo exterior suave al enfocar
    'texto_principal': '#0F172A',  # Texto oscuro principal
    'texto_secundario': '#64748B', # Texto secundario
    'placeholder': '#94A3B8',      # Texto de ayuda en inputs
    'primario': '#2563EB',         # Acción principal
    'primario_hover': '#1D4ED8',
    'exito': '#16A34A',            # Aprobado / guardar éxito
    'exito_hover': '#15803D',
    'exito_bg': '#DCFCE7',
    'peligro': '#DC2626',          # Eliminar / desaprobado
    'peligro_hover': '#B91C1C',
    'peligro_bg': '#FEE2E2',
    'neutro': '#F1F5F9',           # Botón secundario claro
    'neutro_hover': '#E2E8F0',
    'neutro_borde': '#CBD5E1',
    'neutro_texto': '#334155',
    'acento_morado': '#7C3AED',
    'acento_ambar': '#D97706',
    'acento_cian': '#0284C7',
}

FUENTES = {
    'titulo_app': ('Segoe UI', 14, 'bold'),
    'titulo_vista': ('Segoe UI', 17, 'bold'),
    'subtitulo': ('Segoe UI', 9),
    'seccion': ('Segoe UI', 11, 'bold'),
    'etiqueta': ('Segoe UI', 9, 'bold'),
    'normal': ('Segoe UI', 10),
    'pequena': ('Segoe UI', 8),
    'boton': ('Segoe UI', 9, 'bold'),
    'menu': ('Segoe UI', 10, 'bold'),
    'kpi_valor': ('Segoe UI', 20, 'bold'),
    'kpi_titulo': ('Segoe UI', 8, 'bold'),
    'mono': ('Consolas', 9),
}


def puntos_rect_redondeado(x1, y1, x2, y2, r=6):
    """Genera los puntos de control Bezier para un rectángulo con esquinas sutilmente redondeadas."""
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    return [
        x1 + r, y1,
        x1 + r, y1,
        x2 - r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1 + r,
        x1, y1,
    ]


def dibujar_rect_redondeado(canvas, x1, y1, x2, y2, r=6, **kwargs):
    """Dibuja un polígono suavizado con radio moderado en un tk.Canvas."""
    if x2 <= x1 + 2 or y2 <= y1 + 2:
        return None
    pts = puntos_rect_redondeado(x1, y1, x2, y2, r)
    return canvas.create_polygon(pts, smooth=True, splinesteps=20, **kwargs)


def centrar_ventana(ventana, ancho, alto):
    """Calcula la posición exacta para abrir la ventana centrada en el monitor."""
    ventana.update_idletasks()
    ancho_pantalla = ventana.winfo_screenwidth()
    alto_pantalla = ventana.winfo_screenheight()
    x = max(0, (ancho_pantalla - ancho) // 2)
    y = max(0, (alto_pantalla - alto - 40) // 2)
    ventana.geometry(f'{ancho}x{alto}+{x}+{y}')


def configurar_estilos_ttk(root):
    """Configura tablas y barras de desplazamiento con estética limpia."""
    estilo = ttk.Style(root)
    if 'clam' in estilo.theme_names():
        estilo.theme_use('clam')

    estilo.configure(
        'Moderno.Treeview',
        background=PALETA['tarjeta_bg'],
        foreground=PALETA['texto_principal'],
        fieldbackground=PALETA['tarjeta_bg'],
        rowheight=34,
        borderwidth=0,
        relief='flat',
        font=FUENTES['normal'],
    )
    estilo.configure(
        'Moderno.Treeview.Heading',
        background='#F8FAFC',
        foreground='#475569',
        font=FUENTES['etiqueta'],
        borderwidth=0,
        relief='flat',
        padding=(10, 9),
    )
    estilo.map(
        'Moderno.Treeview.Heading',
        background=[('active', '#E2E8F0')],
    )
    estilo.map(
        'Moderno.Treeview',
        background=[('selected', '#DBEAFE')],
        foreground=[('selected', '#1D4ED8')],
    )

    estilo.configure(
        'Vertical.TScrollbar',
        gripcount=0,
        background='#CBD5E1',
        troughcolor='#F8FAFC',
        bordercolor='#F8FAFC',
        arrowcolor='#64748B',
        relief='flat',
        width=10,
    )
    estilo.map(
        'Vertical.TScrollbar',
        background=[('active', '#94A3B8')],
    )
    estilo.configure(
        'Horizontal.TScrollbar',
        gripcount=0,
        background='#CBD5E1',
        troughcolor='#F8FAFC',
        bordercolor='#F8FAFC',
        arrowcolor='#64748B',
        relief='flat',
        height=10,
    )
    estilo.map(
        'Horizontal.TScrollbar',
        background=[('active', '#94A3B8')],
    )


class CampoRedondeado(tk.Frame):
    """Input de texto con esquinas moderadamente redondeadas (radio=6px) y anillo de enfoque."""

    def __init__(self, padre, textvariable=None, placeholder='', prefijo='', bg_contenedor=None, alto=36, radio=6, ancho=None):
        bg_padre = bg_contenedor or getattr(padre, 'color_superficie', padre.cget('bg'))
        kw_frame = {'bg': bg_padre}
        if ancho:
            kw_frame['width'] = ancho
        super().__init__(padre, height=alto, **kw_frame)
        self.pack_propagate(False)

        self.alto = alto
        self.radio = radio
        self.prefijo = prefijo
        self.placeholder = placeholder
        self._tiene_placeholder = False
        self._enfocado = False
        self._hover = False

        self.canvas = tk.Canvas(self, bg=bg_padre, highlightthickness=0, bd=0, height=alto)
        self.canvas.pack(fill='both', expand=True)

        kw_entry = {
            'bd': 0,
            'relief': 'flat',
            'highlightthickness': 0,
            'bg': PALETA['input_bg'],
            'fg': PALETA['texto_principal'],
            'insertbackground': PALETA['primario'],
            'font': FUENTES['normal'],
        }
        if textvariable is not None:
            kw_entry['textvariable'] = textvariable
        self.entry = tk.Entry(self.canvas, **kw_entry)
        self._win_entry = self.canvas.create_window(12, alto // 2, window=self.entry, anchor='w')

        self.canvas.bind('<Configure>', self._redibujar)
        self.canvas.bind('<Button-1>', lambda _: self.entry.focus_set())
        for w in (self.canvas, self.entry):
            w.bind('<Enter>', self._al_entrar, add='+')
            w.bind('<Leave>', self._al_salir, add='+')
        self.entry.bind('<FocusIn>', self._al_enfocar, add='+')
        self.entry.bind('<FocusOut>', self._al_desenfocar, add='+')

        if self.placeholder and not self.entry.get():
            self._poner_placeholder()

    def _poner_placeholder(self):
        if not self.placeholder or self._enfocado:
            return
        if not self.entry.get():
            self._tiene_placeholder = True
            self.entry.configure(fg=PALETA['placeholder'])
            self.entry.insert(0, self.placeholder)

    def _quitar_placeholder(self):
        if self._tiene_placeholder:
            self._tiene_placeholder = False
            self.entry.delete(0, tk.END)
            self.entry.configure(fg=PALETA['texto_principal'])

    def _al_entrar(self, _=None):
        self._hover = True
        self._redibujar()

    def _al_salir(self, _=None):
        self._hover = False
        self._redibujar()

    def _al_enfocar(self, _=None):
        self._enfocado = True
        self._quitar_placeholder()
        self.entry.configure(bg=PALETA['input_focus_bg'])
        self._redibujar()

    def _al_desenfocar(self, _=None):
        self._enfocado = False
        self.entry.configure(bg=PALETA['input_bg'])
        self._poner_placeholder()
        self._redibujar()

    def _redibujar(self, _=None):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            return
        self.canvas.delete('fondo')

        if self._enfocado:
            dibujar_rect_redondeado(
                self.canvas, 0, 0, w, h, r=self.radio + 1,
                fill=PALETA['input_anillo'], outline=PALETA['input_anillo'], tags='fondo'
            )
            relleno = PALETA['input_focus_bg']
            borde = PALETA['input_focus']
        else:
            relleno = PALETA['input_bg']
            borde = PALETA['input_hover'] if self._hover else PALETA['input_borde']

        dibujar_rect_redondeado(
            self.canvas, 2, 2, w - 2, h - 2, r=self.radio,
            fill=relleno, outline=borde, width=1, tags='fondo'
        )
        self.entry.configure(bg=relleno)

        margen_izq = 12
        if self.prefijo:
            self.canvas.create_text(
                13, h // 2, text=self.prefijo, fill=PALETA['texto_secundario'],
                font=('Segoe UI', 9), anchor='w', tags='fondo'
            )
            margen_izq = 30

        self.canvas.coords(self._win_entry, margen_izq, h // 2)
        self.canvas.itemconfigure(self._win_entry, width=max(20, w - margen_izq - 12))
        self.canvas.tag_lower('fondo')

    def get(self):
        if self._tiene_placeholder:
            return ''
        return self.entry.get()

    def delete(self, first, last=None):
        self._tiene_placeholder = False
        self.entry.configure(fg=PALETA['texto_principal'])
        self.entry.delete(first, last)

    def insert(self, index, texto):
        self._quitar_placeholder()
        self.entry.configure(fg=PALETA['texto_principal'])
        self.entry.insert(index, texto)

    def set(self, valor):
        self.delete(0, tk.END)
        if valor:
            self.insert(0, str(valor))
        elif not self._enfocado:
            self._poner_placeholder()

    def focus_set(self):
        self.entry.focus_set()


class SelectorRedondeado(tk.Frame):
    """Selector desplegable con el mismo borde redondeado sutil (radio=6px) que CampoRedondeado."""

    def __init__(self, padre, values=None, readonly=False, placeholder='Seleccionar...', bg_contenedor=None, alto=36, radio=6, on_select=None):
        bg_padre = bg_contenedor or getattr(padre, 'color_superficie', padre.cget('bg'))
        super().__init__(padre, bg=bg_padre, height=alto)
        self.pack_propagate(False)

        self.valores = list(values or [])
        self.readonly = readonly
        self.placeholder = placeholder
        self.radio = radio
        self.on_select = on_select
        self._enfocado = False
        self._hover = False
        self._popup = None

        self.canvas = tk.Canvas(self, bg=bg_padre, highlightthickness=0, bd=0, height=alto, cursor='hand2' if readonly else 'xterm')
        self.canvas.pack(fill='both', expand=True)

        self.var = tk.StringVar()
        self.entry = tk.Entry(
            self.canvas,
            textvariable=self.var,
            bd=0,
            relief='flat',
            highlightthickness=0,
            bg=PALETA['input_bg'],
            fg=PALETA['texto_principal'],
            readonlybackground=PALETA['input_bg'],
            insertbackground=PALETA['primario'],
            font=FUENTES['normal'],
            cursor='hand2' if readonly else 'xterm',
        )
        if readonly:
            self.entry.configure(state='readonly')

        self._win_entry = self.canvas.create_window(12, alto // 2, window=self.entry, anchor='w')

        self.canvas.bind('<Configure>', self._redibujar)
        self.canvas.bind('<Button-1>', self._click_control)
        if readonly:
            self.entry.bind('<Button-1>', self._abrir_o_cerrar_popup)

        for w in (self.canvas, self.entry):
            w.bind('<Enter>', self._al_entrar, add='+')
            w.bind('<Leave>', self._al_salir, add='+')
        self.entry.bind('<FocusIn>', self._al_enfocar, add='+')
        self.entry.bind('<FocusOut>', self._al_desenfocar, add='+')
        self.entry.bind('<Down>', self._abrir_o_cerrar_popup)

    def __setitem__(self, key, value):
        if key == 'values':
            self.valores = list(value or [])
        else:
            super().__setitem__(key, value)

    def __getitem__(self, key):
        if key == 'values':
            return self.valores
        return super().__getitem__(key)

    def _al_entrar(self, _=None):
        self._hover = True
        self._redibujar()

    def _al_salir(self, _=None):
        self._hover = False
        self._redibujar()

    def _al_enfocar(self, _=None):
        self._enfocado = True
        self._redibujar()

    def _al_desenfocar(self, _=None):
        self._enfocado = False
        self._redibujar()

    def _click_control(self, event):
        w = self.canvas.winfo_width()
        if self.readonly or event.x >= w - 34:
            self._abrir_o_cerrar_popup()
        else:
            self.entry.focus_set()

    def _redibujar(self, _=None):
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 10 or h < 10:
            return
        self.canvas.delete('fondo')

        activo = self._enfocado or (self._popup is not None and self._popup.winfo_exists())
        if activo:
            dibujar_rect_redondeado(
                self.canvas, 0, 0, w, h, r=self.radio + 1,
                fill=PALETA['input_anillo'], outline=PALETA['input_anillo'], tags='fondo'
            )
            relleno = PALETA['input_focus_bg']
            borde = PALETA['input_focus']
        else:
            relleno = PALETA['input_bg']
            borde = PALETA['input_hover'] if self._hover else PALETA['input_borde']

        dibujar_rect_redondeado(
            self.canvas, 2, 2, w - 2, h - 2, r=self.radio,
            fill=relleno, outline=borde, width=1, tags='fondo'
        )
        self.entry.configure(bg=relleno, readonlybackground=relleno)

        # Icono desplegable sutil a la derecha
        cx = w - 18
        cy = h // 2
        color_flecha = PALETA['primario'] if activo else PALETA['texto_secundario']
        self.canvas.create_line(cx - 4, cy - 2, cx, cy + 2, cx + 4, cy - 2, fill=color_flecha, width=1.6, tags='fondo')

        self.canvas.coords(self._win_entry, 12, h // 2)
        self.canvas.itemconfigure(self._win_entry, width=max(20, w - 42))
        self.canvas.tag_lower('fondo')

    def _cerrar_popup(self, _=None):
        if self._popup is not None and self._popup.winfo_exists():
            self._popup.destroy()
        self._popup = None
        if self.winfo_exists():
            self._redibujar()

    def _abrir_o_cerrar_popup(self, _=None):
        if self._popup is not None and self._popup.winfo_exists():
            self._cerrar_popup()
            return
        if not self.valores:
            self.entry.focus_set()
            return

        self._popup = tk.Toplevel(self)
        self._popup.wm_overrideredirect(True)
        self._popup.configure(bg=PALETA['input_borde'])

        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height() + 3
        ancho = self.winfo_width()
        visibles = min(len(self.valores), 7)
        alto_popup = visibles * 32 + 4
        self._popup.geometry(f'{ancho}x{alto_popup}+{x}+{y}')

        marco = tk.Frame(self._popup, bg='#FFFFFF', bd=0)
        marco.pack(fill='both', expand=True, padx=1, pady=1)

        canvas_lista = tk.Canvas(marco, bg='#FFFFFF', highlightthickness=0, bd=0)
        frame_items = tk.Frame(canvas_lista, bg='#FFFFFF')
        if len(self.valores) > 7:
            sc = ttk.Scrollbar(marco, orient='vertical', command=canvas_lista.yview)
            canvas_lista.configure(yscrollcommand=sc.set)
            sc.pack(side='right', fill='y')
        canvas_lista.pack(side='left', fill='both', expand=True)
        win_id = canvas_lista.create_window((0, 0), window=frame_items, anchor='nw')

        def _ajustar_lista(_e=None):
            canvas_lista.configure(scrollregion=canvas_lista.bbox('all'))
            canvas_lista.itemconfigure(win_id, width=canvas_lista.winfo_width())

        frame_items.bind('<Configure>', _ajustar_lista)
        canvas_lista.bind('<Configure>', _ajustar_lista)

        valor_actual = self.var.get()
        for opcion in self.valores:
            es_sel = opcion == valor_actual
            bg_item = '#EFF6FF' if es_sel else '#FFFFFF'
            fg_item = PALETA['primario'] if es_sel else PALETA['texto_principal']
            lbl = tk.Label(
                frame_items,
                text=opcion,
                anchor='w',
                padx=12,
                pady=6,
                bg=bg_item,
                fg=fg_item,
                font=FUENTES['normal'],
                cursor='hand2',
            )
            lbl.pack(fill='x')
            lbl.bind('<Enter>', lambda e, w_lbl=lbl: w_lbl.configure(bg='#EFF6FF', fg=PALETA['primario']))
            lbl.bind('<Leave>', lambda e, w_lbl=lbl, bg0=bg_item, fg0=fg_item: w_lbl.configure(bg=bg0, fg=fg0))
            lbl.bind('<Button-1>', lambda e, val=opcion: self._seleccionar(val))

        self._popup.focus_set()
        self._popup.bind('<FocusOut>', self._cerrar_popup)
        self._popup.bind('<Escape>', self._cerrar_popup)
        self._redibujar()

    def _seleccionar(self, valor):
        self.set(valor)
        self._cerrar_popup()
        if callable(self.on_select):
            self.on_select(valor)

    def get(self):
        return self.var.get()

    def set(self, valor):
        self.var.set(str(valor) if valor is not None else '')


class BotonModerno(tk.Canvas):
    """Subclase de tk.Canvas para botones planos con esquinas moderadamente redondeadas (radio=6px)."""

    VARIANTES = {
        'primario': (PALETA['primario'], PALETA['primario_hover'], '#FFFFFF', PALETA['primario']),
        'peligro': (PALETA['peligro'], PALETA['peligro_hover'], '#FFFFFF', PALETA['peligro']),
        'secundario': (PALETA['neutro'], PALETA['neutro_hover'], PALETA['neutro_texto'], PALETA['neutro_borde']),
        'exito': (PALETA['exito'], PALETA['exito_hover'], '#FFFFFF', PALETA['exito']),
    }

    def __init__(self, padre, texto, comando, variante='primario', padx=16, pady=7, radio=6, bg_contenedor=None, **kwargs):
        bg_padre = bg_contenedor or getattr(padre, 'color_superficie', padre.cget('bg'))
        bg_n, bg_h, fg_t, borde_c = self.VARIANTES.get(variante, self.VARIANTES['primario'])
        self.texto = texto
        self.comando = comando
        self.bg_normal = bg_n
        self.bg_hover = bg_h
        self.fg_texto = fg_t
        self.borde_normal = borde_c
        self.radio = radio
        self._en_hover = False

        alto_est = pady * 2 + 20
        ancho_est = max(kwargs.pop('width', 0), len(texto) * 7 + padx * 2 + 8)
        super().__init__(
            padre,
            width=ancho_est,
            height=alto_est,
            bg=bg_padre,
            highlightthickness=0,
            bd=0,
            cursor='hand2',
        )
        self.bind('<Configure>', self._dibujar)
        self.bind('<Enter>', self._entrar)
        self.bind('<Leave>', self._salir)
        self.bind('<ButtonRelease-1>', self._ejecutar)

    def _entrar(self, _=None):
        self._en_hover = True
        self._dibujar()

    def _salir(self, _=None):
        self._en_hover = False
        self._dibujar()

    def _ejecutar(self, event):
        if 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height():
            if callable(self.comando):
                self.comando()

    def set_texto(self, nuevo_texto):
        self.texto = nuevo_texto
        self._dibujar()

    def _dibujar(self, _=None):
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 6 or h < 6:
            return
        self.delete('all')
        relleno = self.bg_hover if self._en_hover else self.bg_normal
        borde = self.bg_hover if self._en_hover and self.borde_normal == self.bg_normal else self.borde_normal
        dibujar_rect_redondeado(self, 1, 1, w - 1, h - 1, r=self.radio, fill=relleno, outline=borde, width=1)
        self.create_text(w // 2, h // 2, text=self.texto, fill=self.fg_texto, font=FUENTES['boton'])


class Tarjeta(tk.Frame):
    """Contenedor tipo Card con esquinas sutilmente redondeadas (radio=9px) y sombra ligera."""

    def __init__(self, padre, padding=18, radio=9, bg_externo=None, **kwargs):
        bg_out = bg_externo or padre.cget('bg')
        super().__init__(padre, bg=bg_out, bd=0, highlightthickness=0, **kwargs)
        self.radio = radio

        self.color_superficie = PALETA['tarjeta_bg']
        self._lienzo = tk.Canvas(self, bg=bg_out, highlightthickness=0, bd=0)
        self._lienzo.place(x=0, y=0, relwidth=1, relheight=1, bordermode='outside')
        tk.Misc.lower(self._lienzo)

        self.configure(padx=padding, pady=padding)
        self.bind('<Configure>', self._redibujar_fondo)

    def _redibujar_fondo(self, _=None):
        w = self.winfo_width()
        h = self.winfo_height()
        if w < 12 or h < 12:
            return
        self._lienzo.delete('all')
        # Sombra sutil inferior
        dibujar_rect_redondeado(
            self._lienzo, 2, 3, w - 1, h - 1, r=self.radio,
            fill=PALETA['tarjeta_sombra'], outline=PALETA['tarjeta_sombra']
        )
        # Superficie blanca principal
        dibujar_rect_redondeado(
            self._lienzo, 1, 1, w - 2, h - 3, r=self.radio,
            fill=PALETA['tarjeta_bg'], outline=PALETA['borde'], width=1
        )
