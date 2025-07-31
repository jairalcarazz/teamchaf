import tkinter as tk
from tkinter import ttk

class Toolbar:
    def __init__(self, parent, main_window):
        self.parent = parent
        self.main_window = main_window
        
        # Frame principal del toolbar
        self.frame = ttk.Frame(parent)
        
        # Herramientas de dibujo
        tools_frame = ttk.LabelFrame(self.frame, text="Herramientas")
        tools_frame.pack(side=tk.LEFT, padx=(0, 5))
        
        self.tool_var = tk.StringVar(value="wall")
        
        ttk.Radiobutton(tools_frame, text="Seleccionar", variable=self.tool_var, 
                       value="select").pack(side=tk.LEFT, padx=2)
        ttk.Radiobutton(tools_frame, text="Muro", variable=self.tool_var, 
                       value="wall").pack(side=tk.LEFT, padx=2)
        ttk.Radiobutton(tools_frame, text="Dimensión", variable=self.tool_var, 
                       value="dimension").pack(side=tk.LEFT, padx=2)
        
        # Herramientas de vista
        view_frame = ttk.LabelFrame(self.frame, text="Vista")
        view_frame.pack(side=tk.LEFT, padx=(0, 5))
        
        ttk.Button(view_frame, text="Zoom +", command=self.zoom_in).pack(side=tk.LEFT, padx=2)
        ttk.Button(view_frame, text="Zoom -", command=self.zoom_out).pack(side=tk.LEFT, padx=2)
        ttk.Button(view_frame, text="Zoom Todo", command=self.zoom_all).pack(side=tk.LEFT, padx=2)
        
        # Configuración de snap
        snap_frame = ttk.LabelFrame(self.frame, text="Ajuste")
        snap_frame.pack(side=tk.LEFT, padx=(0, 5))
        
        self.snap_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(snap_frame, text="Snap Grid", variable=self.snap_var).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(snap_frame, text="Grid:").pack(side=tk.LEFT, padx=(5, 2))
        self.grid_size_var = tk.StringVar(value="12")
        grid_combo = ttk.Combobox(snap_frame, textvariable=self.grid_size_var, 
                                 values=["6", "12", "24", "48"], width=5)
        grid_combo.pack(side=tk.LEFT, padx=2)
    
    def pack(self, **kwargs):
        """Método para hacer pack del frame principal"""
        self.frame.pack(**kwargs)
    
    def get_current_tool(self):
        """Obtener herramienta actual"""
        return self.tool_var.get()
    
    def is_snap_enabled(self):
        """Verificar si snap está habilitado"""
        return self.snap_var.get()
    
    def get_grid_size(self):
        """Obtener tamaño de grid"""
        try:
            return float(self.grid_size_var.get())
        except ValueError:
            return 12.0
    
    def zoom_in(self):
        """Hacer zoom in"""
        self.main_window.canvas_widget.zoom_in()
    
    def zoom_out(self):
        """Hacer zoom out"""
        self.main_window.canvas_widget.zoom_out()
    
    def zoom_all(self):
        """Zoom para ver todo"""
        self.main_window.canvas_widget.zoom_all()
