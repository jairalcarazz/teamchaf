import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QAction, QFileDialog, QMessageBox, QToolBar, QWidget
from PyQt5.QtGui import QPainter, QPen, QIcon
from PyQt5.QtCore import Qt, QPoint, QRect

class CADApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.walls = []
        self.windows = []
        self.doors = []
        self.dimensions = []
        self.posts = []
        self.drawing = False
        self.lastPoint = QPoint()
        self.currentFile = None
        self.currentTool = None
        self.show_grid = True
        self.pixels_per_inch = 100
        self.grid_spacing_inch = 6
        self.grid_spacing = int(self.pixels_per_inch * self.grid_spacing_inch)
        # --- NUEVO: variables para zoom y pan ---
        self.zoom = 1.0
        self.offset = QPoint(0, 0)
        self.panning = False
        self.pan_start = QPoint()
        self.drawing_wall = False
        self.wall_start_point = None
        self.temp_wall_end = None  # Para la previsualización del muro

    def initUI(self):
        self.setWindowTitle('FramerCad')
        self.setGeometry(100, 100, 1000, 800)

        self.createMenus()
        self.createToolbar()

        # Área principal de dibujo
        self.drawingArea = DrawingArea(self, self)
        self.setCentralWidget(self.drawingArea)

    def createMenus(self):
        menubar = self.menuBar()

        # Menú Archivo
        fileMenu = menubar.addMenu('Archivo')
        fileMenu.addAction(self.createAction('Nuevo', self.newFile, 'Ctrl+N'))
        fileMenu.addAction(self.createAction('Guardar', self.saveFile, 'Ctrl+S'))
        fileMenu.addAction(self.createAction('Guardar como', self.saveFileAs, 'Ctrl+Shift+S'))
        fileMenu.addAction(self.createAction('Cargar', self.loadFile, 'Ctrl+O'))

        # Menú Modelar
        modelMenu = menubar.addMenu('Modelar')
        modelMenu.addAction(self.createAction('Mostrar herramientas', self.toggleToolbar, 'Ctrl+T'))

        # Menú Exportar
        exportMenu = menubar.addMenu('Exportar')
        exportMenu.addAction(self.createAction('Exportar como PNG', self.exportPNG))

        # Menú Ayuda
        helpMenu = menubar.addMenu('Ayuda')
        helpMenu.addAction(self.createAction('Acerca de', self.showAbout))

        # Menú Ver
        viewMenu = menubar.addMenu('Ver')
        viewMenu.addAction(self.createAction('Mostrar/Ocultar Grid', self.toggleGrid, 'Ctrl+G'))

    def createAction(self, text, slot, shortcut=None):
        action = QAction(text, self)
        action.triggered.connect(slot)
        if shortcut:
            action.setShortcut(shortcut)
        return action

    def createToolbar(self):
        self.toolbar = QToolBar()
        self.addToolBar(Qt.LeftToolBarArea, self.toolbar)
        self.toolbar.setMovable(True)
        self.toolbar.setFloatable(True)

        current_dir = os.path.dirname(os.path.abspath(__file__))

        self.toolbar.addAction(self.createToolAction('Muro', self.setWallTool, os.path.join(current_dir, 'muro.png')))
        self.toolbar.addAction(self.createToolAction('Ventana', self.setWindowTool, os.path.join(current_dir, 'ventana.png')))
        self.toolbar.addAction(self.createToolAction('Puerta', self.setDoorTool, os.path.join(current_dir, 'puerta.png')))
        self.toolbar.addAction(self.createToolAction('Dimensión', self.setDimensionTool, os.path.join(current_dir, 'dimension.png')))
        self.toolbar.addAction(self.createToolAction('Poste', self.setPostTool, os.path.join(current_dir, 'poste.png')))

        self.toolbar.hide()  # Ocultar la barra de herramientas inicialmente

    def createToolAction(self, text, slot, icon_path):
        action = QAction(QIcon(icon_path), text, self)
        action.triggered.connect(slot)
        return action

    def toggleToolbar(self):
        if self.toolbar.isVisible():
            self.toolbar.hide()
        else:
            self.toolbar.show()

    def setWallTool(self):
        self.currentTool = 'wall'
        print("Herramienta de muro seleccionada")

    def setWindowTool(self):
        self.currentTool = 'window'
        print("Herramienta de ventana seleccionada")

    def setDoorTool(self):
        self.currentTool = 'door'
        print("Herramienta de puerta seleccionada")

    def setDimensionTool(self):
        self.currentTool = 'dimension'
        print("Herramienta de dimensión seleccionada")

    def setPostTool(self):
        self.currentTool = 'post'
        print("Herramienta de poste seleccionada")

    def newFile(self):
        self.walls = []
        self.windows = []
        self.doors = []
        self.dimensions = []
        self.posts = []
        self.currentFile = None
        self.update()
        print("Nuevo archivo creado")

    def saveFile(self):
        if self.currentFile:
            self.saveToFile(self.currentFile)
        else:
            self.saveFileAs()

    def saveFileAs(self):
        fileName, _ = QFileDialog.getSaveFileName(self, "Guardar Archivo", "", "Archivos RCAD (*.rcad)")
        if fileName:
            if not fileName.endswith('.rcad'):
                fileName += '.rcad'
            self.saveToFile(fileName)
            self.currentFile = fileName

    def saveToFile(self, fileName):
        with open(fileName, 'w') as file:
            # Aquí deberías implementar la lógica para guardar todos los elementos
            # Por ahora, solo guardaremos las paredes como ejemplo
            for wall in self.walls:
                file.write(f"wall,{wall[0].x()},{wall[0].y()},{wall[1].x()},{wall[1].y()}\n")
        print(f"Archivo guardado como {fileName}")

    def loadFile(self):
        fileName, _ = QFileDialog.getOpenFileName(self, "Cargar Archivo", "", "Archivos RCAD (*.rcad)")
        if fileName:
            self.loadFromFile(fileName)
            self.currentFile = fileName

    def loadFromFile(self, fileName):
        self.walls = []
        self.windows = []
        self.doors = []
        self.dimensions = []
        self.posts = []
        with open(fileName, 'r') as file:
            for line in file:
                parts = line.strip().split(',')
                if parts[0] == 'wall':
                    self.walls.append((QPoint(int(parts[1]), int(parts[2])), QPoint(int(parts[3]), int(parts[4]))))
        self.update()
        print(f"Archivo cargado: {fileName}")

    def exportPNG(self):
        fileName, _ = QFileDialog.getSaveFileName(self, "Exportar como PNG", "", "Imágenes PNG (*.png)")
        if fileName:
            if not fileName.endswith('.png'):
                fileName += '.png'
            # Aquí deberías implementar la lógica para exportar el dibujo como PNG
            print(f"Exportado como PNG: {fileName}")

    def showAbout(self):
        QMessageBox.about(self, "Acerca de", "CAD para Dibujo Rápido de Paredes\nVersión 1.0\n© 2024")

    def toggleGrid(self):
        self.show_grid = not self.show_grid
        self.update()

    def mousePressEvent(self, event):
        if self.currentTool == 'wall' and event.button() == Qt.LeftButton:
            pt = (event.pos() - self.offset) / self.zoom
            pt = self.snap_to_fraction(pt, 16)
            if not self.drawing_wall:
                # Primer clic: inicia el muro
                self.wall_start_point = pt
                self.drawing_wall = True
            else:
                # Segundo clic: termina el muro y prepara el siguiente
                self.walls.append((self.wall_start_point, pt))
                self.wall_start_point = pt  # El final es el nuevo inicio
                self.update()
        elif event.button() == Qt.LeftButton:
            # Otros elementos (ventana, puerta, etc.) pueden ir aquí
            pass
        elif event.button() == Qt.MiddleButton:
            self.panning = True
            self.pan_start = event.pos()

    def mouseMoveEvent(self, event):
        if self.panning:
            delta = event.pos() - self.pan_start
            self.offset += delta
            self.pan_start = event.pos()
            self.update()
        # Previsualización del muro SIEMPRE que estés en modo muro y ya diste el primer click
        if self.currentTool == 'wall' and self.drawing_wall and self.wall_start_point is not None:
            pt = (event.pos() - self.offset) / self.zoom
            pt = self.snap_to_fraction(pt, 16)
            self.temp_wall_end = pt
            self.update()
        else:
            self.temp_wall_end = None
        self.show_mouse_position(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.drawing:
            self.drawing = False
            endPoint = (event.pos() - self.offset) / self.zoom
            endPoint = self.snap_to_fraction(endPoint, 16)
            if self.currentTool == 'wall':
                self.walls.append((self.lastPoint, endPoint))
            elif self.currentTool == 'window':
                self.windows.append(QRect(self.lastPoint, endPoint).normalized())
            elif self.currentTool == 'door':
                self.doors.append(QRect(self.lastPoint, endPoint).normalized())
            elif self.currentTool == 'dimension':
                self.dimensions.append((self.lastPoint, endPoint))
            elif self.currentTool == 'post':
                self.posts.append(self.lastPoint)
            self.update()
        elif event.button() == Qt.MiddleButton:
            self.panning = False

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape and self.drawing_wall:
            self.drawing_wall = False
            self.wall_start_point = None
            self.update()

    def wheelEvent(self, event):
        # Zoom centrado en el mouse
        old_zoom = self.zoom
        if event.angleDelta().y() > 0:
            self.zoom *= 1.1
        else:
            self.zoom /= 1.1
        # Ajusta el offset para que el punto bajo el mouse permanezca fijo
        mouse_pos = event.pos()
        self.offset = mouse_pos - ((mouse_pos - self.offset) * (self.zoom / old_zoom))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.translate(self.offset)
        painter.scale(self.zoom, self.zoom)

        # --- DIBUJAR GRID ---
        if self.show_grid:
            painter.setPen(QPen(Qt.lightGray, 1, Qt.DotLine))
            width = self.width() / self.zoom
            height = self.height() / self.zoom
            for x in range(0, int(width), self.grid_spacing):
                painter.drawLine(int(x), 0, int(x), int(height))
            for y in range(0, int(height), self.grid_spacing):
                painter.drawLine(0, int(y), int(width), int(y))
        # --- FIN GRID ---

        # Dibujar muros
        painter.setPen(QPen(Qt.black, 2, Qt.SolidLine))
        for wall in self.walls:
            painter.drawLine(wall[0], wall[1])

        # Dibujar ventanas
        painter.setPen(QPen(Qt.blue, 2, Qt.SolidLine))
        for window in self.windows:
            painter.drawRect(window)

        # Dibujar puertas
        painter.setPen(QPen(Qt.red, 2, Qt.SolidLine))
        for door in self.doors:
            painter.drawArc(door, 0, 90 * 16)

        # Dibujar dimensiones
        painter.setPen(QPen(Qt.green, 1, Qt.DashLine))
        for dim in self.dimensions:
            painter.drawLine(dim[0], dim[1])

        # Dibujar postes
        painter.setPen(QPen(Qt.black, 1, Qt.SolidLine))
        for post in self.posts:
            painter.drawEllipse(post, 5, 5)

        # --- DIBUJAR PREVISUALIZACION DEL MURO ---
        if self.currentTool == 'wall' and self.drawing_wall and self.wall_start_point is not None and self.temp_wall_end is not None:
            painter.setPen(QPen(Qt.lightGray, 2, Qt.DashLine))
            painter.drawLine(self.wall_start_point, self.temp_wall_end)
        # --- FIN PREVISUALIZACION ---

    def pixels_to_inches(self, px):
        return px / self.pixels_per_inch

    def inches_to_pixels(self, inch):
        return int(round(inch * self.pixels_per_inch))

    def snap_to_fraction(self, point, fraction=16):
        # Convierte a pulgadas
        x_in = self.pixels_to_inches(point.x())
        y_in = self.pixels_to_inches(point.y())
        # Redondea a la fracción más cercana
        x_snap = round(x_in * fraction) / fraction
        y_snap = round(y_in * fraction) / fraction
        # Devuelve en píxeles
        return QPoint(self.inches_to_pixels(x_snap), self.inches_to_pixels(y_snap))

    def inches_to_feet_inches(self, inches):
        feet = int(inches // 12)
        inch = int(inches % 12)
        frac = inches - int(inches)
        sixteenths = round(frac * 16)
        return feet, inch, sixteenths

    def show_mouse_position(self, event):
        pt = self.snap_to_fraction(event.pos(), 16)
        x_in = self.pixels_to_inches(pt.x())
        y_in = self.pixels_to_inches(pt.y())
        fx, ix, sx = self.inches_to_feet_inches(x_in)
        fy, iy, sy = self.inches_to_feet_inches(y_in)
        msg = f"X: {fx}' {ix}\" {sx}/16   Y: {fy}' {iy}\" {sy}/16"
        self.statusBar().showMessage(msg)

class DrawingArea(QWidget):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.setMouseTracking(True)

    def mousePressEvent(self, event):
        self.app.mousePressEvent(event)

    def mouseMoveEvent(self, event):
        self.app.mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.app.mouseReleaseEvent(event)

    def paintEvent(self, event):
        self.app.paintEvent(event)

def main():
    app = QApplication(sys.argv)
    ex = CADApp()
    ex.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
