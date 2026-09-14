# importar_sql.py
from db import conectar_db

def importar():
    conexion = conectar_db()
    if not conexion:
        print("No se pudo conectar a la base de datos.")
        return

    archivo_sql = "aserradero.sql"  # Cambia esto si tu archivo se llama diferente
    
    try:
        with open(archivo_sql, "r", encoding="utf-8") as f:
            sql_script = f.read()

        with conexion.cursor() as cursor:
            # Ejecutamos las consultas separadas por punto y coma
            for sentencia in sql_script.split(';'):
                if sentencia.strip():
                    cursor.execute(sentencia)
            conexion.commit()
            print("¡Base de datos importada con éxito desde el archivo .sql!")
            
    except Exception as e:
        print(f"Error al importar el archivo SQL: {e}")
    finally:
        conexion.close()

if __name__ == "__main__":
    importar()