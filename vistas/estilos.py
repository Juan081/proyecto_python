import tkinter as tk
from tkinter import ttk

# Paleta de colores moderna (inspirada en paneles administrativos profesionales)
PALETA = {
    'sidebar_bg': '#0F172A',       # Azul pizarra muy oscuro
    'sidebar_hover': '#1E293B',    # Hover en menú lateral
    'sidebar_activo': '#2563EB',   # Azul primario activo
    'sidebar_texto': '#CBD5E1',    # Texto secundario lateral
    'sidebar_blanco': '#FFFFFF',   # Texto activo lateral
    'fondo_app': '#F1F5F9',        # Gris azulado muy claro para el área de trabajo
    'tarjeta_bg': '#FFFFFF',       # Blanco puro para contenedores
    'borde': '#E2E8F0',            # Borde sutil de tarjetas y divisores
    'texto_principal': '#0F172A',  # Títulos y datos principales
    'texto_secundario': '#64748B', # Subtítulos y etiquetas
    'primario': '#2563EB',         # Botón principal
    'primario_hover': '#1D4ED8',
    'exito': '#16A34A',            # Estado aprobado / positivo
    'exito_bg': '#DCFCE7',
    'peligro': '#DC2626',          # Botón eliminar / desaprobado
    'peligro_hover': '#B91C1C',
    'peligro_bg': '#FEE2E2',
    'neutro': '#E2E8F0',           # Botón secundario
    'neutro_hover': '#CBD5E1',
    'neutro_texto': '#1E293B',
    'acento_morado': '#7C3AED',
    'acento_ambar': '#D97706',
}

FUENTES = {
    'titulo_app': ('Segoe UI', 14, 'bold'),
    'titulo_vista': ('Segoe UI', 18, 'bold'),
    'subtitulo': ('Segoe UI', 10),
    'seccion': ('Segoe UI', 11, 'bold'),
    'etiqueta': ('Segoe UI', 9, 'bold'),
    'normal': ('Segoe UI', 10),
    'boton': ('Segoe UI', 9, 'bold'),
    'menu': ('Segoe UI', 10, 'bold'),
    'kpi_valor': ('Segoe UI', 20, 'bold'),
    'kpi_titulo': ('Segoe UI', 9, 'bold'),
    'mono': ('Consolas', 10),
}


def centrar_ventana(ventana, ancho, alto):
    """Calcula la posición exacta para abrir la ventana centrada en el monitor."""
    ventana.update_idletasks()
    ancho_pantalla = ventana.winfo_screenwidth()
    alto_pantalla = ventana.winfo_screenheight()
    x = max(0, (ancho_pantalla - ancho) // 2)
    y = max(0, (alto_pantalla - alto - 40) // 2)
    ventana.geometry(f'{ancho}x{alto}+{x}+{y}')


def configurar_estilos_ttk(root):
    """Configura el tema visual moderno para tablas, selectores y barras de desplazamiento."""
    estilo = ttk.Style(root)
    if 'clam' in estilo.theme_names():
        estilo.theme_use('clam')

    estilo.configure(
        'Moderno.Treeview',
        background=PALETA['tarjeta_bg'],
        foreground=PALETA['texto_principal'],
        fieldbackground=PALETA['tarjeta_bg'],
        rowheight=32,
        borderwidth=0,
        font=FUENTES['normal'],
    )
    estilo.configure(
        'Moderno.Treeview.Heading',
        background='#F8FAFC',
        foreground='#334155',
        font=FUENTES['etiqueta'],
        borderwidth=0,
        relief='flat',
        padding=(8, 8),
    )
    estilo.map(
        'Moderno.Treeview.Heading',
        background=[('active', '#E2E8F0')],
    )
    estilo.map(
        'Moderno.Treeview',
        background=[('selected', '#DBEAFE')],
        foreground=[('selected', '#1E40AF')],
    )

    estilo.configure(
        'Moderno.TCombobox',
        fieldbackground='#FFFFFF',
        background='#E2E8F0',
        foreground=PALETA['texto_principal'],
        arrowcolor='#334155',
        bordercolor='#CBD5E1',
        lightcolor='#CBD5E1',
        darkcolor='#CBD5E1',
        padding=5,
    )
    estilo.map(
        'Moderno.TCombobox',
        fieldbackground=[('readonly', '#FFFFFF')],
        selectbackground=[('readonly', '#FFFFFF')],
        selectforeground=[('readonly', PALETA['texto_principal'])],
    )

    estilo.configure(
        'Vertical.TScrollbar',
        gripcount=0,
        background='#CBD5E1',
        troughcolor='#F8FAFC',
        bordercolor='#F8FAFC',
        arrowcolor='#64748B',
        relief='flat',
    )


class BotonModerno(tk.Button):
    """Subclase de tk.Button con diseño plano y transición suave al pasar el cursor."""

    VARIANTES = {
        'primario': (PALETA['primario'], PALETA['primario_hover'], '#FFFFFF'),
        'peligro': (PALETA['peligro'], PALETA['peligro_hover'], '#FFFFFF'),
        'secundario': (PALETA['neutro'], PALETA['neutro_hover'], PALETA['neutro_texto']),
        'exito': (PALETA['exito'], '#15803D', '#FFFFFF'),
    }

    def __init__(self, padre, texto, comando, variante='primario', **kwargs):
        bg_normal, bg_hover, fg_texto = self.VARIANTES.get(variante, self.VARIANTES['primario'])
        self.bg_normal = bg_normal
        self.bg_hover = bg_hover
        super().__init__(
            padre,
            text=texto,
            command=comando,
            bg=bg_normal,
            fg=fg_texto,
            activebackground=bg_hover,
            activeforeground=fg_texto,
            font=FUENTES['boton'],
            relief='flat',
            bd=0,
            padx=kwargs.pop('padx', 14),
            pady=kwargs.pop('pady', 7),
            cursor='hand2',
            **kwargs,
        )
        self.bind('<Enter>', lambda _: self.configure(bg=self.bg_hover))
        self.bind('<Leave>', lambda _: self.configure(bg=self.bg_normal))


class Tarjeta(tk.Frame):
    """Subclase de tk.Frame que simula un contenedor tipo Card con borde sutil."""

    def __init__(self, padre, padding=16, **kwargs):
        super().__init__(
            padre,
            bg=PALETA['tarjeta_bg'],
            highlightbackground=PALETA['borde'],
            highlightthickness=1,
            padx=padding,
            pady=padding,
            **kwargs,
        )
