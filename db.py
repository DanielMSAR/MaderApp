# db.py
import pymysql
import bcrypt
import os

DB_CONFIG = {
    'host': os.environ.get('MYSQLHOST', 'localhost'),
    'user': os.environ.get('MYSQLUSER', 'root'),
    'password': os.environ.get('MYSQLPASSWORD', 'yawn348'),
    'database': os.environ.get('MYSQLDATABASE', 'aserradero'),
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

def autenticar_usuario(usuario, password_plana):
    """
    Valida usuario y contraseña contra todas las empresas activas donde exista el usuario.
    Retorna una lista de cuentas válidas (sin el hash de contraseña) con los datos
    de usuario y empresa.
    """
    if not usuario or not password_plana:
        return []

    conexion = conectar_db()
    if not conexion:
        return []

    try:
        with conexion.cursor() as cursor:
            sql = """
                SELECT u.id, u.usuario, u.password, u.nivel, u.activo, u.idempresa,
                       e.empresa AS empresa_nombre
                FROM users u
                INNER JOIN empresa e ON e.id = u.idempresa
                WHERE u.usuario = %s AND u.activo = 1 AND e.activo = 1
                ORDER BY e.empresa ASC
            """
            cursor.execute(sql, (usuario.strip(),))
            resultados = cursor.fetchall()

            cuentas_validas = []
            for row in resultados:
                hashed_password = row['password'].encode('utf-8')
                if bcrypt.checkpw(password_plana.encode('utf-8'), hashed_password):
                    cuentas_validas.append({
                        'id': row['id'],
                        'usuario': row['usuario'],
                        'nivel': row['nivel'],
                        'activo': row['activo'],
                        'idempresa': row['idempresa'],
                        'empresa_nombre': row['empresa_nombre'],
                    })
            return cuentas_validas
    except Exception as e:
        print(f"Error en consulta de login: {e}")
        return []
    finally:
        conexion.close()

def verificar_usuario(usuario, password_plana, idempresa=None):
    cuentas = autenticar_usuario(usuario, password_plana)
    if idempresa is not None:
        for cuenta in cuentas:
            if cuenta['idempresa'] == idempresa:
                return cuenta
        return None
    return cuentas[0] if len(cuentas) == 1 else None

def obtener_empresas(solo_activas=True):
    conexion = conectar_db()
    if not conexion:
        return []

    try:
        with conexion.cursor() as cursor:
            if solo_activas:
                cursor.execute(
                    "SELECT id, empresa, cuit, activo FROM empresa WHERE activo = 1 ORDER BY empresa ASC"
                )
            else:
                cursor.execute(
                    "SELECT id, empresa, cuit, activo FROM empresa ORDER BY id ASC"
                )
            return cursor.fetchall()
    except Exception as e:
        print(f"Error al obtener empresas: {e}")
        return []
    finally:
        conexion.close()