# migrar_materia_prima.py
"""
Crea la tabla 'materia_prima' de forma idempotente sobre la base configurada en db.py.
"""
from db import conectar_db, DB_CONFIG

SQL_CREAR_MATERIA_PRIMA = """
CREATE TABLE IF NOT EXISTS `materia_prima` (
  `id` INT(11) NOT NULL AUTO_INCREMENT,
  `idempresa` INT(11) NOT NULL DEFAULT 1,
  `codigo` VARCHAR(20) DEFAULT NULL,
  `detalle` VARCHAR(100) NOT NULL,
  `activo` TINYINT(1) NOT NULL DEFAULT 1,
  `USUALTA` INT(11) DEFAULT NULL,
  `FALTA` DATETIME DEFAULT NULL,
  `USUMODI` INT(11) DEFAULT NULL,
  `FMODI` DATETIME DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `idx_materia_prima_idempresa` (`idempresa`),
  UNIQUE KEY `uq_materia_prima_empresa_codigo` (`idempresa`, `codigo`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
"""


def migrar():
    conexion = conectar_db()
    if not conexion:
        print("Error: No se pudo conectar a la base de datos.")
        return

    print(f"Creando tabla 'materia_prima' en '{DB_CONFIG['database']}' ({DB_CONFIG['host']})...")
    try:
        with conexion.cursor() as cursor:
            cursor.execute(SQL_CREAR_MATERIA_PRIMA)
        conexion.commit()
        print("[OK] Tabla 'materia_prima' lista.")
    except Exception as e:
        conexion.rollback()
        print(f"Error al crear la tabla 'materia_prima': {e}")
    finally:
        conexion.close()


if __name__ == "__main__":
    migrar()
