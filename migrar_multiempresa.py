# migrar_multiempresa.py
"""
Ejecuta de forma segura e idempotente la migración multi-empresa sobre la base
configurada en db.py (funciona tanto en MySQL 8+ como en MariaDB).
"""
from db import conectar_db, DB_CONFIG

TABLAS_MULTIEMPRESA = [
    'articulos',
    'categorias',
    'cat_prov',
    'choferes',
    'clientes',
    'condicionventa',
    'ctacte',
    'detalleentrada',
    'detallepago',
    'detalle_liquidaciones_cta',
    'detalle_ordenpago',
    'detalle_remito',
    'entradas',
    'liquidaciones_cta',
    'medios_de_pago',
    'ordenpago',
    'pagos',
    'parametros',
    'permisos',
    'proveedores',
    'remitos',
    'salidas',
    'tipos',
    'tipo_madera',
    'unidades',
    'users',
    'usuarios',
]


def tabla_existe(cursor, db_name, tabla):
    cursor.execute(
        """
        SELECT 1
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
        """,
        (db_name, tabla),
    )
    return cursor.fetchone() is not None


def columna_existe(cursor, db_name, tabla, columna):
    cursor.execute(
        """
        SELECT 1
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND COLUMN_NAME = %s
        """,
        (db_name, tabla, columna),
    )
    return cursor.fetchone() is not None


def indice_existe(cursor, db_name, tabla, indice):
    cursor.execute(
        """
        SELECT 1
        FROM information_schema.STATISTICS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s AND INDEX_NAME = %s
        """,
        (db_name, tabla, indice),
    )
    return cursor.fetchone() is not None


def migrar():
    conexion = conectar_db()
    if not conexion:
        print("Error: No se pudo conectar a la base de datos.")
        return

    db_name = DB_CONFIG['database']
    print(f"Iniciando migración multi-empresa en '{db_name}' ({DB_CONFIG['host']})...")

    try:
        with conexion.cursor() as cursor:
            # 1. Columna 'activo' en tabla 'empresa'
            if tabla_existe(cursor, db_name, 'empresa'):
                if not columna_existe(cursor, db_name, 'empresa', 'activo'):
                    cursor.execute(
                        "ALTER TABLE `empresa` ADD COLUMN `activo` TINYINT(1) NOT NULL DEFAULT 1"
                    )
                    print("[OK] Columna 'activo' agregada a 'empresa'.")
                else:
                    print("[SKIP] 'empresa.activo' ya existe.")
            else:
                print("[WARN] La tabla 'empresa' no existe en la base de datos.")

            # 2. Columna 'idempresa' e índice en cada tabla de negocio
            for tabla in TABLAS_MULTIEMPRESA:
                if not tabla_existe(cursor, db_name, tabla):
                    print(f"[WARN] Tabla '{tabla}' no encontrada, se omite.")
                    continue

                if not columna_existe(cursor, db_name, tabla, 'idempresa'):
                    cursor.execute(
                        f"ALTER TABLE `{tabla}` ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1"
                    )
                    print(f"[OK] Columna 'idempresa' agregada a '{tabla}'.")
                else:
                    print(f"[SKIP] '{tabla}.idempresa' ya existe.")

                nombre_idx = f"idx_{tabla}_idempresa"
                if not indice_existe(cursor, db_name, tabla, nombre_idx):
                    cursor.execute(
                        f"ALTER TABLE `{tabla}` ADD INDEX `{nombre_idx}` (`idempresa`)"
                    )
                    print(f"[OK] Índice '{nombre_idx}' creado en '{tabla}'.")

            # 3. Índice único (idempresa, usuario) en 'users'
            if tabla_existe(cursor, db_name, 'users'):
                if not indice_existe(cursor, db_name, 'users', 'uq_users_empresa_usuario'):
                    cursor.execute(
                        "ALTER TABLE `users` ADD UNIQUE KEY `uq_users_empresa_usuario` (`idempresa`, `usuario`)"
                    )
                    print("[OK] Clave única 'uq_users_empresa_usuario' creada en 'users'.")
                else:
                    print("[SKIP] 'uq_users_empresa_usuario' ya existe en 'users'.")

        conexion.commit()
        print("\n¡Migración multi-empresa finalizada con éxito!")
    except Exception as e:
        conexion.rollback()
        print(f"Error durante la migración: {e}")
    finally:
        conexion.close()


if __name__ == "__main__":
    migrar()
