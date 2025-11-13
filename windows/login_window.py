from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox, QFrame, 
                             QWidget)
from PyQt5.QtCore import Qt
from database import DatabaseManager

class LoginWindow(QDialog):
    def __init__(self, config, parent=None):
        super().__init__(parent)
        self.config = config
        self.parent = parent
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Configuración de Conexión Firebird")
        self.setFixedSize(500, 650)  # Aumenté el tamaño para mejor visualización
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)  # Márgenes más generosos
        
        # Título
        title = QLabel("CONFIGURACIÓN DE CONEXIÓN")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #0078d4;
                margin-bottom: 20px;
                padding: 10px;
                background-color: rgba(0, 120, 212, 0.1);
                border-radius: 5px;
            }
        """)
        layout.addWidget(title)
        
        # Línea separadora
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setStyleSheet("background-color: #cccccc; margin: 10px 0px;")
        layout.addWidget(separator)
        
        # Contenedor para los campos
        fields_container = QWidget()
        fields_layout = QVBoxLayout(fields_container)
        fields_layout.setSpacing(12)
        fields_layout.setContentsMargins(10, 10, 10, 10)
        
        # Campos de configuración con mejor estilo
        fields = [
            ("Host del Servidor:", "host_input", "localhost (dejar vacío para local)"),
            ("Ruta de la Base de Datos:", "database_input", "Ej: C:/ruta/a/base.fdb"),
            ("Usuario:", "user_input", "SYSDBA"),
            ("Contraseña:", "password_input", "Ingrese la contraseña")
        ]
        
        for label_text, attr_name, placeholder in fields:
            # Label
            label = QLabel(label_text)
            label.setStyleSheet("font-weight: bold; color: #333333; font-size: 12px;")
            fields_layout.addWidget(label)
            
            # Campo de entrada
            input_field = QLineEdit()
            input_field.setPlaceholderText(placeholder)
            input_field.setMinimumHeight(35)
            
            if attr_name == 'password_input':
                input_field.setEchoMode(QLineEdit.Password)
            
            # Estilo consistente para los campos
            input_field.setStyleSheet("""
                QLineEdit {
                    padding: 8px 12px;
                    border: 2px solid #dddddd;
                    border-radius: 5px;
                    font-size: 12px;
                    background-color: white;
                }
                QLineEdit:focus {
                    border-color: #0078d4;
                    background-color: #f8fdff;
                }
            """)
            
            setattr(self, attr_name, input_field)
            fields_layout.addWidget(input_field)
            
            # Espacio entre campos
            fields_layout.addSpacing(5)
        
        layout.addWidget(fields_container)
        
        # Información de ayuda
        help_label = QLabel(
            "💡 <b>Nota:</b> Para conexión local, puede dejar el host vacío.<br>"
            "Asegúrese de que el servicio Firebird esté ejecutándose."
        )
        help_label.setStyleSheet("""
            QLabel {
                color: #666666;
                font-size: 11px;
                background-color: #fff9e6;
                border: 1px solid #ffe58f;
                border-radius: 5px;
                padding: 10px;
                margin: 10px 0px;
            }
        """)
        help_label.setWordWrap(True)
        layout.addWidget(help_label)
        
        # Botones con mejor distribución
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.test_btn = QPushButton("🔍 Probar Conexión")
        self.test_btn.setMinimumHeight(40)
        self.test_btn.clicked.connect(self.test_connection)
        self.test_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        
        self.connect_btn = QPushButton("✅ Conectar")
        self.connect_btn.setMinimumHeight(40)
        self.connect_btn.clicked.connect(self.accept_connection)
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078d4;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
        """)
        
        self.cancel_btn = QPushButton("❌ Cancelar")
        self.cancel_btn.setMinimumHeight(40)
        self.cancel_btn.clicked.connect(self.reject)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        
        button_layout.addWidget(self.test_btn)
        button_layout.addWidget(self.connect_btn)
        button_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # Cargar configuración existente
        self.load_config()
        
        # Enfocar el primer campo
        self.host_input.setFocus()
    
    def load_config(self):
        config_data = self.config.load_database_config()
        if config_data:
            self.host_input.setText(config_data.get('host', ''))
            self.database_input.setText(config_data.get('database', ''))
            self.user_input.setText(config_data.get('user', ''))
            self.password_input.setText(config_data.get('password', ''))
    
    def test_connection(self):
        connection_data = self.get_connection_data()
        if not connection_data['database']:
            QMessageBox.warning(self, "Campo Requerido", 
                              "Por favor ingrese la ruta de la base de datos")
            self.database_input.setFocus()
            return
        
        # Mostrar mensaje de espera
        self.test_btn.setText("Probando...")
        self.test_btn.setEnabled(False)
        
        try:
            db_manager = DatabaseManager(**connection_data)
            if db_manager.test_connection():
                QMessageBox.information(self, "Conexión Exitosa", 
                                      "✅ La conexión se estableció correctamente")
            else:
                QMessageBox.critical(self, "Error de Conexión", 
                                   "❌ No se pudo establecer la conexión")
        except Exception as e:
            QMessageBox.critical(self, "Error", 
                               f"❌ No se pudo conectar a la base de datos:\n\n{str(e)}")
        finally:
            self.test_btn.setText("🔍 Probar Conexión")
            self.test_btn.setEnabled(True)
    
    def get_connection_data(self):
        return {
            'host': self.host_input.text().strip() or 'localhost',
            'database': self.database_input.text().strip(),
            'user': self.user_input.text().strip() or 'SYSDBA',
            'password': self.password_input.text()
        }
    
    def accept_connection(self):
        connection_data = self.get_connection_data()
        if not connection_data['database']:
            QMessageBox.warning(self, "Campo Requerido", 
                              "Por favor ingrese la ruta de la base de datos")
            self.database_input.setFocus()
            return
        
        try:
            db_manager = DatabaseManager(**connection_data)
            if db_manager.test_connection():
                self.config.save_database_config(**connection_data)
                QMessageBox.information(self, "Configuración Guardada", 
                                      "✅ Configuración guardada y conexión establecida")
                self.accept()
            else:
                QMessageBox.critical(self, "Error de Conexión", 
                                   "❌ No se pudo establecer la conexión")
        except Exception as e:
            QMessageBox.critical(self, "Error", 
                               f"❌ No se pudo conectar a la base de datos:\n\n{str(e)}")