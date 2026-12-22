-- ============================================================================
-- migracion_multiempresa.sql
-- Migración a arquitectura multi-tenant (multi-empresa) para MaderApp
-- ============================================================================
-- Tablas GLOBALES (compartidas, SIN columna idempresa):
--   - empresa (tabla maestra de empresas; se agrega columna 'activo')
--   - provincias
--   - localidades
--   - departamentos_afip
--   - iva
--   - versiones
--
-- Tablas POR EMPRESA (27 tablas, reciben idempresa INT NOT NULL DEFAULT 1 + índice):
--   Todos los registros existentes quedan asignados automáticamente a idempresa = 1.
--
-- Recomendación:
--   Para ejecutar de forma segura e idempotente (tanto en MySQL como MariaDB),
--   ejecute: python migrar_multiempresa.py
-- ============================================================================

-- 1. Asegurar columna 'activo' en la tabla maestra 'empresa'
ALTER TABLE `empresa`
    ADD COLUMN `activo` TINYINT(1) NOT NULL DEFAULT 1;

-- 2. Agregar columna 'idempresa' e índice a todas las tablas operativas y de negocio
ALTER TABLE `articulos`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_articulos_idempresa` (`idempresa`);

ALTER TABLE `categorias`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_categorias_idempresa` (`idempresa`);

ALTER TABLE `cat_prov`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_cat_prov_idempresa` (`idempresa`);

ALTER TABLE `choferes`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_choferes_idempresa` (`idempresa`);

ALTER TABLE `clientes`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_clientes_idempresa` (`idempresa`);

ALTER TABLE `condicionventa`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_condicionventa_idempresa` (`idempresa`);

ALTER TABLE `ctacte`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_ctacte_idempresa` (`idempresa`);

ALTER TABLE `detalleentrada`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_detalleentrada_idempresa` (`idempresa`);

ALTER TABLE `detallepago`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_detallepago_idempresa` (`idempresa`);

ALTER TABLE `detalle_liquidaciones_cta`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_detalle_liquidaciones_cta_idempresa` (`idempresa`);

ALTER TABLE `detalle_ordenpago`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_detalle_ordenpago_idempresa` (`idempresa`);

ALTER TABLE `detalle_remito`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_detalle_remito_idempresa` (`idempresa`);

ALTER TABLE `entradas`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_entradas_idempresa` (`idempresa`);

ALTER TABLE `liquidaciones_cta`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_liquidaciones_cta_idempresa` (`idempresa`);

ALTER TABLE `medios_de_pago`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_medios_de_pago_idempresa` (`idempresa`);

ALTER TABLE `ordenpago`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_ordenpago_idempresa` (`idempresa`);

ALTER TABLE `pagos`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_pagos_idempresa` (`idempresa`);

ALTER TABLE `parametros`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_parametros_idempresa` (`idempresa`);

ALTER TABLE `permisos`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_permisos_idempresa` (`idempresa`);

ALTER TABLE `proveedores`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_proveedores_idempresa` (`idempresa`);

ALTER TABLE `remitos`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_remitos_idempresa` (`idempresa`);

ALTER TABLE `salidas`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_salidas_idempresa` (`idempresa`);

ALTER TABLE `tipos`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_tipos_idempresa` (`idempresa`);

ALTER TABLE `tipo_madera`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_tipo_madera_idempresa` (`idempresa`);

ALTER TABLE `unidades`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_unidades_idempresa` (`idempresa`);

ALTER TABLE `users`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_users_idempresa` (`idempresa`),
    ADD UNIQUE KEY `uq_users_empresa_usuario` (`idempresa`, `usuario`);

ALTER TABLE `usuarios`
    ADD COLUMN `idempresa` INT(11) NOT NULL DEFAULT 1,
    ADD INDEX `idx_usuarios_idempresa` (`idempresa`);
