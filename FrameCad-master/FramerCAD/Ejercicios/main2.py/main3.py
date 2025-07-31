import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from math import sqrt, cos, sin, atan2, pi
from PIL import Image, ImageTk
import json

class HouseDraftingTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional House Drafting Tool")
        self.root.state('zoomed')  # Maximizar ventana
        
        # Constants - Área de trabajo expandida
        self.WORLD_WIDTH, self.WORLD_HEIGHT = 10000, 10000
        self.VIEWPORT_WIDTH, self.VIEWPORT_HEIGHT = 1000, 800
        self.GRID_SIZE_PX = 12  # 1 pie = 12 píxeles por defecto
        
        # Zoom y navegación
        self.zoom_level = 1.0
        self.min_zoom = 0.1
        self.max_zoom = 5.0
        self.pan_x = 0
        self.pan_y = 0
        
        # Sistema de medidas
        self.use_imperial = True  # True para pies/pulgadas, False para métrico
        self.pixels_per_foot = 12
        
        # Colores
        self.COLORS = {
            'WHITE': '#FFFFFF',
            'BLACK': '#000000',
            'RED': '#FF0000',
            'BLUE': '#0066CC',      # Muros sin plywood
            'PINK': '#FF69B4',      # Muros con plywood
            'GRAY': '#C8C8C8',
            'LIGHT_GRAY': '#E0E0E0',
            'GREEN': '#00AA00',     # Ventanas
            'ORANGE': '#FF8800',    # Postes
            'PURPLE': '#8800AA'
        }
        
        # Dimensiones de madera estándar US (en pulgadas)
        self.LUMBER_SIZES = {
            '2x4': (1.5, 3.5),
            '2x6': (1.5, 5.5),
            '2x8': (1.5, 7.25),
            '2x10': (1.5, 9.25),
            '2x12': (1.5, 11.25)
        }
        
        # LVL sizes
        self.LVL_SIZES = {
            '1-3/4" x 7-1/4"': (1.75, 7.25),
            '1-3/4" x 9-1/4"': (1.75, 9.25),
            '1-3/4" x 11-1/4"': (1.75, 11.25),
            '1-3/4" x 14"': (1.75, 14),
            '1-3/4" x 16"': (1.75, 16),
            '1-3/4" x 18"': (1.75, 18),
            '1-3/4" x 24"': (1.75, 24)
        }
        
        # Variables de dibujo
        self.drawing_mode = "wall"  # wall, window, post
        self.drawing = False
        self.current_wall = []
        self.walls = []  # (points, lumber_size, has_plywood, thickness_px)
        self.windows = []  # (wall_index, position, window_config)
        self.posts = []   # (position, post_config)
        
        # Configuración actual
        self.current_lumber_size = '2x4'
        self.current_has_plywood = False
        self.show_grid = True
        self.snap_to_grid = True
        
        # Background image
        self.background_image = None
        self.background_scale = 1.0
        self.background_offset_x = 0
        self.background_offset_y = 0
        
        # Window configurations
        self.window_configs = []
        self.current_window_config = None
        
        # Post configurations  
        self.post_configs = []
        self.current_post_config = None
        
        # Create UI
        self.create_widgets()
        self.setup_bindings()
        
        # Inicializar configuraciones por defecto
        self.init_default_configs()
        
    def create_widgets(self):
        # Frame principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frame para canvas y scrollbars
        canvas_frame = ttk.Frame(main_frame)
        canvas_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Canvas principal
        self.canvas = tk.Canvas(canvas_frame, 
                               width=self.VIEWPORT_WIDTH, 
                               height=self.VIEWPORT_HEIGHT,
                               bg=self.COLORS['WHITE'], 
                               cursor="cross")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Panel de control derecho
        self.create_control_panel(main_frame)
        
        # Barra de estado
        self.status_bar = ttk.Label(self.root, text="Listo | Zoom: 100% | Pos: (0, 0)")
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Dibujar grid inicial
        self.update_display()
        
    def create_control_panel(self, parent):
        # Panel de control
        control_frame = ttk.Frame(parent, width=300)
        control_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        control_frame.pack_propagate(False)
        
        # Notebook para organizar controles
        notebook = ttk.Notebook(control_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Tab 1: Configuración General
        self.create_general_tab(notebook)
        
        # Tab 2: Muros
        self.create_walls_tab(notebook)
        
        # Tab 3: Ventanas
        self.create_windows_tab(notebook)
        
        # Tab 4: Postes
        self.create_posts_tab(notebook)
        
        # Tab 5: Background
        self.create_background_tab(notebook)
        
    def create_general_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="General")
        
        # Sistema de medidas
        ttk.Label(frame, text="Sistema de Medidas:").pack(pady=(10, 0))
        self.units_var = tk.StringVar(value="Imperial")
        units_combo = ttk.Combobox(frame, textvariable=self.units_var, 
                                  values=["Imperial (ft/in)", "Métrico (m/cm)"],
                                  state="readonly")
        units_combo.pack(pady=5)
        units_combo.bind('<<ComboboxSelected>>', self.on_units_change)
        
        # Escala
        ttk.Label(frame, text="Escala (píxeles por pie):").pack(pady=(10, 0))
        self.scale_var = tk.IntVar(value=12)
        scale_spinbox = tk.Spinbox(frame, from_=6, to=48, textvariable=self.scale_var,
                                  command=self.on_scale_change)
        scale_spinbox.pack(pady=5)
        
        # Controles de vista
        ttk.Separator(frame, orient='horizontal').pack(fill=tk.X, pady=10)
        ttk.Label(frame, text="Vista:").pack()
        
        view_frame = ttk.Frame(frame)
        view_frame.pack(pady=5)
        
        ttk.Button(view_frame, text="Zoom +", command=self.zoom_in).pack(side=tk.LEFT, padx=2)
        ttk.Button(view_frame, text="Zoom -", command=self.zoom_out).pack(side=tk.LEFT, padx=2)
        ttk.Button(view_frame, text="Fit", command=self.zoom_fit).pack(side=tk.LEFT, padx=2)
        
        # Grid toggle
        self.grid_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="Mostrar Grid", 
                       variable=self.grid_var,
                       command=self.toggle_grid).pack(pady=5)
        
        # Snap toggle
        self.snap_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="Snap to Grid", 
                       variable=self.snap_var,
                       command=self.toggle_snap).pack(pady=5)
        
        # Limpiar todo
        ttk.Button(frame, text="Limpiar Todo", command=self.clear_all).pack(pady=10)
        
    def create_walls_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Muros")
        
        # Modo de dibujo
        ttk.Label(frame, text="Modo:").pack(pady=(10, 0))
        self.mode_var = tk.StringVar(value="wall")
        mode_frame = ttk.Frame(frame)
        mode_frame.pack(pady=5)
        
        ttk.Radiobutton(mode_frame, text="Muro", variable=self.mode_var, 
                       value="wall", command=self.change_mode).pack(anchor=tk.W)
        
        # Tamaño de madera
        ttk.Label(frame, text="Tamaño de Madera:").pack(pady=(10, 0))
        self.lumber_var = tk.StringVar(value='2x4')
        lumber_combo = ttk.Combobox(frame, textvariable=self.lumber_var,
                                   values=list(self.LUMBER_SIZES.keys()),
                                   state="readonly")
        lumber_combo.pack(pady=5)
        lumber_combo.bind('<<ComboboxSelected>>', self.on_lumber_change)
        
        # Plywood
        self.plywood_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame, text="Con Plywood", 
                       variable=self.plywood_var,
                       command=self.on_plywood_change).pack(pady=5)
        
        # Información del muro
        info_frame = ttk.LabelFrame(frame, text="Info del Muro Actual")
        info_frame.pack(fill=tk.X, pady=10)
        
        self.wall_info_label = ttk.Label(info_frame, text="2x4 sin plywood")
        self.wall_info_label.pack(pady=5)
        
        # Lista de muros
        ttk.Label(frame, text="Muros Creados:").pack(pady=(10, 0))
        self.walls_listbox = tk.Listbox(frame, height=6)
        self.walls_listbox.pack(fill=tk.X, pady=5)
        
        # Botones de muro
        wall_buttons = ttk.Frame(frame)
        wall_buttons.pack(pady=5)
        
        ttk.Button(wall_buttons, text="Eliminar", 
                  command=self.delete_selected_wall).pack(side=tk.LEFT, padx=2)
        
    def create_windows_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Ventanas")
        
        # Modo ventana
        ttk.Radiobutton(frame, text="Ventana", variable=self.mode_var, 
                       value="window", command=self.change_mode).pack(anchor=tk.W, pady=(10, 0))
        
        # Configurar ventanas
        ttk.Button(frame, text="Configurar Ventanas", 
                  command=self.open_window_config).pack(pady=10)
        
        # Seleccionar tipo de ventana
        ttk.Label(frame, text="Tipo de Ventana:").pack(pady=(10, 0))
        self.window_type_var = tk.StringVar()
        self.window_combo = ttk.Combobox(frame, textvariable=self.window_type_var,
                                        state="readonly")
        self.window_combo.pack(pady=5)
        
        # Lista de ventanas
        ttk.Label(frame, text="Ventanas Creadas:").pack(pady=(10, 0))
        self.windows_listbox = tk.Listbox(frame, height=6)
        self.windows_listbox.pack(fill=tk.X, pady=5)
        
    def create_posts_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Postes")
        
        # Modo poste
        ttk.Radiobutton(frame, text="Poste", variable=self.mode_var, 
                       value="post", command=self.change_mode).pack(anchor=tk.W, pady=(10, 0))
        
        # Configurar postes
        ttk.Button(frame, text="Configurar Postes", 
                  command=self.open_post_config).pack(pady=10)
        
        # Seleccionar tipo de poste
        ttk.Label(frame, text="Tipo de Poste:").pack(pady=(10, 0))
        self.post_type_var = tk.StringVar()
        self.post_combo = ttk.Combobox(frame, textvariable=self.post_type_var,
                                      state="readonly")
        self.post_combo.pack(pady=5)
        
        # Lista de postes
        ttk.Label(frame, text="Postes Creados:").pack(pady=(10, 0))
        self.posts_listbox = tk.Listbox(frame, height=6)
        self.posts_listbox.pack(fill=tk.X, pady=5)
        
    def create_background_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Background")
        
        # Cargar imagen
        ttk.Button(frame, text="Cargar Imagen", 
                  command=self.load_background_image).pack(pady=10)
        
        # Escala de imagen
        ttk.Label(frame, text="Escala de Imagen:").pack(pady=(10, 0))
        self.bg_scale_var = tk.DoubleVar(value=1.0)
        bg_scale_frame = ttk.Frame(frame)
        bg_scale_frame.pack(pady=5)
        
        ttk.Button(bg_scale_frame, text="-", 
                  command=lambda: self.adjust_bg_scale(-0.1)).pack(side=tk.LEFT)
        ttk.Label(bg_scale_frame, textvariable=self.bg_scale_var).pack(side=tk.LEFT, padx=10)
        ttk.Button(bg_scale_frame, text="+", 
                  command=lambda: self.adjust_bg_scale(0.1)).pack(side=tk.LEFT)
        
        # Posición de imagen
        ttk.Label(frame, text="Posición (pies):").pack(pady=(10, 0))
        pos_frame = ttk.Frame(frame)
        pos_frame.pack(pady=5)
        
        ttk.Label(pos_frame, text="X:").pack(side=tk.LEFT)
        self.bg_x_var = tk.DoubleVar(value=0)
        tk.Spinbox(pos_frame, from_=-1000, to=1000, textvariable=self.bg_x_var,
                  width=8, command=self.update_bg_position).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(pos_frame, text="Y:").pack(side=tk.LEFT)
        self.bg_y_var = tk.DoubleVar(value=0)
        tk.Spinbox(pos_frame, from_=-1000, to=1000, textvariable=self.bg_y_var,
                  width=8, command=self.update_bg_position).pack(side=tk.LEFT, padx=2)
        
        # Remover background
        ttk.Button(frame, text="Remover Imagen", 
                  command=self.remove_background).pack(pady=10)
        
    def setup_bindings(self):
        # Mouse events
        self.canvas.bind("<Button-1>", self.on_left_click)
        self.canvas.bind("<Button-3>", self.on_right_click)
        self.canvas.bind("<Motion>", self.on_mouse_move)
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)
        
        # Keyboard events
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<Escape>", self.on_escape)
        self.root.bind("<Control-z>", self.on_undo)
        
        # Focus para recibir eventos de teclado
        self.canvas.focus_set()
        
    def init_default_configs(self):
        # Configuración de ventana por defecto
        default_window = {
            'name': 'Ventana Estándar',
            'header_type': '2x6',
            'bottom_height': 3.0,  # pies
            'width': 3.0,          # pies
            'height': 4.0,         # pies
            'kings': 2,
            'jacks': 2
        }
        self.window_configs.append(default_window)
        
        # Configuración de poste por defecto
        default_post = {
            'name': 'Poste 2x6 Doble',
            'lumber_type': '2x6',
            'quantity': 2,
            'is_lvl': False
        }
        self.post_configs.append(default_post)
        
        self.update_config_combos()
        
    # Métodos de conversión de unidades
    def feet_to_pixels(self, feet):
        return feet * self.pixels_per_foot * self.zoom_level
        
    def pixels_to_feet(self, pixels):
        return pixels / (self.pixels_per_foot * self.zoom_level)
        
    def inches_to_pixels(self, inches):
        return (inches / 12) * self.pixels_per_foot * self.zoom_level
        
    def pixels_to_inches(self, pixels):
        return (pixels / (self.pixels_per_foot * self.zoom_level)) * 12
        
    # Métodos de zoom y navegación
    def zoom_in(self):
        if self.zoom_level < self.max_zoom:
            self.zoom_level = min(self.zoom_level * 1.2, self.max_zoom)
            self.update_display()
            
    def zoom_out(self):
        if self.zoom_level > self.min_zoom:
            self.zoom_level = max(self.zoom_level / 1.2, self.min_zoom)
            self.update_display()
            
    def zoom_fit(self):
        # Ajustar zoom para ver todo el contenido
        if self.walls or self.windows or self.posts:
            # Calcular bounds de todos los elementos
            min_x = min_y = float('inf')
            max_x = max_y = float('-inf')
            
            for wall in self.walls:
                points, _, _, _ = wall
                for x, y in points:
                    min_x = min(min_x, x)
                    max_x = max(max_x, x)
                    min_y = min(min_y, y)
                    max_y = max(max_y, y)
            
            if min_x != float('inf'):
                width = max_x - min_x + 100  # Margen
                height = max_y - min_y + 100
                
                zoom_x = self.VIEWPORT_WIDTH / width
                zoom_y = self.VIEWPORT_HEIGHT / height
                self.zoom_level = min(zoom_x, zoom_y, self.max_zoom)
                
                # Centrar vista
                self.pan_x = min_x - 50
                self.pan_y = min_y - 50
                
                self.update_display()
        else:
            self.zoom_level = 1.0
            self.pan_x = self.pan_y = 0
            self.update_display()
            
    def pan_view(self, dx, dy):
        self.pan_x += dx / self.zoom_level
        self.pan_y += dy / self.zoom_level
        self.update_display()
        
    # Métodos de grid y snap
    def snap_point(self, point):
        if self.snap_var.get():
            x, y = point
            grid_size = self.pixels_per_foot / 12 * self.zoom_level  # 1 pulgada
            return (round(x / grid_size) * grid_size, 
                    round(y / grid_size) * grid_size)
        return point
        
    def world_to_screen(self, world_x, world_y):
        screen_x = (world_x - self.pan_x) * self.zoom_level
        screen_y = (world_y - self.pan_y) * self.zoom_level
        return screen_x, screen_y
        
    def screen_to_world(self, screen_x, screen_y):
        world_x = screen_x / self.zoom_level + self.pan_x
        world_y = screen_y / self.zoom_level + self.pan_y
        return world_x, world_y
        
    def update_display(self):
        self.canvas.delete("all")
        
        # Dibujar background si existe
        if self.background_image:
            self.draw_background()
            
        # Dibujar grid
        if self.grid_var.get():
            self.draw_grid()
            
        # Dibujar elementos
        self.draw_walls()
        self.draw_windows()
        self.draw_posts()
        
        # Actualizar barra de estado
        self.update_status_bar()
        
    def draw_grid(self):
        # Solo dibujar grid si el zoom es suficiente
        if self.zoom_level < 0.3:
            return
            
        grid_spacing = self.pixels_per_foot * self.zoom_level  # 1 pie
        
        # Calcular límites visibles
        start_x = int(self.pan_x / self.pixels_per_foot) * self.pixels_per_foot
        end_x = start_x + (self.VIEWPORT_WIDTH / self.zoom_level) + self.pixels_per_foot
        
        start_y = int(self.pan_y / self.pixels_per_foot) * self.pixels_per_foot
        end_y = start_y + (self.VIEWPORT_HEIGHT / self.zoom_level) + self.pixels_per_foot
        
        # Líneas verticales
        x = start_x
        while x <= end_x:
            screen_x, _ = self.world_to_screen(x, 0)
            if -10 <= screen_x <= self.VIEWPORT_WIDTH + 10:
                self.canvas.create_line(screen_x, 0, screen_x, self.VIEWPORT_HEIGHT,
                                       fill=self.COLORS['LIGHT_GRAY'], tags="grid")
            x += self.pixels_per_foot
            
        # Líneas horizontales
        y = start_y
        while y <= end_y:
            _, screen_y = self.world_to_screen(0, y)
            if -10 <= screen_y <= self.VIEWPORT_HEIGHT + 10:
                self.canvas.create_line(0, screen_y, self.VIEWPORT_WIDTH, screen_y,
                                       fill=self.COLORS['LIGHT_GRAY'], tags="grid")
            y += self.pixels_per_foot
            
    def draw_background(self):
        # Implementar dibujo de background image
        pass
        
    def draw_walls(self):
        for i, wall in enumerate(self.walls):
            points, lumber_size, has_plywood, thickness_px = wall
            if len(points) >= 2:
                color = self.COLORS['PINK'] if has_plywood else self.COLORS['BLUE']
                
                for j in range(len(points) - 1):
                    world_x1, world_y1 = points[j]
                    world_x2, world_y2 = points[j + 1]
                    
                    # Convertir a coordenadas de pantalla
                    x1, y1 = self.world_to_screen(world_x1, world_y1)
                    x2, y2 = self.world_to_screen(world_x2, world_y2)
                    
                    # Calcular grosor en pantalla
                    thickness = thickness_px * self.zoom_level
                    
                    if has_plywood:
                        # Dibujar muro con plywood (sentido horario)
                        self.draw_plywood_wall(x1, y1, x2, y2, thickness, color)
                    else:
                        # Dibujar muro normal (desde el centro)
                        self.draw_normal_wall(x1, y1, x2, y2, thickness, color)
                        
    def draw_plywood_wall(self, x1, y1, x2, y2, thickness, color):
        # Calcular vector perpendicular
        dx = x2 - x1
        dy = y2 - y1
        length = max(1, sqrt(dx*dx + dy*dy))
        nx = -dy / length
        ny = dx / length
        
        # Crear polígono para muro con plywood (plywood hacia afuera)
        polygon_points = [
            x1, y1,
            x1 + nx * thickness, y1 + ny * thickness,
            x2 + nx * thickness, y2 + ny * thickness,
            x2, y2
        ]
        
        self.canvas.create_polygon(polygon_points, fill=color, 
                                  outline=self.COLORS['BLACK'], tags="wall")
        
        # Línea central
        self.canvas.create_line(x1, y1, x2, y2, fill=self.COLORS['BLACK'], 
                               width=1, tags="wall_center")
                               
    def draw_normal_wall(self, x1, y1, x2, y2, thickness, color):
        # Calcular vector perpendicular
        dx = x2 - x1
        dy = y2 - y1
        length = max(1, sqrt(dx*dx + dy*dy))
        nx = -dy / length
        ny = dx / length
        
        # Crear polígono centrado
        half_thick = thickness / 2
        polygon_points = [
            x1 + nx * half_thick, y1 + ny * half_thick,
            x1 - nx * half_thick, y1 - ny * half_thick,
            x2 - nx * half_thick, y2 - ny * half_thick,
            x2 + nx * half_thick, y2 + ny * half_thick
        ]
        
        self.canvas.create_polygon(polygon_points, fill=color, 
                                  outline=self.COLORS['BLACK'], tags="wall")
        
        # Línea central
        self.canvas.create_line(x1, y1, x2, y2, fill=self.COLORS['BLACK'], 
                               width=2, tags="wall_center")
                               
    def draw_windows(self):
        # Implementar dibujo de ventanas
        for window in self.windows:
            # Dibujar ventana en el muro correspondiente
            pass
            
    def draw_posts(self):
        # Implementar dibujo de postes
        for post in self.posts:
            # Dibujar poste
            pass
            
    def update_status_bar(self):
        zoom_pct = int(self.zoom_level * 100)
        pos_feet_x = self.pixels_to_feet(self.pan_x)
        pos_feet_y = self.pixels_to_feet(self.pan_y)
        
        status_text = f"Zoom: {zoom_pct}% | Pos: ({pos_feet_x:.1f}', {pos_feet_y:.1f}') | Modo: {self.mode_var.get()}"
        self.status_bar.config(text=status_text)
        
    # Event handlers
    def on_left_click(self, event):
        world_x, world_y = self.screen_to_world(event.x, event.y)
        snapped_pos = self.snap_point((world_x, world_y))
        
        if self.mode_var.get() == "wall":
            self.handle_wall_click(snapped_pos)
        elif self.mode_var.get() == "window":
            self.handle_window_click(snapped_pos)
        elif self.mode_var.get() == "post":
            self.handle_post_click(snapped_pos)
            
    def handle_wall_click(self, pos):
        if not self.drawing:
            # Iniciar nuevo muro
            self.drawing = True
            self.current_wall = [pos]
        else:
            # Continuar o terminar muro
            if len(self.current_wall) == 1:
                self.current_wall.append(pos)
            else:
                self.current_wall[-1] = pos
                
    def on_right_click(self, event):
        if self.drawing and len(self.current_wall) >= 2:
            # Terminar muro actual
            lumber_size = self.lumber_var.get()
            has_plywood = self.plywood_var.get()
            
            # Calcular grosor en píxeles
            lumber_width, lumber_height = self.LUMBER_SIZES[lumber_size]
            thickness_px = self.inches_to_pixels(lumber_width) / self.zoom_level
            
            wall_data = (self.current_wall.copy(), lumber_size, has_plywood, thickness_px)
            self.walls.append(wall_data)
            
            self.current_wall = []
            self.drawing = False
            self.update_walls_list()
            self.update_display()
            
    def on_mouse_move(self, event):
        world_x, world_y = self.screen_to_world(event.x, event.y)
        snapped_pos = self.snap_point((world_x, world_y))
        
        if self.drawing and self.mode_var.get() == "wall":
            if len(self.current_wall) == 1:
                # Mostrar preview del muro
                self.current_wall.append(snapped_pos)
            else:
                self.current_wall[-1] = snapped_pos
                
            self.update_display()
            
    def on_mouse_wheel(self, event):
        # Zoom con rueda del mouse
        mouse_x, mouse_y = event.x, event.y
        world_x, world_y = self.screen_to_world(mouse_x, mouse_y)
        
        if event.delta > 0:
            self.zoom_in()
        else:
            self.zoom_out()
            
        # Mantener punto bajo el mouse
        new_screen_x, new_screen_y = self.world_to_screen(world_x, world_y)
        pan_adjust_x = (mouse_x - new_screen_x) / self.zoom_level
        pan_adjust_y = (mouse_y - new_screen_y) / self.zoom_level
        
        self.pan_x += pan_adjust_x
        self.pan_y += pan_adjust_y
        
        self.update_display()
        
    def on_key_press(self, event):
        pan_speed = 50 / self.zoom_level
        
        if event.keysym == 'Left':
            self.pan_view(-pan_speed, 0)
        elif event.keysym == 'Right':
            self.pan_view(pan_speed, 0)
        elif event.keysym == 'Up':
            self.pan_view(0, -pan_speed)
        elif event.keysym == 'Down':
            self.pan_view(0, pan_speed)
        elif event.keysym == 'plus' or event.keysym == 'equal':
            self.zoom_in()
        elif event.keysym == 'minus':
            self.zoom_out()
            
    def on_escape(self, event):
        if self.drawing:
            self.current_wall = []
            self.drawing = False
            self.update_display()
            
    def on_undo(self, event):
        if self.walls:
            self.walls.pop()
            self.update_walls_list()
            self.update_display()
            
    # Event handlers para controles
    def on_units_change(self, event=None):
        self.use_imperial = "Imperial" in self.units_var.get()
        self.update_display()
        
    def on_scale_change(self):
        self.pixels_per_foot = self.scale_var.get()
        self.update_display()
        
    def on_lumber_change(self, event=None):
        self.current_lumber_size = self.lumber_var.get()
        self.update_wall_info()
        
    def on_plywood_change(self):
        self.current_has_plywood = self.plywood_var.get()
        self.update_wall_info()
        
    def toggle_grid(self):
        self.show_grid = self.grid_var.get()
        self.update_display()
        
    def toggle_snap(self):
        self.snap_to_grid = self.snap_var.get()
        
    def change_mode(self):
        # Cancelar cualquier operación en curso
        self.drawing = False
        self.current_wall = []
        self.update_display()
        
    def update_wall_info(self):
        lumber = self.lumber_var.get()
        plywood = "con plywood" if self.plywood_var.get() else "sin plywood"
        width, height = self.LUMBER_SIZES[lumber]
        info_text = f"{lumber} ({width}\" x {height}\") {plywood}"
        self.wall_info_label.config(text=info_text)
        
    def update_walls_list(self):
        self.walls_listbox.delete(0, tk.END)
        for i, wall in enumerate(self.walls):
            points, lumber, has_plywood, thickness = wall
            plywood_text = "c/plywood" if has_plywood else "s/plywood"
            length_feet = self.calculate_wall_length(points)
            self.walls_listbox.insert(tk.END, f"Muro {i+1}: {lumber} {plywood_text} ({length_feet:.1f}')")
            
    def calculate_wall_length(self, points):
        total_length = 0
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            segment_length = sqrt((x2 - x1)**2 + (y2 - y1)**2)
            total_length += self.pixels_to_feet(segment_length)
        return total_length
        
    def delete_selected_wall(self):
        selection = self.walls_listbox.curselection()
        if selection:
            index = selection[0]
            del self.walls[index]
            self.update_walls_list()
            self.update_display()
            
    def handle_window_click(self, pos):
        # Encontrar el muro más cercano
        closest_wall = self.find_closest_wall(pos)
        if closest_wall is not None:
            # Agregar ventana al muro
            window_config = self.get_current_window_config()
            if window_config:
                window_data = (closest_wall, pos, window_config)
                self.windows.append(window_data)
                self.update_windows_list()
                self.update_display()
                
    def handle_post_click(self, pos):
        # Agregar poste en la posición
        post_config = self.get_current_post_config()
        if post_config:
            post_data = (pos, post_config)
            self.posts.append(post_data)
            self.update_posts_list()
            self.update_display()
            
    def find_closest_wall(self, pos):
        # Implementar búsqueda del muro más cercano
        closest_wall = None
        min_distance = float('inf')
        
        for i, wall in enumerate(self.walls):
            points, _, _, _ = wall
            distance = self.point_to_wall_distance(pos, points)
            if distance < min_distance and distance < 50:  # 50 píxeles de tolerancia
                min_distance = distance
                closest_wall = i
                
        return closest_wall
        
    def point_to_wall_distance(self, point, wall_points):
        # Calcular distancia mínima del punto a cualquier segmento del muro
        px, py = point
        min_dist = float('inf')
        
        for i in range(len(wall_points) - 1):
            x1, y1 = wall_points[i]
            x2, y2 = wall_points[i + 1]
            
            # Distancia punto a segmento
            A = px - x1
            B = py - y1
            C = x2 - x1
            D = y2 - y1
            
            dot = A * C + B * D
            len_sq = C * C + D * D
            
            if len_sq == 0:
                # Segmento de longitud cero
                dist = sqrt(A * A + B * B)
            else:
                param = dot / len_sq
                
                if param < 0:
                    xx, yy = x1, y1
                elif param > 1:
                    xx, yy = x2, y2
                else:
                    xx = x1 + param * C
                    yy = y1 + param * D
                    
                dx = px - xx
                dy = py - yy
                dist = sqrt(dx * dx + dy * dy)
                
            min_dist = min(min_dist, dist)
            
        return min_dist
        
    def get_current_window_config(self):
        if self.window_configs and self.window_type_var.get():
            for config in self.window_configs:
                if config['name'] == self.window_type_var.get():
                    return config
        return None
        
    def get_current_post_config(self):
        if self.post_configs and self.post_type_var.get():
            for config in self.post_configs:
                if config['name'] == self.post_type_var.get():
                    return config
        return None
        
    def update_config_combos(self):
        # Actualizar combo de ventanas
        window_names = [config['name'] for config in self.window_configs]
        self.window_combo['values'] = window_names
        if window_names:
            self.window_type_var.set(window_names[0])
            
        # Actualizar combo de postes
        post_names = [config['name'] for config in self.post_configs]
        self.post_combo['values'] = post_names
        if post_names:
            self.post_type_var.set(post_names[0])
            
    def update_windows_list(self):
        self.windows_listbox.delete(0, tk.END)
        for i, window in enumerate(self.windows):
            wall_idx, pos, config = window
            self.windows_listbox.insert(tk.END, f"Ventana {i+1}: {config['name']} en Muro {wall_idx+1}")
            
    def update_posts_list(self):
        self.posts_listbox.delete(0, tk.END)
        for i, post in enumerate(self.posts):
            pos, config = post
            self.posts_listbox.insert(tk.END, f"Poste {i+1}: {config['name']}")
            
    # Métodos para configuración de ventanas
    def open_window_config(self):
        self.window_config_window = tk.Toplevel(self.root)
        self.window_config_window.title("Configuración de Ventanas")
        self.window_config_window.geometry("500x600")
        
        # Lista de ventanas configuradas
        ttk.Label(self.window_config_window, text="Ventanas Configuradas:").pack(pady=10)
        
        list_frame = ttk.Frame(self.window_config_window)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        self.window_config_listbox = tk.Listbox(list_frame, height=8)
        self.window_config_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.window_config_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.window_config_listbox.config(yscrollcommand=scrollbar.set)
        
        # Actualizar lista
        self.update_window_config_list()
        
        # Botones
        button_frame = ttk.Frame(self.window_config_window)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Nueva Ventana", 
                  command=self.new_window_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Editar", 
                  command=self.edit_window_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Eliminar", 
                  command=self.delete_window_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cerrar", 
                  command=self.window_config_window.destroy).pack(side=tk.LEFT, padx=5)
                  
    def update_window_config_list(self):
        self.window_config_listbox.delete(0, tk.END)
        for config in self.window_configs:
            info = f"{config['name']} - {config['width']}'x{config['height']}' - Header: {config['header_type']}"
            self.window_config_listbox.insert(tk.END, info)
            
    def new_window_config(self):
        self.edit_window_dialog()
        
    def edit_window_config(self):
        selection = self.window_config_listbox.curselection()
        if selection:
            index = selection[0]
            config = self.window_configs[index]
            self.edit_window_dialog(config, index)
            
    def edit_window_dialog(self, config=None, index=None):
        dialog = tk.Toplevel(self.window_config_window)
        dialog.title("Configurar Ventana")
        dialog.geometry("400x500")
        
        # Variables
        name_var = tk.StringVar(value=config['name'] if config else f"Ventana {len(self.window_configs)+1}")
        header_var = tk.StringVar(value=config['header_type'] if config else '2x6')
        width_var = tk.DoubleVar(value=config['width'] if config else 3.0)
        height_var = tk.DoubleVar(value=config['height'] if config else 4.0)
        bottom_height_var = tk.DoubleVar(value=config['bottom_height'] if config else 3.0)
        kings_var = tk.IntVar(value=config['kings'] if config else 2)
        jacks_var = tk.IntVar(value=config['jacks'] if config else 2)
        
        # Formulario
        row = 0
        
        ttk.Label(dialog, text="Nombre:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(dialog, textvariable=name_var, width=30).grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        ttk.Label(dialog, text="Tipo de Header:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        header_values = list(self.LUMBER_SIZES.keys()) + list(self.LVL_SIZES.keys())
        ttk.Combobox(dialog, textvariable=header_var, values=header_values, 
                    state="readonly", width=27).grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        ttk.Label(dialog, text="Ancho (pies):").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        tk.Spinbox(dialog, from_=1, to=20, increment=0.5, textvariable=width_var, 
                  width=30).grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        ttk.Label(dialog, text="Alto (pies):").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        tk.Spinbox(dialog, from_=1, to=15, increment=0.5, textvariable=height_var, 
                  width=30).grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        ttk.Label(dialog, text="Altura Bottom Header (pies):").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        tk.Spinbox(dialog, from_=1, to=10, increment=0.5, textvariable=bottom_height_var, 
                  width=30).grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        ttk.Label(dialog, text="Número de Kings:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        tk.Spinbox(dialog, from_=1, to=6, textvariable=kings_var, 
                  width=30).grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        ttk.Label(dialog, text="Número de Jacks:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        tk.Spinbox(dialog, from_=1, to=6, textvariable=jacks_var, 
                  width=30).grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        # Botones
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        def save_config():
            new_config = {
                'name': name_var.get(),
                'header_type': header_var.get(),
                'width': width_var.get(),
                'height': height_var.get(),
                'bottom_height': bottom_height_var.get(),
                'kings': kings_var.get(),
                'jacks': jacks_var.get()
            }
            
            if index is not None:
                self.window_configs[index] = new_config
            else:
                self.window_configs.append(new_config)
                
            self.update_window_config_list()
            self.update_config_combos()
            dialog.destroy()
            
        ttk.Button(button_frame, text="Guardar", command=save_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
    def delete_window_config(self):
        selection = self.window_config_listbox.curselection()
        if selection:
            index = selection[0]
            del self.window_configs[index]
            self.update_window_config_list()
            self.update_config_combos()
            
    # Métodos para configuración de postes
    def open_post_config(self):
        self.post_config_window = tk.Toplevel(self.root)
        self.post_config_window.title("Configuración de Postes")
        self.post_config_window.geometry("500x400")
        
        # Lista de postes configurados
        ttk.Label(self.post_config_window, text="Postes Configurados:").pack(pady=10)
        
        list_frame = ttk.Frame(self.post_config_window)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        self.post_config_listbox = tk.Listbox(list_frame, height=8)
        self.post_config_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.post_config_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.post_config_listbox.config(yscrollcommand=scrollbar.set)
        
        # Actualizar lista
        self.update_post_config_list()
        
        # Botones
        button_frame = ttk.Frame(self.post_config_window)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Nuevo Poste", 
                  command=self.new_post_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Editar", 
                  command=self.edit_post_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Eliminar", 
                  command=self.delete_post_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cerrar", 
                  command=self.post_config_window.destroy).pack(side=tk.LEFT, padx=5)
                  
    def update_post_config_list(self):
        self.post_config_listbox.delete(0, tk.END)
        for config in self.post_configs:
            lumber_type = config['lumber_type']
            quantity = config['quantity']
            is_lvl = config['is_lvl']
            material = "LVL" if is_lvl else "Madera"
            info = f"{config['name']} - {quantity}x{lumber_type} ({material})"
            self.post_config_listbox.insert(tk.END, info)
            
    def new_post_config(self):
        self.edit_post_dialog()
        
    def edit_post_config(self):
        selection = self.post_config_listbox.curselection()
        if selection:
            index = selection[0]
            config = self.post_configs[index]
            self.edit_post_dialog(config, index)
            
    def edit_post_dialog(self, config=None, index=None):
        dialog = tk.Toplevel(self.post_config_window)
        dialog.title("Configurar Poste")
        dialog.geometry("400x300")
        
        # Variables
        name_var = tk.StringVar(value=config['name'] if config else f"Poste {len(self.post_configs)+1}")
        lumber_var = tk.StringVar(value=config['lumber_type'] if config else '2x6')
        quantity_var = tk.IntVar(value=config['quantity'] if config else 2)
        is_lvl_var = tk.BooleanVar(value=config['is_lvl'] if config else False)
        
        # Formulario
        row = 0
        
        ttk.Label(dialog, text="Nombre:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Entry(dialog, textvariable=name_var, width=30).grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        ttk.Label(dialog, text="Tipo de Material:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Checkbutton(dialog, text="Es LVL", variable=is_lvl_var, 
                       command=lambda: self.update_lumber_options(lumber_combo, is_lvl_var.get())).grid(row=row, column=1, padx=10, pady=5, sticky=tk.W)
        row += 1
        
        ttk.Label(dialog, text="Tamaño:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        lumber_combo = ttk.Combobox(dialog, textvariable=lumber_var, state="readonly", width=27)
        lumber_combo.grid(row=row, column=1, padx=10, pady=5)
        self.update_lumber_options(lumber_combo, is_lvl_var.get())
        row += 1
        
        ttk.Label(dialog, text="Cantidad:").grid(row=row, column=0, sticky=tk.W, padx=10, pady=5)
        tk.Spinbox(dialog, from_=1, to=6, textvariable=quantity_var, 
                  width=30).grid(row=row, column=1, padx=10, pady=5)
        row += 1
        
        # Botones
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        def save_config():
            new_config = {
                'name': name_var.get(),
                'lumber_type': lumber_var.get(),
                'quantity': quantity_var.get(),
                'is_lvl': is_lvl_var.get()
            }
            
            if index is not None:
                self.post_configs[index] = new_config
            else:
                self.post_configs.append(new_config)
                
            self.update_post_config_list()
            self.update_config_combos()
            dialog.destroy()
            
        ttk.Button(button_frame, text="Guardar", command=save_config).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancelar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
        
    def update_lumber_options(self, combo, is_lvl):
        if is_lvl:
            combo['values'] = list(self.LVL_SIZES.keys())
        else:
            combo['values'] = list(self.LUMBER_SIZES.keys())
        if combo['values']:
            combo.set(combo['values'][0])
            
    def delete_post_config(self):
        selection = self.post_config_listbox.curselection()
        if selection:
            index = selection[0]
            del self.post_configs[index]
            self.update_post_config_list()
            self.update_config_combos()
            
    # Métodos para background
    def load_background_image(self):
        file_path = filedialog.askopenfilename(
            title="Seleccionar imagen de fondo",
            filetypes=[("Archivos de imagen", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff")]
        )
        
        if file_path:
            try:
                self.background_image = Image.open(file_path)
                self.background_scale = 1.0
                self.background_offset_x = 0
                self.background_offset_y = 0
                self.bg_scale_var.set(1.0)
                self.bg_x_var.set(0)
                self.bg_y_var.set(0)
                self.update_display()
                messagebox.showinfo("Éxito", "Imagen de fondo cargada correctamente")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen: {str(e)}")
                
    def adjust_bg_scale(self, delta):
        if self.background_image:
            new_scale = max(0.1, self.background_scale + delta)
            self.background_scale = new_scale
            self.bg_scale_var.set(round(new_scale, 1))
            self.update_display()
            
    def update_bg_position(self):
        if self.background_image:
            self.background_offset_x = self.feet_to_pixels(self.bg_x_var.get()) / self.zoom_level
            self.background_offset_y = self.feet_to_pixels(self.bg_y_var.get()) / self.zoom_level
            self.update_display()
            
    def remove_background(self):
        self.background_image = None
        self.update_display()
        
    def draw_background(self):
        if not self.background_image:
            return
            
        # Calcular posición y tamaño en pantalla
        bg_x = (self.background_offset_x - self.pan_x) * self.zoom_level
        bg_y = (self.background_offset_y - self.pan_y) * self.zoom_level
        
        # Calcular tamaño escalado
        orig_width, orig_height = self.background_image.size
        scaled_width = int(orig_width * self.background_scale * self.zoom_level)
        scaled_height = int(orig_height * self.background_scale * self.zoom_level)
        
        # Solo dibujar si está visible
        if (bg_x + scaled_width >= 0 and bg_x <= self.VIEWPORT_WIDTH and
            bg_y + scaled_height >= 0 and bg_y <= self.VIEWPORT_HEIGHT):
            
            try:
                # Redimensionar imagen
                resized_image = self.background_image.resize((scaled_width, scaled_height), Image.Resampling.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(resized_image)
                
                # Dibujar en canvas
                self.canvas.create_image(bg_x, bg_y, anchor=tk.NW, image=self.bg_photo, tags="background")
            except Exception as e:
                print(f"Error dibujando background: {e}")
                
    def clear_all(self):
        self.walls = []
        self.windows = []
        self.posts = []
        self.current_wall = []
        self.drawing = False
        self.update_walls_list()
        self.update_windows_list()
        self.update_posts_list()
        self.update_display()

if __name__ == "__main__":
    root = tk.Tk()
    app = HouseDraftingTool(root)
    root.mainloop()