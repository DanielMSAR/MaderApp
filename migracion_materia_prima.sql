-- ============================================================================
-- migracion_materia_prima.sql
-- Crea la tabla maestra de catálogo 'materia_prima' con soporte multiempresa
-- ============================================================================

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
