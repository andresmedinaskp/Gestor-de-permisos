class ThemeManager:
    def __init__(self):
        self.themes = {
            'dark': self.dark_theme(),
            'light': self.light_theme()
        }
    
    def dark_theme(self):
        return {
            'primary': '#0078d4',
            'primary_hover': '#106ebe',
            'background': '#1e1e1e',
            'background_secondary': '#2b2b2b',
            'background_tertiary': '#3c3c3c',
            'text_primary': '#ffffff',
            'text_secondary': '#cccccc',
            'text_muted': '#888888',
            'border': '#555555',
            'success': '#107c10',
            'warning': '#d83b01',
            'error': '#e81123'
        }
    
    def light_theme(self):
        return {
            'primary': '#0078d4',
            'primary_hover': '#106ebe',
            'background': '#ffffff',
            'background_secondary': '#f8f9fa',
            'background_tertiary': '#e9ecef',
            'text_primary': '#212529',
            'text_secondary': '#495057',
            'text_muted': '#6c757d',
            'border': '#dee2e6',
            'success': '#28a745',
            'warning': '#ffc107',
            'error': '#dc3545'
        }
    
    def get_theme(self, theme_name):
        return self.themes.get(theme_name, self.dark_theme())
    
    def get_stylesheet(self, theme_name):
        theme = self.get_theme(theme_name)
        return f"""
            QMainWindow, QDialog, QWidget {{
                background-color: {theme['background']};
                color: {theme['text_primary']};
            }}
            
            QPushButton {{
                background-color: {theme['primary']};
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 12px;
            }}
            
            QPushButton:hover {{
                background-color: {theme['primary_hover']};
            }}
            
            QPushButton:disabled {{
                background-color: {theme['background_tertiary']};
                color: {theme['text_muted']};
            }}
            
            QListWidget, QLineEdit, QTextEdit {{
                background-color: {theme['background_secondary']};
                color: {theme['text_primary']};
                border: 1px solid {theme['border']};
                border-radius: 4px;
                padding: 4px;
                font-size: 12px;
            }}
            
            QLineEdit:focus, QListWidget:focus {{
                border: 1px solid {theme['primary']};
            }}
            
            QLabel {{
                color: {theme['text_primary']};
                font-size: 12px;
            }}
            
            QGroupBox {{
                color: {theme['text_primary']};
                font-weight: bold;
                border: 1px solid {theme['border']};
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 10px;
                font-size: 12px;
            }}
            
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 8px 0 8px;
                color: {theme['text_primary']};
            }}
            
            QCheckBox {{
                color: {theme['text_primary']};
                spacing: 8px;
                font-size: 12px;
            }}
            
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                border-radius: 3px;
            }}
            
            QCheckBox::indicator:unchecked {{
                border: 1px solid {theme['border']};
                background-color: {theme['background_secondary']};
            }}
            
            QCheckBox::indicator:checked {{
                border: 1px solid {theme['primary']};
                background-color: {theme['primary']};
            }}
            
            QProgressBar {{
                border: 1px solid {theme['border']};
                border-radius: 4px;
                text-align: center;
                color: {theme['text_primary']};
                font-size: 11px;
            }}
            
            QProgressBar::chunk {{
                background-color: {theme['primary']};
                border-radius: 3px;
            }}
            
            QScrollArea {{
                border: none;
                background-color: {theme['background_secondary']};
            }}
            
            QScrollBar:vertical {{
                background: {theme['background_tertiary']};
                width: 12px;
                margin: 0px;
                border-radius: 6px;
            }}
            
            QScrollBar::handle:vertical {{
                background: {theme['border']};
                border-radius: 6px;
                min-height: 20px;
            }}
            
            QScrollBar::handle:vertical:hover {{
                background: {theme['primary']};
            }}
            
            QSplitter::handle {{
                background: {theme['border']};
            }}
            
            QSplitter::handle:hover {{
                background: {theme['primary']};
            }}
        """