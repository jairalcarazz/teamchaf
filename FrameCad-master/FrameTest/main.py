import tkinter as tk
from gui.main_window import MainWindow

def main():
    """Función principal - inicia la aplicación"""
    root = tk.Tk()
    root.title("Wall Designer - Software de Diseño de Muros Prefabricados")
    root.geometry("1200x800")
    root.minsize(800, 600)
    
    # Crear la ventana principal
    app = MainWindow(root)
    
    # Iniciar el loop principal
    root.mainloop()

if __name__ == "__main__":
    main()
