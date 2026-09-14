# db.py
import pymysql
import bcrypt
import os

DB_CONFIG = {
    'host': os.environ.get('MYSQLHOST', 'mysql.railway.internal'),
    'user': os.environ.get('MYSQLUSER', 'root'),
    'password': os.environ.get('MYSQLPASSWORD', 'slMKEWLEYIvgMocXkpraamCOGMjMttNx'),
    'database': os.environ.get('MYSQLDATABASE', 'railway'),
    'port': int(os.environ.get('MYSQLPORT', 3306)),
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def conectar_db():
    try:
        conexion = pymysql.connect(**DB_CONFIG)
        return conexion
    except Exception as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None

def verificar_usuario(usuario, password_plana):
    conexion = conectar_db()
    if not conexion:
        return None
    
    try:
        with conexion.cursor() as cursor:
            # Buscamos al usuario y verificamos que esté activo (activo = 1)
            sql = "SELECT * FROM users WHERE usuario = %s AND activo = 1"
            cursor.execute(sql, (usuario,))
            resultado = cursor.fetchone()
            
            if resultado:
                hashed_password = resultado['password'].encode('utf-8')
                # Verificamos la contraseña con bcrypt
                if bcrypt.checkpw(password_plana.encode('utf-8'), hashed_password):
                    return resultado # Retorna el diccionario con los datos del usuario (nivel, etc.)
            return None
    except Exception as e:
        print(f"Error en consulta de login: {e}")
        return None
    finally:
        conexion.close()