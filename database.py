import firebirdsql
from typing import List, Tuple, Dict

class DatabaseManager:
    def __init__(self, host: str, database: str, user: str, password: str):
        self.host = host
        self.database = database
        self.user = user
        self.password = password
    
    def test_connection(self) -> bool:
        """Prueba la conexión a la base de datos"""
        try:
            conn = self._connect()
            conn.close()
            return True
        except Exception:
            return False
    
    def _connect(self):
        """Establece conexión con la base de datos"""
        return firebirdsql.connect(
            host=self.host,
            database=self.database,
            user=self.user,
            password=self.password,
            charset='WIN1252'
        )
    
    def get_users(self) -> List[str]:
        """Obtiene lista de usuarios de la base de datos"""
        try:
            conn = self._connect()
            cursor = conn.cursor()
            cursor.execute("SELECT LOGIN FROM SYSUSERS ORDER BY LOGIN")
            users = [row[0] for row in cursor.fetchall()]
            conn.close()
            return users
        except Exception as e:
            raise Exception(f"Error al cargar usuarios: {str(e)}")
    
    def get_procedures(self) -> List[str]:
        """Obtiene lista de procedimientos almacenados"""
        try:
            conn = self._connect()
            cursor = conn.cursor()
            cursor.execute("SELECT TRIM(RDB$PROCEDURE_NAME) FROM RDB$PROCEDURES ORDER BY RDB$PROCEDURE_NAME")
            procedures = [row[0] for row in cursor.fetchall()]
            conn.close()
            return procedures
        except Exception as e:
            raise Exception(f"Error al cargar procedimientos: {str(e)}")
    
    def get_tables(self) -> List[str]:
        """Obtiene lista de tablas"""
        try:
            conn = self._connect()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT TRIM(RDB$RELATION_NAME) 
                FROM RDB$RELATIONS 
                WHERE RDB$VIEW_SOURCE IS NULL 
                AND COALESCE(RDB$SYSTEM_FLAG, 0) = 0 
                ORDER BY RDB$RELATION_NAME
            """)
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            return tables
        except Exception as e:
            raise Exception(f"Error al cargar tablas: {str(e)}")
    
    def get_generators(self) -> List[str]:
        """Obtiene lista de generadores"""
        try:
            conn = self._connect()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT TRIM(RDB$GENERATOR_NAME) 
                FROM RDB$GENERATORS 
                WHERE COALESCE(RDB$SYSTEM_FLAG, 0) = 0 
                ORDER BY RDB$GENERATOR_NAME
            """)
            generators = [row[0] for row in cursor.fetchall()]
            conn.close()
            return generators
        except Exception as e:
            raise Exception(f"Error al cargar generadores: {str(e)}")
    
    def grant_procedure_permissions(self, procedure: str, users: List[str]) -> int:
        """Concede permisos de ejecución en procedimientos"""
        return self._grant_permissions(f"GRANT EXECUTE ON PROCEDURE {procedure} TO", users)
    
    def grant_table_permissions(self, table: str, users: List[str]) -> int:
        """Concede permisos en tablas"""
        return self._grant_permissions(f"GRANT SELECT, INSERT, UPDATE, DELETE, REFERENCES ON TABLE {table} TO", users)
    
    def grant_generator_permissions(self, generator: str, users: List[str]) -> int:
        """Concede permisos de uso en generadores"""
        return self._grant_permissions(f"GRANT USAGE ON SEQUENCE {generator} TO", users)
    
    def _grant_permissions(self, grant_sql: str, users: List[str]) -> int:
        """Ejecuta sentencias GRANT para múltiples usuarios"""
        success_count = 0
        try:
            conn = self._connect()
            cursor = conn.cursor()
            
            for user in users:
                try:
                    cursor.execute(f"{grant_sql} {user}")
                    success_count += 1
                except Exception:
                    continue
            
            conn.commit()
            conn.close()
            
        except Exception:
            pass
            
        return success_count
    
    def execute_generator_block(self):
        """Ejecuta el bloque adicional para permisos de generadores"""
        try:
            conn = self._connect()
            cursor = conn.cursor()
            cursor.execute("""
                EXECUTE BLOCK AS 
                DECLARE VARIABLE V_NOMBRE_USUARIO VARCHAR(15); 
                DECLARE VARIABLE STMT VARCHAR(1024); 
                BEGIN
                    FOR SELECT LOGIN FROM SYSUSERS INTO :V_NOMBRE_USUARIO 
                    DO 
                    BEGIN
                        STMT = 'GRANT ALTER ANY SEQUENCE TO USER "' || V_NOMBRE_USUARIO || '";';
                        EXECUTE STATEMENT STMT;
                    END
                END
            """)
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False