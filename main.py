import sys
import numpy as np
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout
from PyQt6.QtCore import QTimer
from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from OpenGL.GL import *
from OpenGL.GLU import *
import time


class PhysicsCanvas3D(QOpenGLWidget):
    """OpenGL widget for 3D physics simulation"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Physics state
        self.objects = []
        self.camera_distance = 10.0
        self.rotation_x = 20.0
        self.rotation_y = 30.0
        
        # Performance tracking
        self.last_time = time.time()
        self.fps = 0
        
        # Mouse interaction
        self.last_mouse_pos = None
        
    def initializeGL(self):
        """Initialize OpenGL context - called once"""
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
        
        # Lighting setup
        glLightfv(GL_LIGHT0, GL_POSITION, [5.0, 5.0, 5.0, 1.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.2, 0.2, 0.2, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.8, 0.8, 0.8, 1.0])
        
        glClearColor(0.1, 0.1, 0.15, 1.0)
        
        # Initialize physics objects
        self.init_simulation()
    
    def init_simulation(self):
        """Initialize your 3D physics objects"""
        # Example: simple rotating cubes
        self.objects = [
            {'pos': np.array([0.0, 0.0, 0.0]), 
             'vel': np.array([0.0, 0.0, 0.0]),
             'rot': np.array([0.0, 0.0, 0.0]),
             'ang_vel': np.array([30.0, 45.0, 20.0]),
             'size': 1.0,
             'color': (0.3, 0.6, 1.0)},
            
            {'pos': np.array([3.0, 0.0, 0.0]),
             'vel': np.array([0.0, 0.5, 0.0]),
             'rot': np.array([0.0, 0.0, 0.0]),
             'ang_vel': np.array([0.0, 60.0, 0.0]),
             'size': 0.7,
             'color': (1.0, 0.4, 0.3)},
        ]
    
    def resizeGL(self, w, h):
        """Handle window resize"""
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45.0, w / h if h != 0 else 1, 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)
    
    def paintGL(self):
        """Render the 3D scene"""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        
        # Camera setup
        gluLookAt(0, 0, self.camera_distance,  # Eye position
                  0, 0, 0,                      # Look at point
                  0, 1, 0)                      # Up vector
        
        glRotatef(self.rotation_x, 1, 0, 0)
        glRotatef(self.rotation_y, 0, 1, 0)
        
        # Draw grid
        self.draw_grid()
        
        # Draw physics objects
        for obj in self.objects:
            glPushMatrix()
            
            # Position
            glTranslatef(*obj['pos'])
            
            # Rotation
            glRotatef(obj['rot'][0], 1, 0, 0)
            glRotatef(obj['rot'][1], 0, 1, 0)
            glRotatef(obj['rot'][2], 0, 0, 1)
            
            # Color and draw
            glColor3f(*obj['color'])
            self.draw_cube(obj['size'])
            
            glPopMatrix()
        
    
    def draw_cube(self, size):
        """Draw a cube with given size"""
        s = size / 2
        
        glBegin(GL_QUADS)
        
        # Front face
        glNormal3f(0, 0, 1)
        glVertex3f(-s, -s, s)
        glVertex3f(s, -s, s)
        glVertex3f(s, s, s)
        glVertex3f(-s, s, s)
        
        # Back face
        glNormal3f(0, 0, -1)
        glVertex3f(-s, -s, -s)
        glVertex3f(-s, s, -s)
        glVertex3f(s, s, -s)
        glVertex3f(s, -s, -s)
        
        # Top face
        glNormal3f(0, 1, 0)
        glVertex3f(-s, s, -s)
        glVertex3f(-s, s, s)
        glVertex3f(s, s, s)
        glVertex3f(s, s, -s)
        
        # Bottom face
        glNormal3f(0, -1, 0)
        glVertex3f(-s, -s, -s)
        glVertex3f(s, -s, -s)
        glVertex3f(s, -s, s)
        glVertex3f(-s, -s, s)
        
        # Right face
        glNormal3f(1, 0, 0)
        glVertex3f(s, -s, -s)
        glVertex3f(s, s, -s)
        glVertex3f(s, s, s)
        glVertex3f(s, -s, s)
        
        # Left face
        glNormal3f(-1, 0, 0)
        glVertex3f(-s, -s, -s)
        glVertex3f(-s, -s, s)
        glVertex3f(-s, s, s)
        glVertex3f(-s, s, -s)
        
        glEnd()
    
    def draw_grid(self):
        """Draw reference grid"""
        glDisable(GL_LIGHTING)
        glColor3f(0.3, 0.3, 0.3)
        glBegin(GL_LINES)
        
        for i in range(-10, 11):
            glVertex3f(i, 0, -10)
            glVertex3f(i, 0, 10)
            glVertex3f(-10, 0, i)
            glVertex3f(10, 0, i)
        
        glEnd()
        glEnable(GL_LIGHTING)

    
    def update_physics(self, dt):
        """Update 3D physics state"""
        for obj in self.objects:
            # Update position
            obj['pos'] += obj['vel'] * dt
            
            # Update rotation
            obj['rot'] += obj['ang_vel'] * dt
            obj['rot'] %= 360
            
            # Example: simple boundary
            for i in range(3):
                if abs(obj['pos'][i]) > 5.0:
                    obj['vel'][i] *= -1
                    obj['pos'][i] = np.clip(obj['pos'][i], -5.0, 5.0)
    
    def mousePressEvent(self, event):
        """Handle mouse press for camera rotation"""
        self.last_mouse_pos = event.pos()
    
    def mouseMoveEvent(self, event):
        """Handle mouse drag for camera rotation"""
        if self.last_mouse_pos is not None:
            dx = event.pos().x() - self.last_mouse_pos.x()
            dy = event.pos().y() - self.last_mouse_pos.y()
            
            self.rotation_y += dx * 0.5
            self.rotation_x += dy * 0.5
            
            self.last_mouse_pos = event.pos()
            self.update()
    
    def wheelEvent(self, event):
        """Handle mouse wheel for camera zoom"""
        delta = event.angleDelta().y()
        self.camera_distance *= 0.999 ** delta
        self.camera_distance = max(3.0, min(50.0, self.camera_distance))
        self.update()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Physics Simulation")
        
        # Create 3D canvas
        self.canvas = PhysicsCanvas3D()
        
        # Layout
        central_widget = QWidget()
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        layout.setContentsMargins(0, 0, 0, 0)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)
        
        # Setup update timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_loop)
        self.timer.start(16)  # ~60 FPS
        
        self.last_time = time.time()
    
    def update_loop(self):
        current_time = time.time()
        dt = current_time - self.last_time
        self.last_time = current_time
        
        self.canvas.update_physics(dt)
        self.canvas.fps = 1.0 / dt if dt > 0 else 0
        
        # Show FPS in window title instead
        self.setWindowTitle(f"3D Physics Simulation - FPS: {self.canvas.fps:.1f}")
        
        self.canvas.update()



class PointCharge:
    def __init__(self, location, charge, velocity):
        self.location = location
        self.charge = charge
        self.velocity = velocity


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.resize(1024, 768)
    window.show()
    sys.exit(app.exec())








