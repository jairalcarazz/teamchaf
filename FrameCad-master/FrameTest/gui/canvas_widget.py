import tkinter as tk
import math

class CanvasWidget(tk.Frame):
    def __init__(self, parent, project):
        super().__init__(parent)
        self.project = project
        
        # Variables de estado
        self.zoom_factor = 1.0
        self.pan_x = 0
        self.pan_y = 0
        self.grid_size = 12  # 12 pulgadas = 1 pie
        
        # Variables para dibujo
        self.drawing = False
        self.start_point = None
        self.temp_line = None
        
        # Variables de paneo
        self.panning = False
        self.pan_start = (0, 0)
        
        # Crear canvas con scrollbars
        self.setup_canvas()
        
        # Configurar eventos
        self.setup_events()
        
        # Dibujar grid inicial
        self.draw_grid()
    
    
    def setup_canvas(self):
        """Configura el canvas y scrollbars"""
        # Frame para canvas y scrollbars
        canvas_frame = tk.Frame(self)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas principal
        self.canvas = tk.Canvas(canvas_frame, bg="white", scrollregion=(-2000, -2000, 2000, 2000))
        
        # Scrollbars
        h_scroll = tk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        v_scroll = tk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=self.canvas.yview)
        
        self.canvas.configure(xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set)
        
        # Layout
        self.canvas.grid(row=0, column=0, sticky="nsew")
        h_scroll.grid(row=1, column=0, sticky="ew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        
        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)
    
    def setup_events(self):
        """Configura eventos del mouse y teclado"""
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        # Paneo con botón central
        self.canvas.bind("<Button-2>", self.on_middle_button_press)
        self.canvas.bind("<B2-Motion>", self.on_middle_button_drag)
        self.canvas.bind("<ButtonRelease-2>", self.on_middle_button_release)
        # Hacer el canvas focusable para eventos de teclado
        self.canvas.focus_set()
        self.canvas.bind("<Key>", self.on_key)
    
    def draw_grid(self):
        """Dibuja la grilla de fondo"""
        self.canvas.delete("grid")
        
        # Calcular límites visibles
        x1 = self.canvas.canvasx(0)
        y1 = self.canvas.canvasy(0)
        x2 = self.canvas.canvasx(self.canvas.winfo_width())
        y2 = self.canvas.canvasy(self.canvas.winfo_height())
        
        # Calcular grid escalado
        grid_spacing = self.grid_size * self.zoom_factor
        
        # Solo dibujar si el grid no está muy pequeño
        if grid_spacing > 5:
            # Líneas verticales
            start_x = int(x1 // grid_spacing) * grid_spacing
            x = start_x
            while x <= x2:
                self.canvas.create_line(x, y1, x, y2, fill="lightgray", tags="grid")
                x += grid_spacing
            
            # Líneas horizontales
            start_y = int(y1 // grid_spacing) * grid_spacing
            y = start_y
            while y <= y2:
                self.canvas.create_line(x1, y, x2, y, fill="lightgray", tags="grid")
                y += grid_spacing
    
    def snap_to_grid(self, x, y):
        """Ajustar coordenadas al grid"""
        if hasattr(self.master.master.master, 'toolbar'):  # Acceso al toolbar
            toolbar = self.master.master.master.toolbar
            if toolbar.is_snap_enabled():
                grid_size = toolbar.get_grid_size()
                x = round(x / grid_size) * grid_size
                y = round(y / grid_size) * grid_size
        return x, y
    
    def screen_to_world(self, screen_x, screen_y):
        """Convertir coordenadas de pantalla a coordenadas del mundo"""
        world_x = self.canvas.canvasx(screen_x)
        world_y = self.canvas.canvasy(screen_y)
        return world_x, world_y
    
    def world_to_screen(self, world_x, world_y):
        """Convertir coordenadas del mundo a coordenadas de pantalla"""
        screen_x = int(world_x * self.zoom_factor - self.pan_x)
        screen_y = int(world_y * self.zoom_factor - self.pan_y)
        return screen_x, screen_y
    
    def on_click(self, event):
        """Manejo de click del mouse"""
        world_x, world_y = self.screen_to_world(event.x, event.y)
        world_x, world_y = self.snap_to_grid(world_x, world_y)
        
        # Obtener herramienta actual
        current_tool = "wall"  # Default
        if hasattr(self.master.master.master, 'toolbar'):
            current_tool = self.master.master.master.toolbar.get_current_tool()
        
        if current_tool == "wall":
            self.drawing = True
            self.start_point = (world_x, world_y)
            # Crear línea temporal usando coordenadas de pantalla
            sx, sy = self.world_to_screen(world_x, world_y)
            self.temp_line = self.canvas.create_line(sx, sy, sx, sy, fill="red", width=2, tags="temp")
    
    def on_drag(self, event):
        """Manejo de arrastre del mouse"""
        if self.drawing and self.temp_line:
            world_x, world_y = self.screen_to_world(event.x, event.y)
            world_x, world_y = self.snap_to_grid(world_x, world_y)
            sx1, sy1 = self.world_to_screen(*self.start_point)
            sx2, sy2 = self.world_to_screen(world_x, world_y)
            self.canvas.coords(self.temp_line, sx1, sy1, sx2, sy2)

    def on_release(self, event):
        """Manejo de liberación del mouse"""
        if self.drawing and self.start_point:
            world_x, world_y = self.screen_to_world(event.x, event.y)
            world_x, world_y = self.snap_to_grid(world_x, world_y)
            
            # Crear muro si la distancia es suficiente
            dx = world_x - self.start_point[0]
            dy = world_y - self.start_point[1]
            distance = math.sqrt(dx*dx + dy*dy)
            
            if distance > 10:  # Mínimo 10 unidades
                from core.wall import Wall
                from core.point import Point
                
                wall = Wall(
                    Point(self.start_point[0], self.start_point[1]),
                    Point(world_x, world_y)
                )
                self.project.add_wall(wall)
                
                # Dibujar muro permanente
                self.draw_wall(wall)
                
                # Actualizar lista de muros en la ventana principal
                if hasattr(self.master.master.master, 'update_walls_list'):
                    self.master.master.master.update_walls_list()
        
            # Limpiar línea temporal
            if self.temp_line:
                self.canvas.delete(self.temp_line)
            
            self.drawing = False
            self.start_point = None
            self.temp_line = None
    
    def on_motion(self, event):
        """Manejo de movimiento del mouse"""
        world_x, world_y = self.screen_to_world(event.x, event.y)
        
        # Actualizar coordenadas en la ventana principal
        if hasattr(self.master.master.master, 'update_coordinates'):
            self.master.master.master.update_coordinates(world_x, world_y)
    
    def on_mousewheel(self, event):
        """Manejo de rueda del mouse para zoom"""
        if event.delta > 0:
            self.zoom_in()
        else:
            self.zoom_out()
    
    def on_key(self, event):
        """Manejo de eventos de teclado"""
        if event.keysym == "Escape":
            # Cancelar operación actual
            if self.drawing:
                if self.temp_line:
                    self.canvas.delete(self.temp_line)
                self.drawing = False
                self.start_point = None
                self.temp_line = None
    
    def on_middle_button_press(self, event):
        """Inicia paneo con botón central"""
        self.panning = True
        self.pan_start = (event.x, event.y)

    def on_middle_button_drag(self, event):
        """Paneo mientras se arrastra el botón central"""
        if self.panning:
            dx = event.x - self.pan_start[0]
            dy = event.y - self.pan_start[1]
            self.pan_x -= dx  # Invertir el signo
            self.pan_y -= dy  # Invertir el signo
            self.pan_start = (event.x, event.y)
            self.redraw_all()

    def on_middle_button_release(self, event):
        """Finaliza paneo con botón central"""
        self.panning = False
    
    def draw_wall(self, wall):
        """Dibujar un muro en el canvas"""
        x1, y1 = self.world_to_screen(wall.start_point.x, wall.start_point.y)
        x2, y2 = self.world_to_screen(wall.end_point.x, wall.end_point.y)
        line_id = self.canvas.create_line(x1, y1, x2, y2, fill="black", width=3, tags="wall")
        wall.canvas_id = line_id
    
    def zoom_in(self):
        """Aumentar zoom"""
        self.zoom_factor *= 1.2
        self.redraw_all()
    
    def zoom_out(self):
        """Disminuir zoom"""
        self.zoom_factor /= 1.2
        self.redraw_all()
    
    def zoom_all(self):
        """Zoom para ver todos los elementos"""
        if not self.project.walls:
            return
        
        # Calcular bounding box de todos los muros
        min_x = min_y = float('inf')
        max_x = max_y = float('-inf')
        
        for wall in self.project.walls:
            min_x = min(min_x, wall.start_point.x, wall.end_point.x)
            max_x = max(max_x, wall.start_point.x, wall.end_point.x)
            min_y = min(min_y, wall.start_point.y, wall.end_point.y)
            max_y = max(max_y, wall.start_point.y, wall.end_point.y)
        
        # Centrar vista
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2
        
        # Calcular zoom apropiado
        width = max_x - min_x
        height = max_y - min_y
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if width > 0 and height > 0:
            zoom_x = canvas_width / (width * 1.2)
            zoom_y = canvas_height / (height * 1.2)
            self.zoom_factor = min(zoom_x, zoom_y)
        
        self.redraw_all()
    
    def clear_canvas(self):
        """Limpiar el canvas"""
        self.canvas.delete("wall")
        self.canvas.delete("temp")
        self.draw_grid()
    
    def redraw_all(self):
        """Redibujar todos los elementos"""
        self.clear_canvas()
        
        # Redibujar todos los muros
        for wall in self.project.walls:
            self.draw_wall(wall)
        
        self.draw_grid()