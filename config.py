import configparser
from pathlib import Path

class Config:
    def __init__(self):
        self.config_file = Path('configuracion.ini')
        self.theme_file = Path('tema.ini')
    
    def load_database_config(self):
        """Carga la configuración de la base de datos"""
        config = configparser.ConfigParser()
        if self.config_file.exists():
            config.read(self.config_file)
            if config.has_section('conexion'):
                return {
                    'host': config.get('conexion', 'host', fallback='localhost'),
                    'database': config.get('conexion', 'ruta_db', fallback=''),
                    'user': config.get('conexion', 'usuario', fallback='SYSDBA'),
                    'password': config.get('conexion', 'contrasena', fallback='')
                }
        return None
    
    def save_database_config(self, host, database, user, password):
        """Guarda la configuración de la base de datos"""
        config = configparser.ConfigParser()
        config['conexion'] = {
            'host': host,
            'ruta_db': database,
            'usuario': user,
            'contrasena': password
        }
        with open(self.config_file, 'w') as configfile:
            config.write(configfile)
    
    def load_theme(self):
        """Carga el tema seleccionado"""
        config = configparser.ConfigParser()
        if self.theme_file.exists():
            config.read(self.theme_file)
            return config.get('tema', 'nombre', fallback='dark')
        return 'dark'
    
    def save_theme(self, theme_name):
        """Guarda el tema seleccionado"""
        config = configparser.ConfigParser()
        config['tema'] = {'nombre': theme_name}
        with open(self.theme_file, 'w') as configfile:
            config.write(configfile)