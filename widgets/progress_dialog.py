from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QProgressBar, QPushButton
from PyQt5.QtCore import Qt

class ProgressDialog(QDialog):
    def __init__(self, title="Procesando", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedSize(400, 150)
        self.setModal(True)
        
        layout = QVBoxLayout()
        
        self.message_label = QLabel("Iniciando proceso...")
        layout.addWidget(self.message_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.progress_bar)
        
        self.cancel_button = QPushButton("Cancelar")
        self.cancel_button.clicked.connect(self.cancel)
        layout.addWidget(self.cancel_button)
        
        self.setLayout(layout)
        
        self.is_cancelled = False
    
    def update_progress(self, value, message=""):
        self.progress_bar.setValue(value)
        if message:
            self.message_label.setText(message)
    
    def cancel(self):
        self.is_cancelled = True
        self.message_label.setText("Cancelando...")
        self.cancel_button.setEnabled(False)
        self.reject()