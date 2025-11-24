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
    
    def update_buscar_nulos_procedure(self):
        """Actualiza o crea el procedimiento BUSCAR_NULOS en la base de datos."""
        sql = """
        
        CREATE OR ALTER PROCEDURE BUSCAR_NULOS  
        RETURNS (
            VR_NOM_TABLA VARCHAR (100) CHARACTER SET NONE,
            VR_NOM_CAMPO VARCHAR (100) CHARACTER SET NONE,
            VR_CANTIDAD INTEGER
        )
        AS
        DECLARE VARIABLE V_NOMBRE_TABLA VARCHAR(100);
        DECLARE VARIABLE V_NOM_CAMPO   VARCHAR(100);
        BEGIN
            FOR 
                SELECT 
                    TRIM(RF.RDB$RELATION_NAME),
                    TRIM(RF.RDB$FIELD_NAME)
                FROM RDB$RELATION_FIELDS RF
                WHERE RF.RDB$SYSTEM_FLAG = 0 
                AND RF.RDB$VIEW_CONTEXT IS NULL
                AND RF.RDB$RELATION_NAME NOT LIKE '%$%'
                AND RF.RDB$FIELD_POSITION = 0
                INTO :V_NOMBRE_TABLA, :V_NOM_CAMPO
            DO
            BEGIN
                EXECUTE STATEMENT 
                    'SELECT COUNT(*) FROM ' || V_NOMBRE_TABLA ||
                    ' WHERE ' || V_NOM_CAMPO || ' IS NULL'
                INTO :VR_CANTIDAD;

                IF (VR_CANTIDAD > 0) THEN
                BEGIN
                    VR_NOM_TABLA = V_NOMBRE_TABLA;
                    VR_NOM_CAMPO = V_NOM_CAMPO;
                    SUSPEND;
                END
            END
        END^
        
        """

        try:
            conn = self._connect()
            cur = conn.cursor()
            for stmt in sql.split("^"):
                if stmt.strip():
                    cur.execute(stmt)
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            raise Exception(f"Error actualizando procedimiento BUSCAR_NULOS: {str(e)}")

    
    def get_null_results(self):
        """Ejecuta el SP BUSCAR_NULOS. Si no retorna filas, no hay nulos."""
        try:
            conn = self._connect()
            cur = conn.cursor()
            cur.execute("SELECT * FROM BUSCAR_NULOS")
            data = cur.fetchall()
            conn.close()
            return data

        except Exception as e:
            if "op_fetch_response" in str(e) or "op_code = 0" in str(e):
                return []  # No se encontraron nulos
            raise Exception(f"Error ejecutando BUSCAR_NULOS: {str(e)}")

        
    def delete_nulls(self, table: str, field: str) -> int:
        """Elimina registros NULL excepto la tabla TEM_CARGAINICIAL4505."""
        if table.upper() == "TEM_CARGAINICIAL4505":
            return 0

        try:
            conn = self._connect()
            cur = conn.cursor()
            sql = f"DELETE FROM {table} WHERE {field} IS NULL"
            cur.execute(sql)
            eliminados = cur.rowcount
            conn.commit()
            conn.close()
            return eliminados
        except Exception as e:
            raise Exception(f"Error eliminando nulos en {table}.{field}: {str(e)}")

    def clean_all_nulls(self):
        """
        Ejecuta BUSCAR_NULOS y elimina nulos según las reglas.
        Retorna: tabla, campo, encontrados, eliminados.
        """
        resultados = self.get_null_results()
        reporte = []

        for tabla, campo, cantidad in resultados:
            eliminados = 0

            if cantidad > 0:  # solo si hay nulos
                eliminados = self.delete_nulls(tabla, campo)

            reporte.append((tabla, campo, cantidad, eliminados))

        return reporte
