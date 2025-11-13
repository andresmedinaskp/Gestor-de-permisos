from PyQt5.QtCore import QThread, pyqtSignal
from database import DatabaseManager

class PermissionThread(QThread):
    progress_updated = pyqtSignal(int, str)  # progreso, mensaje
    finished_signal = pyqtSignal(bool, str)  # éxito, mensaje
    
    def __init__(self, db_manager: DatabaseManager, users: list, elements: list, permission_type: str):
        super().__init__()
        self.db_manager = db_manager
        self.users = users
        self.elements = elements
        self.permission_type = permission_type
        self.is_cancelled = False
    
    def cancel(self):
        """Cancela la operación"""
        self.is_cancelled = True
    
    def run(self):
        try:
            total_elements = len(self.elements)
            total_operations = total_elements * len(self.users)
            completed_operations = 0
            
            success_count = 0
            
            for i, element in enumerate(self.elements):
                if self.is_cancelled:
                    break
                
                # Actualizar progreso
                self.progress_updated.emit(
                    int((completed_operations / total_operations) * 100) if total_operations > 0 else 0,
                    f"Procesando {element}..."
                )
                
                # Aplicar permisos según el tipo
                if self.permission_type == 'procedimientos':
                    count = self.db_manager.grant_procedure_permissions(element, self.users)
                elif self.permission_type == 'tablas':
                    count = self.db_manager.grant_table_permissions(element, self.users)
                elif self.permission_type == 'generadores':
                    count = self.db_manager.grant_generator_permissions(element, self.users)
                else:
                    count = 0
                
                success_count += count
                completed_operations += len(self.users)
                
                # Pequeña pausa para no saturar la base de datos
                self.msleep(10)
            
            # Ejecutar bloque adicional para generadores
            if self.permission_type == 'generadores' and not self.is_cancelled:
                self.progress_updated.emit(90, "Aplicando permisos adicionales...")
                self.db_manager.execute_generator_block()
            
            if self.is_cancelled:
                self.finished_signal.emit(False, "Operación cancelada por el usuario")
            else:
                self.finished_signal.emit(
                    True, 
                    f"Permisos aplicados exitosamente.\n"
                    f"Elementos procesados: {success_count}/{total_operations}"
                )
                
        except Exception as e:
            self.finished_signal.emit(False, f"Error al aplicar permisos: {str(e)}")