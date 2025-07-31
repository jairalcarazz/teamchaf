import math

class Point:
    """Representa un punto en 2D"""
    
    def __init__(self, x=0.0, y=0.0):
        self.x = float(x)
        self.y = float(y)
    
    def distance_to(self, other_point):
        """Calcular distancia a otro punto"""
        dx = self.x - other_point.x
        dy = self.y - other_point.y
        return math.sqrt(dx*dx + dy*dy)
    
    def midpoint_to(self, other_point):
        """Calcular punto medio entre este punto y otro"""
        mid_x = (self.x + other_point.x) / 2
        mid_y = (self.y + other_point.y) / 2
        return Point(mid_x, mid_y)
    
    def __str__(self):
        return f"Point({self.x:.2f}, {self.y:.2f})"
    
    def __repr__(self):
        return self.__str__()
