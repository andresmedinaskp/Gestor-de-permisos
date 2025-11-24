from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QListWidget, QLineEdit, 
                             QCheckBox, QGroupBox, QScrollArea, QSplitter,
                             QMessageBox, QApplication, QDialog, QFrame)  
from PyQt5.QtCore import Qt
from database import DatabaseManager
from windows.login_window import LoginWindow
from windows.permissions_window import PermissionsWindow
from widgets.theme_switch import ThemeSwitchButton

class MainWindow(QMainWindow):
    def __init__(self, config, theme_manager):
        super().__init__()
        self.config = config
        self.theme_manager = theme_manager
        self.db_manager = None
        self.selected_users = []
        self.setup_ui()
        self.load_initial_config()
    
    def setup_ui(self):
        self.setWindowTitle("Gestor de Permisos Firebird - Versión 4.1")
        self.setFixedSize(900, 700)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Header
        header_layout = self.create_header()
        layout.addLayout(header_layout)
        
        # Contenido principal
        main_splitter = self.create_main_content()
        layout.addWidget(main_splitter)
        
        # Footer
        footer_layout = self.create_footer()
        layout.addLayout(footer_layout)
        
        # Aplicar tema inicial
        self.apply_theme(self.config.load_theme())
    
    def create_header(self):
        layout = QHBoxLayout()
        
        # Título
        title = QLabel("GESTOR DE PERMISOS FIREBIRD")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #0078d4;")
        layout.addWidget(title)
        
        layout.addStretch()
        
        # Switch de tema
        self.theme_switch = ThemeSwitchButton()
        self.theme_switch.theme_changed.connect(self.on_theme_changed)
        layout.addWidget(self.theme_switch)
        
        return layout
    
    def create_main_content(self):
        splitter = QSplitter(Qt.Horizontal)
        
        # Panel izquierdo - Usuarios
        left_panel = self.create_users_panel()
        splitter.addWidget(left_panel)
        
        # Panel derecho - Seleccionados
        right_panel = self.create_selected_panel()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([500, 400])
        return splitter
    
    def create_users_panel(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Grupo de usuarios
        users_group = QGroupBox("Usuarios de la Base de Datos")
        users_layout = QVBoxLayout()
        
        # Búsqueda
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar usuarios...")
        self.search_input.textChanged.connect(self.filter_users)
        search_layout.addWidget(self.search_input)
        
        self.load_file_btn = QPushButton("Cargar desde Archivo")
        self.load_file_btn.clicked.connect(self.load_users_from_file)
        search_layout.addWidget(self.load_file_btn)
        
        users_layout.addLayout(search_layout)
        
        # Área de usuarios con scroll
        self.users_scroll = QScrollArea()
        self.users_widget = QWidget()
        self.users_layout = QVBoxLayout(self.users_widget)
        self.users_scroll.setWidget(self.users_widget)
        self.users_scroll.setWidgetResizable(True)
        users_layout.addWidget(self.users_scroll)
        
        users_group.setLayout(users_layout)
        layout.addWidget(users_group)
        
        # Botones de acción
        actions_layout = QHBoxLayout()
        self.select_all_btn = QPushButton("Seleccionar Todos")
        self.select_all_btn.clicked.connect(self.select_all_users)
        self.deselect_all_btn = QPushButton("Desmarcar Todos")
        self.deselect_all_btn.clicked.connect(self.deselect_all_users)
        
        actions_layout.addWidget(self.select_all_btn)
        actions_layout.addWidget(self.deselect_all_btn)
        layout.addLayout(actions_layout)
        
        return widget
    
    def create_selected_panel(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Usuarios seleccionados
        selected_group = QGroupBox("Usuarios Seleccionados")
        selected_layout = QVBoxLayout()
        self.selected_list = QListWidget()
        selected_layout.addWidget(self.selected_list)
        selected_group.setLayout(selected_layout)
        layout.addWidget(selected_group)
        
        # Panel de créditos
        credits_group = QGroupBox("Información del Desarrollo")
        credits_layout = QVBoxLayout()
        
        # Información del desarrollador
        developer_label = QLabel("Carlos Andres Camayo Medina")
        developer_label.setAlignment(Qt.AlignCenter)
        developer_label.setStyleSheet("""
            QLabel {
                color: #0078d4;
                font-size: 12px;
                font-weight: bold;
                padding: 8px;
                background-color: rgba(0, 120, 212, 0.1);
                border-radius: 4px;
            }
        """)
        credits_layout.addWidget(developer_label)
        
        # Versión
        version_label = QLabel("Versión 4.0 - Gestor de Permisos Firebird")
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setStyleSheet("color: #666666; font-size: 10px;")
        credits_layout.addWidget(version_label)
        
        credits_group.setLayout(credits_layout)
        layout.addWidget(credits_group)
        
        # Botón de permisos
        self.permissions_btn = QPushButton("Asignar Permisos")
        self.permissions_btn.clicked.connect(self.open_permissions_window)
        self.permissions_btn.setEnabled(False)
        layout.addWidget(self.permissions_btn)
        
        return widget
        
    def create_footer(self):
        layout = QHBoxLayout()
        
        # Botón de configuración
        self.config_btn = QPushButton("Configurar Conexión")
        self.config_btn.clicked.connect(self.open_config_window)
        layout.addWidget(self.config_btn)
        
        layout.addStretch()

        self.clean_nulls_btn = QPushButton("Eliminar Nulos")
        self.clean_nulls_btn.clicked.connect(self.run_clean_nulls)
        layout.addWidget(self.clean_nulls_btn)

        
        # Información de estado
        self.status_label = QLabel("Desconectado")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # Botón salir
        exit_btn = QPushButton("Salir")
        exit_btn.clicked.connect(self.close)
        layout.addWidget(exit_btn)
        
        return layout
    
    def load_initial_config(self):
        config_data = self.config.load_database_config()
        if config_data and config_data.get('database'):
            self.initialize_database(config_data)
        else:
            self.open_config_window()
    
    def initialize_database(self, config_data):
        try:
            self.db_manager = DatabaseManager(**config_data)
            if self.db_manager.test_connection():
                self.load_users()
                self.status_label.setText("Conectado")
                self.status_label.setStyleSheet("color: green;")
            else:
                self.status_label.setText("Error de conexión")
                self.status_label.setStyleSheet("color: red;")
        except Exception as e:
            self.status_label.setText("Error de conexión")
            self.status_label.setStyleSheet("color: red;")
            QMessageBox.critical(self, "Error", f"No se pudo conectar a la base de datos:\n{str(e)}")
    
    def load_users(self):
        if not self.db_manager:
            return
        
        try:
            # Limpiar layout actual
            for i in reversed(range(self.users_layout.count())): 
                widget = self.users_layout.itemAt(i).widget()
                if widget:
                    widget.deleteLater()
            
            self.user_checkboxes = []
            self.selected_users.clear()
            self.selected_list.clear()
            
            # Cargar usuarios
            users = self.db_manager.get_users()
            for user in users:
                checkbox = QCheckBox(user)
                checkbox.toggled.connect(lambda state, u=user: self.on_user_toggled(u, state))
                self.users_layout.addWidget(checkbox)
                self.user_checkboxes.append(checkbox)
            
            self.permissions_btn.setEnabled(False)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los usuarios:\n{str(e)}")
    
    def on_user_toggled(self, user, state):
        if state:
            if user not in self.selected_users:
                self.selected_users.append(user)
        else:
            if user in self.selected_users:
                self.selected_users.remove(user)
        
        self.update_selected_list()
        self.permissions_btn.setEnabled(len(self.selected_users) > 0)
    
    def update_selected_list(self):
        self.selected_list.clear()
        for user in self.selected_users:
            self.selected_list.addItem(user)
    
    def filter_users(self, text):
        for checkbox in self.user_checkboxes:
            visible = text.lower() in checkbox.text().lower()
            checkbox.setVisible(visible)
    
    def select_all_users(self):
        for checkbox in self.user_checkboxes:
            if checkbox.isVisible():
                checkbox.setChecked(True)
    
    def deselect_all_users(self):
        for checkbox in self.user_checkboxes:
            checkbox.setChecked(False)
    
    def load_users_from_file(self):
        from PyQt5.QtWidgets import QFileDialog
        filename, _ = QFileDialog.getOpenFileName(self, "Cargar usuarios", "", "Archivos de texto (*.txt)")
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as file:
                    users = [line.strip() for line in file if line.strip()]
                
                # Limpiar layout actual
                for i in reversed(range(self.users_layout.count())): 
                    widget = self.users_layout.itemAt(i).widget()
                    if widget:
                        widget.deleteLater()
                
                self.user_checkboxes = []
                self.selected_users.clear()
                self.selected_list.clear()
                
                for user in users:
                    checkbox = QCheckBox(user)
                    checkbox.toggled.connect(lambda state, u=user: self.on_user_toggled(u, state))
                    self.users_layout.addWidget(checkbox)
                    self.user_checkboxes.append(checkbox)
                
                QMessageBox.information(self, "Éxito", f"Se cargaron {len(users)} usuarios")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo cargar el archivo:\n{str(e)}")
    
    def open_config_window(self):
        login_window = LoginWindow(self.config, self)
        if login_window.exec_() == QDialog.Accepted:  # Ahora QDialog está importado
            config_data = self.config.load_database_config()
            if config_data:
                self.initialize_database(config_data)
    
    def open_permissions_window(self):
        if not self.db_manager:
            QMessageBox.warning(self, "Advertencia", "No hay conexión a la base de datos")
            return
        
        if not self.selected_users:
            QMessageBox.warning(self, "Advertencia", "No hay usuarios seleccionados")
            return
        
        permissions_window = PermissionsWindow(self.db_manager, self.selected_users, self)
        if permissions_window.exec_() == QDialog.Accepted:  # Ahora QDialog está importado
            # Reiniciar la selección después de aplicar permisos
            self.deselect_all_users()
            QMessageBox.information(self, "Completado", "Los permisos han sido aplicados exitosamente.\nLa selección de usuarios ha sido reiniciada.")
    
    def on_theme_changed(self, theme_name):
        self.apply_theme(theme_name)
        self.config.save_theme(theme_name)
    
    def apply_theme(self, theme_name):
        stylesheet = self.theme_manager.get_stylesheet(theme_name)
        self.setStyleSheet(stylesheet)
        self.theme_switch.set_theme(theme_name)

    def run_clean_nulls(self):
        if not self.db_manager:
            QMessageBox.warning(self, "Advertencia", "No hay conexión a la base de datos")
            return

        try:
            # 1. Actualizar el procedimiento (si tienes permisos)
            try:
                self.db_manager.update_buscar_nulos_procedure()
            except Exception:
                pass  # Si no tiene permisos, solo continúa (el SP ya existe)

            # 2. Ejecutar limpieza real
            reporte = self.db_manager.clean_all_nulls()

            # 3. Filtrar la tabla prohibida
            reporte = [r for r in reporte if r[0].upper() != "TEM_CARGAINICIAL4505"]

            # 4. Si no hay nada que mostrar
            if not reporte:
                QMessageBox.information(self, "Resultado", "No hay nulos por eliminar.")
                return

            # 5. Construcción del mensaje final
            msg = ""
            for tabla, campo, cantidad, eliminados in reporte:
                msg += (
                    f"Tabla: {tabla}\n"
                    f"Campo: {campo}\n"
                    f"Cantidad de nulos encontrados: {cantidad}\n"
                    f"Registros eliminados: {eliminados}\n\n"
                )

            QMessageBox.information(self, "Resultado", msg)

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
