from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QListWidget, QLineEdit, QCheckBox,
                             QGroupBox, QScrollArea, QWidget, QMessageBox,
                             QSplitter, QProgressBar,QProgressBar)
from PyQt5.QtCore import Qt
from database import DatabaseManager
from threads import PermissionThread
from widgets.progress_dialog import ProgressDialog

class PermissionsWindow(QDialog):
    def __init__(self, db_manager: DatabaseManager, selected_users: list, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.selected_users = selected_users
        self.current_elements = []
        self.current_type = None
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Asignar Permisos")
        self.setFixedSize(1000, 700)
        
        layout = QVBoxLayout()
        
        # Título
        title = QLabel("SELECCIONAR PERMISOS")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)
        
        # Splitter principal
        splitter = QSplitter(Qt.Horizontal)
        
        # Panel izquierdo
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # Panel derecho
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([600, 400])
        layout.addWidget(splitter)
        
        # Barra inferior
        bottom_layout = self.create_bottom_layout()
        layout.addLayout(bottom_layout)
        
        self.setLayout(layout)
        
        # Inicializar
        self.update_users_list()
    
    def create_left_panel(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Tipo de permisos
        type_group = QGroupBox("Tipo de Permisos")
        type_layout = QVBoxLayout()
        
        self.proc_check = QCheckBox("Procedimientos Almacenados")
        self.table_check = QCheckBox("Tablas")
        self.gen_check = QCheckBox("Generadores")
        
        self.proc_check.toggled.connect(lambda: self.on_type_changed('procedimientos'))
        self.table_check.toggled.connect(lambda: self.on_type_changed('tablas'))
        self.gen_check.toggled.connect(lambda: self.on_type_changed('generadores'))
        
        type_layout.addWidget(self.proc_check)
        type_layout.addWidget(self.table_check)
        type_layout.addWidget(self.gen_check)
        type_group.setLayout(type_layout)
        layout.addWidget(type_group)
        
        # Búsqueda y carga
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar elementos...")
        self.search_input.textChanged.connect(self.filter_elements)
        search_layout.addWidget(self.search_input)
        
        self.load_btn = QPushButton("Cargar desde Archivo")
        self.load_btn.clicked.connect(self.load_from_file)
        self.load_btn.hide()
        search_layout.addWidget(self.load_btn)
        
        layout.addLayout(search_layout)
        
        # Elementos
        elements_group = QGroupBox("Elementos Disponibles")
        elements_layout = QVBoxLayout()
        
        self.elements_scroll = QScrollArea()
        self.elements_widget = QWidget()
        self.elements_layout = QVBoxLayout(self.elements_widget)
        self.elements_scroll.setWidget(self.elements_widget)
        self.elements_scroll.setWidgetResizable(True)
        
        elements_layout.addWidget(self.elements_scroll)
        elements_group.setLayout(elements_layout)
        layout.addWidget(elements_group)
        
        # Acciones
        actions_layout = QHBoxLayout()
        self.select_all_btn = QPushButton("Seleccionar Todos")
        self.select_all_btn.clicked.connect(self.select_all_elements)
        self.deselect_all_btn = QPushButton("Desmarcar Todos")
        self.deselect_all_btn.clicked.connect(self.deselect_all_elements)
        
        actions_layout.addWidget(self.select_all_btn)
        actions_layout.addWidget(self.deselect_all_btn)
        layout.addLayout(actions_layout)
        
        return widget
    
    def create_right_panel(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Elementos seleccionados
        selected_group = QGroupBox("Elementos Seleccionados")
        selected_layout = QVBoxLayout()
        self.selected_list = QListWidget()
        selected_layout.addWidget(self.selected_list)
        selected_group.setLayout(selected_layout)
        layout.addWidget(selected_group)
        
        # Usuarios seleccionados
        users_group = QGroupBox("Usuarios Seleccionados")
        users_layout = QVBoxLayout()
        self.users_list = QListWidget()
        users_layout.addWidget(self.users_list)
        users_group.setLayout(users_layout)
        layout.addWidget(users_group)
        
        return widget
    
    def create_bottom_layout(self):
        layout = QHBoxLayout()
        
        # Barra de progreso
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedHeight(20)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #555555;
                border-radius: 3px;
                text-align: center;
                color: white;
            }
            QProgressBar::chunk {
                background-color: #0078d4;
                border-radius: 2px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        layout.addStretch()
        
        # Información
        info_label = QLabel(f"Usuarios seleccionados: {len(self.selected_users)}")
        info_label.setStyleSheet("color: #666666; font-size: 11px;")
        layout.addWidget(info_label)
        
        layout.addStretch()
        
        # Botones de acción
        self.apply_btn = QPushButton("Aplicar Permisos")
        self.apply_btn.clicked.connect(self.apply_permissions)
        self.apply_btn.setEnabled(False)
        layout.addWidget(self.apply_btn)
        
        cancel_btn = QPushButton("Cancelar")
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(cancel_btn)
        
        return layout
    
    def update_users_list(self):
        self.users_list.clear()
        for user in self.selected_users:
            self.users_list.addItem(user)
    
    def on_type_changed(self, permission_type):
        # Desmarcar otros tipos
        if permission_type == 'procedimientos' and self.proc_check.isChecked():
            self.table_check.setChecked(False)
            self.gen_check.setChecked(False)
            self.load_btn.setText("Cargar Procedimientos")
            self.load_btn.show()
            self.load_elements('procedimientos')
        elif permission_type == 'tablas' and self.table_check.isChecked():
            self.proc_check.setChecked(False)
            self.gen_check.setChecked(False)
            self.load_btn.setText("Cargar Tablas")
            self.load_btn.show()
            self.load_elements('tablas')
        elif permission_type == 'generadores' and self.gen_check.isChecked():
            self.proc_check.setChecked(False)
            self.table_check.setChecked(False)
            self.load_btn.setText("Cargar Generadores")
            self.load_btn.show()
            self.load_elements('generadores')
        else:
            self.current_type = None
            self.load_btn.hide()
            self.clear_elements()
    
    def load_elements(self, element_type):
        self.current_type = element_type
        self.clear_elements()
        
        try:
            if element_type == 'procedimientos':
                elements = self.db_manager.get_procedures()
            elif element_type == 'tablas':
                elements = self.db_manager.get_tables()
            elif element_type == 'generadores':
                elements = self.db_manager.get_generators()
            else:
                elements = []
            
            self.current_elements = elements
            for element in elements:
                self.add_element_checkbox(element)
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudieron cargar los elementos:\n{str(e)}")
    
    def clear_elements(self):
        for i in reversed(range(self.elements_layout.count())): 
            widget = self.elements_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        self.selected_list.clear()
        self.apply_btn.setEnabled(False)
    
    def add_element_checkbox(self, element_text):
        checkbox = QCheckBox(element_text)
        checkbox.toggled.connect(lambda state, el=element_text: self.on_element_toggled(el, state))
        self.elements_layout.addWidget(checkbox)
    
    def on_element_toggled(self, element, state):
        items = [self.selected_list.item(i).text() for i in range(self.selected_list.count())]
        
        if state and element not in items:
            self.selected_list.addItem(element)
        elif not state and element in items:
            items.remove(element)
            self.selected_list.clear()
            for item in items:
                self.selected_list.addItem(item)
        
        self.apply_btn.setEnabled(self.selected_list.count() > 0)
    
    def filter_elements(self, text):
        for i in range(self.elements_layout.count()):
            widget = self.elements_layout.itemAt(i).widget()
            if isinstance(widget, QCheckBox):
                visible = text.lower() in widget.text().lower()
                widget.setVisible(visible)
    
    def select_all_elements(self):
        for i in range(self.elements_layout.count()):
            widget = self.elements_layout.itemAt(i).widget()
            if isinstance(widget, QCheckBox) and widget.isVisible():
                widget.setChecked(True)
    
    def deselect_all_elements(self):
        for i in range(self.elements_layout.count()):
            widget = self.elements_layout.itemAt(i).widget()
            if isinstance(widget, QCheckBox):
                widget.setChecked(False)
    
    def load_from_file(self):
        from PyQt5.QtWidgets import QFileDialog
        filename, _ = QFileDialog.getOpenFileName(self, "Cargar elementos", "", "Archivos de texto (*.txt)")
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as file:
                    elements = [line.strip() for line in file if line.strip()]
                
                self.clear_elements()
                for element in elements:
                    self.add_element_checkbox(element)
                    # Marcar automáticamente
                    for i in range(self.elements_layout.count()):
                        widget = self.elements_layout.itemAt(i).widget()
                        if isinstance(widget, QCheckBox) and widget.text() == element:
                            widget.setChecked(True)
                            break
                
                QMessageBox.information(self, "Éxito", f"Se cargaron {len(elements)} elementos")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"No se pudo cargar el archivo:\n{str(e)}")
    
    def apply_permissions(self):
        if not self.current_type:
            QMessageBox.warning(self, "Advertencia", "Seleccione un tipo de permiso")
            return
        
        selected_elements = [self.selected_list.item(i).text() for i in range(self.selected_list.count())]
        if not selected_elements:
            QMessageBox.warning(self, "Advertencia", "Seleccione al menos un elemento")
            return
        
        reply = QMessageBox.question(
            self, "Confirmar",
            f"¿Aplicar permisos de {self.current_type} a {len(selected_elements)} elementos "
            f"para {len(self.selected_users)} usuarios?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Deshabilitar botones durante el proceso
            self.apply_btn.setEnabled(False)
            self.proc_check.setEnabled(False)
            self.table_check.setEnabled(False)
            self.gen_check.setEnabled(False)
            self.load_btn.setEnabled(False)
            self.select_all_btn.setEnabled(False)
            self.deselect_all_btn.setEnabled(False)
            
            # Mostrar barra de progreso en la ventana actual
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            
            self.execute_permission_application(selected_elements)

    def execute_permission_application(self, elements):
        # Hilo para aplicar permisos
        self.thread = PermissionThread(
            self.db_manager, self.selected_users, elements, self.current_type
        )
        self.thread.progress_updated.connect(self.update_progress)
        self.thread.finished_signal.connect(self.on_permissions_finished)
        self.thread.start()

    def update_progress(self, value, message=""):
        """Actualiza la barra de progreso y muestra mensajes"""
        self.progress_bar.setValue(value)
        if message:
            # Puedes agregar un label para mostrar mensajes si lo deseas
            pass

    def on_permissions_finished(self, success, message):
        # Restaurar estado de los botones
        self.apply_btn.setEnabled(True)
        self.proc_check.setEnabled(True)
        self.table_check.setEnabled(True)
        self.gen_check.setEnabled(True)
        self.load_btn.setEnabled(True)
        self.select_all_btn.setEnabled(True)
        self.deselect_all_btn.setEnabled(True)
        
        # Ocultar barra de progreso
        self.progress_bar.setVisible(False)
        self.progress_bar.setValue(0)
        
        if success:
            QMessageBox.information(self, "Éxito", message)
            self.accept()  # Cerrar ventana y reiniciar
        else:
            QMessageBox.critical(self, "Error", message)