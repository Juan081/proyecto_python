import tkinter as tk
from vistas.estudiantes_view import VentanaEstudiantes


def iniciar_aplicacion():
    ventana = tk.Tk()
    ventana.title("Sistema de Análisis de Rendimiento Académico")
    ventana.geometry("900x620")
    ventana.resizable(False, False)
    ventana.configure(bg="#F4F6F9")

    tk.Label(
        ventana,
        text="SISTEMA DE ANÁLISIS DE RENDIMIENTO ACADÉMICO",
        font=("Arial", 18, "bold"),
        bg="#F4F6F9",
        fg="#1E3A5F",
        wraplength=820
    ).pack(pady=(35, 10))

    tk.Label(
        ventana,
        text="Panel principal de administración académica",
        font=("Arial", 11),
        bg="#F4F6F9",
        fg="#555555"
    ).pack(pady=5)

    panel = tk.Frame(ventana, bg="#F4F6F9")
    panel.pack(pady=35)

    tk.Button(
        panel, text="Estudiantes", width=28, height=2,
        font=("Arial", 12, "bold"), bg="#1E3A5F", fg="white",
        command=lambda: VentanaEstudiantes(ventana)
    ).pack(pady=8)

    for modulo in ["Cursos", "Calificaciones", "Asistencias", "Análisis académico"]:
        tk.Button(
            panel, text=modulo, width=28, height=2,
            font=("Arial", 12), state="disabled"
        ).pack(pady=8)

    tk.Label(
        ventana,
        text="Versión inicial: módulo de estudiantes habilitado",
        font=("Arial", 9),
        bg="#F4F6F9",
        fg="#666666"
    ).pack(side="bottom", pady=20)

    ventana.mainloop()


if __name__ == "__main__":
    iniciar_aplicacion()
