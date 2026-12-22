# crear_usuario.py
import getpass
import bcrypt
from db import conectar_db, obtener_empresas

def registrar_usuario_interactivo():
    print("--- Registro de Nuevo Usuario (MaderApp) ---")

    empresas = obtener_empresas(solo_activas=False)
    if not empresas:
        print("Error: No se encontraron empresas registradas o no se pudo conectar a la base de datos.")
        return

    print("\nEmpresas disponibles:")
    empresas_por_id = {}
    for emp in empresas:
        estado = "Activa" if emp.get('activo', 1) == 1 else "Inactiva"
        cuit = emp.get('cuit') or '-'
        print(f"  [{emp['id']}] {emp['empresa']} (CUIT: {cuit}) - {estado}")
        empresas_por_id[emp['id']] = emp['empresa']

    try:
        idempresa = int(input("\nIngrese el ID de la empresa: ").strip())
        if idempresa not in empresas_por_id:
            print("Error: El ID de empresa ingresado no existe.")
            return
    except ValueError:
        print("Error: Debe ingresar un número entero válido para el ID de empresa.")
        return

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
            # Verificamos si el usuario ya existe en la empresa seleccionada
            cursor.execute(
                "SELECT id FROM users WHERE usuario = %s AND idempresa = %s",
                (usuario, idempresa),
            )
            if cursor.fetchone() is not None:
                print(f"Error: El usuario '{usuario}' ya está registrado en '{empresas_por_id[idempresa]}'.")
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
            query = (
                "INSERT INTO users (usuario, password, nivel, activo, idempresa) "
                "VALUES (%s, %s, %s, %s, %s)"
            )
            params = (usuario, password_encriptada.decode('utf-8'), nivel, activo, idempresa)
            
            cursor.execute(query, params)
            conexion.commit()
            print(
                f"¡Usuario '{usuario}' creado con éxito para '{empresas_por_id[idempresa]}' "
                f"(ID Empresa: {idempresa}, Nivel: {nivel}, Activo: {activo})!"
            )
            
    except Exception as e:
        print(f"Error al registrar el usuario: {e}")
        conexion.rollback()
    finally:
        conexion.close()

if __name__ == "__main__":
    registrar_usuario_interactivo()