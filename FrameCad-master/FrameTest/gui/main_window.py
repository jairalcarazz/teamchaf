
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
from gui.canvas_widget import CanvasWidget
from gui.toolbar import Toolbar
from core.project import Project

class MainWindow:
    def __init__(self, root):
        self.root = root
        self.project = Project()
        
        # Configurar el layout principal
        self.setup_layout()
        
        # Configurar menús
        self.setup_menus()
        
        # Configurar eventos de teclado
        self.setup_shortcuts()
    
    def setup_layout(self):
        """Configura el layout principal de la ventana"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Toolbar superior
        self.toolbar = Toolbar(main_frame, self)
        self.toolbar.pack(side=tk.TOP, fill=tk.X, pady=(0, 5))
        
        # Frame central con canvas y panel de propiedades
        center_frame = ttk.Frame(main_frame)
        center_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas de dibujo (lado izquierdo)
        canvas_frame = ttk.LabelFrame(center_frame, text="Área de Diseño")
        canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.canvas_widget = CanvasWidget(canvas_frame, self.project)
        self.canvas_widget.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Panel de propiedades (lado derecho)
        self.setup_properties_panel(center_frame)
        
        # Barra de estado (parte inferior)
        self.setup_status_bar(main_frame)
    
    def setup_properties_panel(self, parent):
        """Configura el panel de propiedades"""
        props_frame = ttk.LabelFrame(parent, text="Propiedades")
        props_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 0))
        props_frame.config(width=250)
        
        # Información del proyecto
        project_frame = ttk.LabelFrame(props_frame, text="Proyecto")
        project_frame.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Label(project_frame, text="Nombre:").pack(anchor=tk.W, padx=5)
        self.project_name_var = tk.StringVar(value="Nuevo Proyecto")
        ttk.Entry(project_frame, textvariable=self.project_name_var).pack(fill=tk.X, padx=5, pady=(0, 5))
        
        # Propiedades del muro seleccionado
        wall_frame = ttk.LabelFrame(props_frame, text="Muro Seleccionado")
        wall_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Longitud
        ttk.Label(wall_frame, text="Longitud (ft):").pack(anchor=tk.W, padx=5)
        self.wall_length_var = tk.StringVar()
        ttk.Entry(wall_frame, textvariable=self.wall_length_var, state="readonly").pack(fill=tk.X, padx=5)
        
        # Altura
        ttk.Label(wall_frame, text="Altura (ft):").pack(anchor=tk.W, padx=5)
        self.wall_height_var = tk.StringVar(value="8.0")
        ttk.Entry(wall_frame, textvariable=self.wall_height_var).pack(fill=tk.X, padx=5)
        
        # Grosor
        ttk.Label(wall_frame, text="Grosor (in):").pack(anchor=tk.W, padx=5)
        self.wall_thickness_var = tk.StringVar(value="6.0")
        ttk.Entry(wall_frame, textvariable=self.wall_thickness_var).pack(fill=tk.X, padx=5, pady=(0, 5))
        
        # Lista de muros
        list_frame = ttk.LabelFrame(props_frame, text="Lista de Muros")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Treeview para mostrar muros
        self.walls_tree = ttk.Treeview(list_frame, columns=("Length", "Height"), show="tree headings")
        self.walls_tree.heading("#0", text="Muro")
        self.walls_tree.heading("Length", text="Long.")
        self.walls_tree.heading("Height", text="Alt.")
        self.walls_tree.column("#0", width=60)
        self.walls_tree.column("Length", width=50)
        self.walls_tree.column("Height", width=50)
        
        # Scrollbar para la lista
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.walls_tree.yview)
        self.walls_tree.configure(yscrollcommand=scrollbar.set)
        
        self.walls_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=5)
    
    def setup_status_bar(self, parent):
        """Configura la barra de estado"""
        status_frame = ttk.Frame(parent)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(5, 0))
        
        self.status_var = tk.StringVar(value="Listo - Haz clic y arrastra para dibujar muros")
        status_label = ttk.Label(status_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_label.pack(fill=tk.X)
        
        # Coordenadas del mouse
        self.coords_var = tk.StringVar(value="X: 0, Y: 0")
        coords_label = ttk.Label(status_frame, textvariable=self.coords_var, relief=tk.SUNKEN)
        coords_label.pack(side=tk.RIGHT)
    
    def setup_menus(self):
        """Configura el menú principal"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menú Archivo
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=file_menu)
        file_menu.add_command(label="Nuevo", command=self.new_project, accelerator="Ctrl+N")
        file_menu.add_command(label="Abrir...", command=self.open_project, accelerator="Ctrl+O")
        file_menu.add_command(label="Guardar", command=self.save_project, accelerator="Ctrl+S")
        file_menu.add_command(label="Guardar como...", command=self.save_project_as)
        file_menu.add_separator()
        file_menu.add_command(label="Salir", command=self.root.quit)
        
        # Menú Editar
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Editar", menu=edit_menu)
        edit_menu.add_command(label="Deshacer", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Rehacer", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Limpiar todo", command=self.clear_all)
        
        # Menú Panelización
        panel_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Panelización", menu=panel_menu)
        panel_menu.add_command(label="Panelizar muros", command=self.panelize_walls)
        panel_menu.add_command(label="Optimizar cortes", command=self.optimize_cuts)
        panel_menu.add_command(label="Mostrar desperdicios", command=self.show_waste)
        
        # Menú Reportes
        reports_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Reportes", menu=reports_menu)
        reports_menu.add_command(label="Lista de materiales", command=self.generate_material_list)
        reports_menu.add_command(label="Exportar a Excel", command=self.export_excel)
        
        # Menú Ayuda
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Ayuda", menu=help_menu)
        help_menu.add_command(label="Acerca de", command=self.show_about)
    
    def setup_shortcuts(self):
        """Configura los atajos de teclado"""
        self.root.bind("<Control-n>", lambda e: self.new_project())
        self.root.bind("<Control-o>", lambda e: self.open_project())
        self.root.bind("<Control-s>", lambda e: self.save_project())
        self.root.bind("<Control-z>", lambda e: self.undo())
        self.root.bind("<Control-y>", lambda e: self.redo())
    
    # Métodos de manejo de archivos
    def new_project(self):
        """Crear nuevo proyecto"""
        if messagebox.askyesno("Nuevo Proyecto", "¿Deseas crear un nuevo proyecto? Se perderán los cambios no guardados."):
            self.project = Project()
            self.canvas_widget.project = self.project
            self.canvas_widget.clear_canvas()
            self.update_walls_list()
            self.update_status("Nuevo proyecto creado")
    
    def open_project(self):
        """Abrir proyecto existente"""
        filename = filedialog.askopenfilename(
            title="Abrir Proyecto",
            filetypes=[("Wall Designer Files", "*.wdp"), ("All Files", "*.*")]
        )
        if filename:
            try:
                self.project.load_from_file(filename)
                self.canvas_widget.project = self.project
                self.canvas_widget.redraw_all()
                self.update_walls_list()
                self.update_status(f"Proyecto cargado: {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir el archivo: {str(e)}")
    
    def save_project(self):
        """Guardar proyecto actual"""
        if hasattr(self.project, 'filename') and self.project.filename:
            self.project.save_to_file(self.project.filename)
            self.update_status("Proyecto guardado")
        else:
            self.save_project_as()
    
    def save_project_as(self):
        """Guardar proyecto con nuevo nombre"""
        filename = filedialog.asksaveasfilename(
            title="Guardar Proyecto",
            defaultextension=".wdp",
            filetypes=[("Wall Designer Files", "*.wdp"), ("All Files", "*.*")]
        )
        if filename:
            self.project.save_to_file(filename)
            self.update_status(f"Proyecto guardado como: {filename}")
    
    # Métodos de edición
    def undo(self):
        """Deshacer última acción"""
        # TODO: Implementar sistema de undo/redo
        self.update_status("Función de deshacer pendiente de implementar")
    
    def redo(self):
        """Rehacer acción"""
        # TODO: Implementar sistema de undo/redo
        self.update_status("Función de rehacer pendiente de implementar")
    
    def clear_all(self):
        """Limpiar todo el proyecto"""
        if messagebox.askyesno("Limpiar Todo", "¿Estás seguro de que deseas eliminar todos los muros?"):
            self.project.clear_all()
            self.canvas_widget.clear_canvas()
            self.update_walls_list()
            self.update_status("Proyecto limpiado")
    
    # Métodos de panelización
    def panelize_walls(self):
        """Panelizar todos los muros"""
        if not self.project.walls:
            messagebox.showwarning("Sin Muros", "No hay muros para panelizar")
            return
        
        # TODO: Implementar panelización
        messagebox.showinfo("Panelización", "Función de panelización pendiente de implementar")
    
    def optimize_cuts(self):
        """Optimizar cortes"""
        messagebox.showinfo("Optimización", "Función de optimización pendiente de implementar")
    
    def show_waste(self):
        """Mostrar desperdicios"""
        messagebox.showinfo("Desperdicios", "Cálculo de desperdicios pendiente de implementar")
    
    # Métodos de reportes
    def generate_material_list(self):
        """Generar lista de materiales"""
        messagebox.showinfo("Lista de Materiales", "Generación de reportes pendiente de implementar")
    
    def export_excel(self):
        """Exportar a Excel"""
        messagebox.showinfo("Exportar Excel", "Exportación a Excel pendiente de implementar")
    
    def show_about(self):
        """Mostrar información sobre la aplicación"""
        messagebox.showinfo(
            "Acerca de Wall Designer",
            "Wall Designer v1.0\n\n"
            "Software de diseño y panelización\n"
            "de muros prefabricados\n\n"
            "Desarrollado en Python con Tkinter"
        )
    
    # Métodos de utilidad
    def update_status(self, message):
        """Actualizar mensaje en la barra de estado"""
        self.status_var.set(message)
    
    def update_coordinates(self, x, y):
        """Actualizar coordenadas del mouse"""
        self.coords_var.set(f"X: {x:.1f}, Y: {y:.1f}")
    
    def update_walls_list(self):
        """Actualizar la lista de muros en el panel de propiedades"""
        # Limpiar lista actual
        self.walls_tree.delete(*self.walls_tree.get_children())
        
        # Agregar muros
        for i, wall in enumerate(self.project.walls):
            self.walls_tree.insert("", tk.END, text=f"Muro {i+1}",
                                 values=(f"{wall.length:.1f}", f"{wall.height:.1f}"))
    
    def update_wall_properties(self, wall):
        """Actualizar propiedades del muro seleccionado"""
        if wall:
            self.wall_length_var.set(f"{wall.length:.2f}")
            self.wall_height_var.set(f"{wall.height:.2f}")
            self.wall_thickness_var.set(f"{wall.thickness:.2f}")

