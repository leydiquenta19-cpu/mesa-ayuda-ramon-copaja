CREATE DATABASE IF NOT EXISTS mesa_ayuda_ramon_copaja
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE mesa_ayuda_ramon_copaja;

CREATE TABLE IF NOT EXISTS categorias (
  id INT AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(50) NOT NULL UNIQUE,
  descripcion VARCHAR(150) NOT NULL
);

CREATE TABLE IF NOT EXISTS tickets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  codigo VARCHAR(20) NOT NULL UNIQUE,
  titulo VARCHAR(120) NOT NULL,
  descripcion TEXT NOT NULL,
  categoria_id INT NOT NULL,
  prioridad ENUM('Baja', 'Media', 'Alta') NOT NULL DEFAULT 'Media',
  estado ENUM('Abierto', 'En proceso', 'Resuelto', 'Cerrado') NOT NULL DEFAULT 'Abierto',
  solicitante_alias VARCHAR(80) NOT NULL,
  area_ubicacion VARCHAR(80) NOT NULL,
  creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_ticket_categoria FOREIGN KEY (categoria_id) REFERENCES categorias(id)
);

CREATE TABLE IF NOT EXISTS ticket_historial (
  id INT AUTO_INCREMENT PRIMARY KEY,
  ticket_id INT NOT NULL,
  estado_anterior VARCHAR(30),
  estado_nuevo VARCHAR(30) NOT NULL,
  nota_seguimiento VARCHAR(255) NOT NULL,
  registrado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_historial_ticket FOREIGN KEY (ticket_id) REFERENCES tickets(id) ON DELETE CASCADE
);

INSERT IGNORE INTO categorias (id, nombre, descripcion) VALUES
(1, 'Hardware', 'Fallas en computadoras, proyectores, impresoras o periféricos'),
(2, 'Software', 'Errores en sistemas operativos, programas académicos u ofimática'),
(3, 'Red', 'Problemas de conectividad Wi-Fi, cableado o acceso a internet'),
(4, 'Cuenta', 'Restablecimiento de contraseñas y accesos institucionales');

INSERT IGNORE INTO tickets (id, codigo, titulo, descripcion, categoria_id, prioridad, estado, solicitante_alias, area_ubicacion) VALUES
(1, 'RC-0001', 'Falla ficticia del proyector', 'El equipo no enciende después de conectarlo.', 1, 'Media', 'Abierto', 'Usuario Prueba 01', 'Aula 102'),
(2, 'RC-0002', 'Sin acceso a red Wi-Fi en laboratorio', 'Los equipos muestran conexión limitada al iniciar sesión.', 3, 'Alta', 'En proceso', 'Usuario Prueba 02', 'Laboratorio Cómputo 1');

INSERT IGNORE INTO ticket_historial (ticket_id, estado_anterior, estado_nuevo, nota_seguimiento) VALUES
(1, NULL, 'Abierto', 'Ticket ficticio registrado inicialmente.'),
(2, NULL, 'Abierto', 'Incidencia reportada en laboratorio.'),
(2, 'Abierto', 'En proceso', 'Revisión de punto de acceso y cableado iniciada.');