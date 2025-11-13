import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer
import config
import themes
from windows.main_window import MainWindow

def main():
    # Crear aplicación
    app = QApplication(sys.argv)
    app.setApplicationName("Gestor de Permisos Firebird")
    app.setApplicationVersion("4.0")
    
    # Configuración
    config_manager = config.Config()
    theme_manager = themes.ThemeManager()
    
    # Crear ventana principal
    window = MainWindow(config_manager, theme_manager)
    window.show()
    
    # Ejecutar aplicación
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
# pyinstaller --onefile --icon=proteger.ico --name="Gestor de permisos" --noconsole main.py
#--onefile: Crea un solo archivo ejecutable.
#--icon=json.ico: Establece el icono del ejecutable.
#--name=Consolidaddor_de_Json: Especifica el nombre del ejecutable.
#--noconsole: Evita que se abra una ventana de consola (la pantalla negra) cuando se ejecute la aplicación. Esta es la clave para lo que necesitas.
#main.py: Especifica el script de Python que se convertirá en un ejecutable.