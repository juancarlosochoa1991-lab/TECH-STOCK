-- =====================================================
-- TECH STOCK
-- Sistema inteligente de gestion de inventario
-- Universidad Tecnologica del Peru - UTP
-- Curso: Lenguajes de Programacion
-- Proyecto Final 2026
-- =====================================================

CREATE DATABASE IF NOT EXISTS tech_stock_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE tech_stock_db;

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
SET time_zone = "+00:00";

-- =====================================================
-- TABLA CATEGORIAS
-- =====================================================

CREATE TABLE `categorias` (
    `id_categoria` int(11) NOT NULL AUTO_INCREMENT,
    `nombre` varchar(100) NOT NULL,
    `descripcion` varchar(255) DEFAULT NULL,

    PRIMARY KEY (`id_categoria`),
    UNIQUE KEY `nombre` (`nombre`)

) ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4
COLLATE=utf8mb4_unicode_ci;

-- Datos iniciales de categorias

INSERT INTO `categorias`
(`id_categoria`, `nombre`, `descripcion`) VALUES

(1, 'Computadoras', 'Equipos de computo'),
(2, 'Perifericos', 'Accesorios informaticos'),
(3, 'Redes', 'Equipos de conectividad'),
(4, 'Almacenamiento', 'Dispositivos de almacenamiento'),
(5, 'Monitores', 'Pantallas y monitores');


-- =====================================================
-- TABLA USUARIOS
-- =====================================================

CREATE TABLE `usuarios` (
    `id_usuario` int(11) NOT NULL AUTO_INCREMENT,
    `nombre` varchar(100) NOT NULL,
    `usuario` varchar(50) NOT NULL,
    `clave` varchar(255) NOT NULL,
    `rol` enum('administrador','operador') DEFAULT 'operador',
    `estado` tinyint(1) DEFAULT 1,

    PRIMARY KEY (`id_usuario`),
    UNIQUE KEY `usuario` (`usuario`)

) ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4
COLLATE=utf8mb4_unicode_ci;

-- Por seguridad no se incluyen usuarios ni contrasenas.
-- Ejecutar crear_usuario.py para registrar al administrador.


-- =====================================================
-- TABLA EQUIPOS
-- =====================================================

CREATE TABLE `equipos` (
    `id_equipo` int(11) NOT NULL AUTO_INCREMENT,
    `codigo` varchar(30) NOT NULL,
    `nombre` varchar(150) NOT NULL,
    `marca` varchar(100) NOT NULL,
    `modelo` varchar(100) DEFAULT NULL,
    `id_categoria` int(11) NOT NULL,
    `precio` decimal(10,2) NOT NULL,
    `stock` int(11) NOT NULL DEFAULT 0,
    `stock_minimo` int(11) NOT NULL DEFAULT 5,
    `fecha_registro` timestamp NOT NULL DEFAULT current_timestamp(),
    `estado` tinyint(1) DEFAULT 1,

    PRIMARY KEY (`id_equipo`),
    UNIQUE KEY `codigo` (`codigo`),
    KEY `id_categoria` (`id_categoria`),

    CONSTRAINT `equipos_ibfk_1`
    FOREIGN KEY (`id_categoria`)
    REFERENCES `categorias` (`id_categoria`)

) ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4
COLLATE=utf8mb4_unicode_ci;


-- Datos iniciales de equipos

INSERT INTO `equipos`
(
    `id_equipo`,
    `codigo`,
    `nombre`,
    `marca`,
    `modelo`,
    `id_categoria`,
    `precio`,
    `stock`,
    `stock_minimo`,
    `fecha_registro`,
    `estado`
)
VALUES

(1, 'EQ001', 'Laptop Lenovo', 'Lenovo',
'IdeaPad 3', 1, 2500.00, 15, 5,
'2026-12-02 23:20:11', 1),

(2, 'EQ002', 'Laptop HP', 'HP',
'250 G9', 1, 2800.00, 3, 5,
'2026-12-02 23:20:11', 1),

(3, 'EQ003', 'Mouse inalambrico', 'Logitech',
'M185', 2, 65.00, 30, 10,
'2026-12-02 23:20:11', 1),

(4, 'EQ004', 'Teclado mecanico', 'Redragon',
'K552', 2, 180.00, 8, 5,
'2026-12-02 23:20:11', 1),

(5, 'EQ005', 'Router WiFi', 'TP-Link',
'Archer C6', 3, 220.00, 2, 5,
'2026-12-02 23:20:11', 1),

(6, 'EQ006', 'Switch de red', 'TP-Link',
'TL-SG108', 3, 150.00, 10, 3,
'2026-12-02 23:20:11', 1),

(7, 'EQ007', 'Disco SSD 1TB', 'Kingston',
'NV2', 4, 320.00, 0, 5,
'2026-12-02 23:20:11', 1),

(8, 'EQ008', 'Memoria USB 64GB', 'SanDisk',
'Ultra', 4, 45.00, 25, 10,
'2026-12-02 23:20:11', 1),

(9, 'EQ009', 'Monitor 24 pulgadas', 'Samsung',
'T350', 5, 650.00, 12, 5,
'2026-12-02 23:20:11', 1),

(10, 'EQ010', 'Monitor 27 pulgadas', 'LG',
'27MP400', 5, 850.00, 4, 5,
'2026-12-02 23:20:11', 1),

(11, 'EQ-011', 'Laptop Lenovo', 'lenovo',
'ThinkPad E14', 1, 3000.00, 10, 6,
'2026-12-02 23:54:44', 1);


-- =====================================================
-- TABLA MOVIMIENTOS
-- =====================================================

CREATE TABLE `movimientos` (
    `id_movimiento` int(11) NOT NULL AUTO_INCREMENT,
    `id_equipo` int(11) NOT NULL,
    `id_usuario` int(11) NOT NULL,
    `tipo` enum('entrada','salida') NOT NULL,
    `cantidad` int(11) NOT NULL,
    `observacion` varchar(255) DEFAULT NULL,
    `fecha` timestamp NOT NULL DEFAULT current_timestamp(),

    PRIMARY KEY (`id_movimiento`),
    KEY `id_equipo` (`id_equipo`),
    KEY `id_usuario` (`id_usuario`),

    CONSTRAINT `movimientos_ibfk_1`
    FOREIGN KEY (`id_equipo`)
    REFERENCES `equipos` (`id_equipo`),

    CONSTRAINT `movimientos_ibfk_2`
    FOREIGN KEY (`id_usuario`)
    REFERENCES `usuarios` (`id_usuario`)

) ENGINE=InnoDB
DEFAULT CHARSET=utf8mb4
COLLATE=utf8mb4_unicode_ci;


-- =====================================================
-- VERIFICACION DE LA BASE DE DATOS
-- =====================================================

SELECT 'Base de datos TECH STOCK creada correctamente'
AS mensaje;

SELECT COUNT(*) AS total_categorias FROM categorias;

SELECT COUNT(*) AS total_equipos FROM equipos;

SELECT COUNT(*) AS total_usuarios FROM usuarios;

SELECT COUNT(*) AS total_movimientos FROM movimientos;

-- =====================================================
-- FIN DEL SCRIPT SQL
-- =====================================================