from PyQt5.QtWidgets import QPushButton
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtGui import QIcon

class ThemeSwitchButton(QPushButton):
    theme_changed = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_theme = 'dark'
        self.setFixedSize(40, 40)
        self.setCheckable(True)
        self.setChecked(False)
        self.clicked.connect(self.toggle_theme)
        self.update_appearance()
    
    def toggle_theme(self):
        self.current_theme = 'light' if self.current_theme == 'dark' else 'dark'
        self.update_appearance()
        self.theme_changed.emit(self.current_theme)
    
    def update_appearance(self):
        if self.current_theme == 'dark':
            self.setText('🌙')
            self.setToolTip('Cambiar a modo claro')
        else:
            self.setText('☀️')
            self.setToolTip('Cambiar a modo oscuro')
    
    def set_theme(self, theme_name):
        self.current_theme = theme_name
        self.setChecked(theme_name == 'light')
        self.update_appearance()