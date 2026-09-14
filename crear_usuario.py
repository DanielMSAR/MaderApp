# crear_usuario.py
import getpass
import bcrypt
from db import conectar_db

def registrar_usuario_interactivo():
    print("--- Registro de Nuevo Usuario (MaderApp) ---")
    usuario = input("Ingrese el nombre de usuario: ").strip()
    
    if not usuario:
        print("El nombre de usuario no puede estar vacío.")
        return

    conexion = conectar_db()
    if not conexion:
        print("Error: No se pudo conectar a la base de datos.")
        return
    
    try:
        with conexion.cursor() as cursor:
            # Verificamos si el usuario ya existe en la base de datos
            cursor.execute("SELECT usuario FROM users WHERE usuario = %s", (usuario,))
            if cursor.fetchone() is not None:
                print(f"Error: El usuario '{usuario}' ya se encuentra registrado.")
                return

        # Solicitamos la contraseña de manera oculta
        password_plana = getpass.getpass("Ingrese la contraseña: ")
        password_confirmacion = getpass.getpass("Confirme la contraseña: ")
        
        if password_plana != password_confirmacion:
            print("Error: Las contraseñas no coinciden.")
            return
        
        if not password_plana:
            print("Error: La contraseña no puede estar vacía.")
            return

        # Solicitamos y validamos el nivel
        try:
            nivel = int(input("Ingrese el nivel (1, 2 o 3): ").strip())
            if nivel not in [1, 2, 3]:
                print("Error: El nivel debe ser 1, 2 o 3.")
                return
        except ValueError:
            print("Error: Debe ingresar un número entero válido para el nivel.")
            return

        # Solicitamos y validamos el estado activo
        try:
            activo = int(input("¿Activo? (1 para activo, 0 para inactivo): ").strip())
            if activo not in [0, 1]:
                print("Error: El campo activo debe ser 1 o 0.")
                return
        except ValueError:
            print("Error: Debe ingresar un número entero válido (1 o 0) para activo.")
            return

        # Generamos el hash seguro con bcrypt
        sal = bcrypt.gensalt()
        password_encriptada = bcrypt.hashpw(password_plana.encode('utf-8'), sal)
        
        with conexion.cursor() as cursor:
            query = "INSERT INTO users (usuario, password, nivel, activo) VALUES (%s, %s, %s, %s)"
            params = (usuario, password_encriptada.decode('utf-8'), nivel, activo)
            
            cursor.execute(query, params)
            conexion.commit()
            print(f"¡Usuario '{usuario}' (Nivel: {nivel}, Activo: {activo}) creado con éxito!")
            
    except Exception as e:
        print(f"Error al registrar el usuario: {e}")
        conexion.rollback()
    finally:
        conexion.close()

if __name__ == "__main__":
    registrar_usuario_interactivo()