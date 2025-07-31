import json
from core.wall import Wall

class Project:
    """Representa un proyecto completo de diseño de muros"""
    
    def __init__(self):
        self.name = "Nuevo Proyecto"
        self.walls = []
        self.panels = []
        self.specifications = {
            'standard_panel_widths': [8, 10, 12, 16],  # pies
            'standard_panel_heights': [8, 9, 10],      # pies
            'default_wall_height': 8.0,               # pies
            'default_wall_thickness': 6.0,            # pulgadas
            'material_waste_factor': 0.05,            # 5% desperdicio
        }
        self.filename = None
    
    def add_wall(self, wall):
        """Agregar un muro al proyecto"""
        self.walls.append(wall)
    
    def remove_wall(self, wall):
        """Remover un muro del proyecto"""
        if wall in self.walls:
            self.walls.remove(wall)
    
    def clear_all(self):
        """Limpiar todos los muros del proyecto"""
        self.walls.clear()
        self.panels.clear()
    
    def get_total_wall_length(self):
        """Obtener longitud total de muros"""
        return sum(wall.length for wall in self.walls)
    
    def get_total_wall_area(self):
        """Obtener área total de muros"""
        return sum(wall.area for wall in self.walls)
    
    def get_total_net_area(self):
        """Obtener área neta total (descontando aberturas)"""
        return sum(wall.get_net_area() for wall in self.walls)
    
    def save_to_file(self, filename):
        """Guardar proyecto a archivo JSON"""
        project_data = {
            'name': self.name,
            'walls': [wall.to_dict() for wall in self.walls],
            'specifications': self.specifications,
            'version': '1.0'
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(project_data, f, indent=2, ensure_ascii=False)
        
        self.filename = filename
    
    def load_from_file(self, filename):
        """Cargar proyecto desde archivo JSON"""
        with open(filename, 'r', encoding='utf-8') as f:
            project_data = json.load(f)
        
        self.name = project_data.get('name', 'Proyecto Cargado')
        self.specifications = project_data.get('specifications', self.specifications)
        
        # Cargar muros
        self.walls.clear()
        for wall_data in project_data.get('walls', []):
            wall = Wall.from_dict(wall_data)
            self.walls.append(wall)
        
        self.filename = filename
    
    def get_project_summary(self):
        """Obtener resumen del proyecto"""
        return {
            'name': self.name,
            'total_walls': len(self.walls),
            'total_length': self.get_total_wall_length(),
            'total_area': self.get_total_wall_area(),
            'total_net_area': self.get_total_net_area(),
        }
    
    def __str__(self):
        summary = self.get_project_summary()
        return (f"Project: {summary['name']}\n"
                f"Walls: {summary['total_walls']}\n"
                f"Total Length: {summary['total_length']:.2f} ft\n"
                f"Total Area: {summary['total_area']:.2f} sq ft")
    