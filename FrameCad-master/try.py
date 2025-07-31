import tkinter as tk
import ezdxf

# Parámetros de diseño (en cm)
M_LARGO = 400
M_GROSOR = 15
PUERTA_ANCHO = 90
PUERTA_X = 100
VENTANA_ANCHO = 120
VENTANA_X = (M_LARGO - VENTANA_ANCHO) / 2

# Escala para visualización (1 cm = 2 px)
ESCALA = 3

def dibujar(canvas):
    canvas.delete("all")
    
    # Convertir cm a px
    def esc(x): return x * ESCALA

    # Muro
    canvas.create_rectangle(
        esc(0), esc(0),
        esc(M_LARGO), esc(M_GROSOR),
        fill="gray", outline="black"
    )

    # Puerta (línea en borde inferior)
    canvas.create_line(
        esc(PUERTA_X), esc(0),
        esc(PUERTA_X + PUERTA_ANCHO), esc(0),
        fill="brown", width=3
    )

    # Ventana (línea en borde superior)
    canvas.create_line(
        esc(VENTANA_X), esc(M_GROSOR),
        esc(VENTANA_X + VENTANA_ANCHO), esc(M_GROSOR),
        fill="blue", width=3
    )

def exportar_dxf():
    doc = ezdxf.new()
    msp = doc.modelspace()

    # Muro
    msp.add_lwpolyline([
        (0, 0),
        (M_LARGO, 0),
        (M_LARGO, M_GROSOR),
        (0, M_GROSOR),
        (0, 0)
    ], close=True)

    # Puerta
    msp.add_line((PUERTA_X, 0), (PUERTA_X + PUERTA_ANCHO, 0))

    # Ventana
    msp.add_line((VENTANA_X, M_GROSOR), (VENTANA_X + VENTANA_ANCHO, M_GROSOR))

    doc.saveas("muro_con_vista.dxf")
    status_label.config(text="✅ Exportado como muro_con_vista.dxf")

# Interfaz gráfica
root = tk.Tk()
root.title("Diseño de Muro con Vista Previa")

canvas = tk.Canvas(root, width=ESCALA*M_LARGO + 20, height=ESCALA*M_GROSOR + 50, bg="white")
canvas.pack(padx=10, pady=10)

btn_exportar = tk.Button(root, text="Exportar a DXF", command=exportar_dxf)
btn_exportar.pack()

status_label = tk.Label(root, text="")
status_label.pack()

dibujar(canvas)
root.mainloop()

