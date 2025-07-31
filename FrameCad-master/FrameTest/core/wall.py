from core.point import Point
import math

class Wall:
    """Representa un muro prefabricado"""
    
    def __init__(self, start_point, end_point, height=8.0, thickness=6.0):
        self.start_point = start_point
        self.end_point = end_point
        self.height = float(height)  # en pies
        self.thickness = float(thickness)  # en pulgadas
        self.material = "Concreto"
        self.openings = []  # Lista de aberturas (ventanas, puertas)
        self.panels = []  # Lista de paneles que componen este muro
        self.canvas_id = None  # ID del elemento en el canvas
    
    @property
    def length(self):
        """Longitud del muro en pies"""
        return self.start_point.distance_to(self.end_point) / 12.0  # convertir pulgadas a pies
    
    @property
    def area(self):
        """Área del muro en pies cuadrados"""
        return self.length * self.height
    
    @property
    def angle(self):
        """Ángulo del muro en radianes"""
        dx = self.end_point.x - self.start_point.x
        dy = self.end_point.y - self.start_point.y
        return math.atan2(dy, dx)
    
    @property
    def angle_degrees(self):
        """Ángulo del muro en grados"""
        return math.degrees(self.angle)
    
    def get_midpoint(self):
        """Obtener punto medio del muro"""
        return self.start_point.midpoint_to(self.end_point)
    
    def move(self, dx, dy):
        """Mover el muro por una distancia dada"""
        self.start_point.x += dx
        self.start_point.y += dy
        self.end_point.x += dx
        self.end_point.y += dy
    
    def rotate(self, angle, center_point=None):
        """Rotar el muro alrededor de un punto"""
        if center_point is None:
            center_point = self.get_midpoint()
        
        # Rotar start_point
        self._rotate_point(self.start_point, center_point, angle)
        # Rotar end_point
        self._rotate_point(self.end_point, center_point, angle)
    
    def _rotate_point(self, point, center, angle):
        """Rotar un punto alrededor de un centro"""
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        
        # Trasladar punto al origen
        x = point.x - center.x
        y = point.y - center.y
        
        # Rotar
        new_x = x * cos_a - y * sin_a
        new_y = x * sin_a + y * cos_a
        
        # Trasladar de vuelta
        point.x = new_x + center.x
        point.y = new_y + center.y
    
    def add_opening(self, opening):
        """Agregar una abertura (ventana o puerta)"""
        self.openings.append(opening)
    
    def get_net_area(self):
        """Obtener área neta (descontando aberturas)"""
        opening_area = sum(opening.area for opening in self.openings)
        return max(0, self.area - opening_area)
    
    def to_dict(self):
        """Convertir a diccionario para serialización"""
        return {
            'start_point': {'x': self.start_point.x, 'y': self.start_point.y},
            'end_point': {'x': self.end_point.x, 'y': self.end_point.y},
            'height': self.height,
            'thickness': self.thickness,
            'material': self.material,
            'openings': [opening.to_dict() for opening in self.openings]
        }
    
    @classmethod
    def from_dict(cls, data):
        """Crear Wall desde diccionario"""
        start_point = Point(data['start_point']['x'], data['start_point']['y'])
        end_point = Point(data['end_point']['x'], data['end_point']['y'])
        
        wall = cls(start_point, end_point, data['height'], data['thickness'])
        wall.material = data.get('material', 'Concreto')
        
        # TODO: Cargar openings cuando se implemente la clase Opening
        
        return wall
    
    def __str__(self):
        return f"Wall(length={self.length:.2f}ft, height={self.height}ft, thickness={self.thickness}in)"

