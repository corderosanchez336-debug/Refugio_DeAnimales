USE refugio_db;

CREATE TABLE IF NOT EXISTS usuarios_app (
    usuario_id      INT AUTO_INCREMENT PRIMARY KEY,
    nombre_usuario  VARCHAR(30) NOT NULL UNIQUE,
    contrasena_hash VARCHAR(255) NOT NULL,
    rol             VARCHAR(10) NOT NULL DEFAULT 'usuario',
    creado_en       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_rol_usuario CHECK (rol IN ('usuario'))
);

CREATE USER IF NOT EXISTS 'app_usuario'@'%' IDENTIFIED BY 'usuario1234';

GRANT SELECT ON refugio_db.mascotas              TO 'app_usuario'@'%';
GRANT SELECT ON refugio_db.adoptantes            TO 'app_usuario'@'%';
GRANT SELECT ON refugio_db.historial_medico      TO 'app_usuario'@'%';
GRANT SELECT ON refugio_db.solicitudes_adopcion  TO 'app_usuario'@'%';

GRANT INSERT ON refugio_db.solicitudes_adopcion  TO 'app_usuario'@'%';
GRANT UPDATE (estado_adopcion) ON refugio_db.mascotas TO 'app_usuario'@'%';

GRANT SELECT, INSERT ON refugio_db.usuarios_app  TO 'app_usuario'@'%';

FLUSH PRIVILEGES;

-- Aqui es lo de la Cita

CREATE TABLE IF NOT EXISTS citas (
    cita_id     INT AUTO_INCREMENT PRIMARY KEY,
    solicitante VARCHAR(50) NOT NULL,          
    mascota_id  INT NOT NULL,
    fecha_hora  DATETIME NOT NULL,
    motivo      VARCHAR(200) NULL,
    estado      VARCHAR(10) NOT NULL DEFAULT 'PENDIENTE',
    creada_en   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_estado_cita CHECK (estado IN ('PENDIENTE','CONFIRMADA','CANCELADA')),
    CONSTRAINT fk_cita_mascota FOREIGN KEY (mascota_id) REFERENCES mascotas(mascota_id),
    INDEX idx_cita_solicitante (solicitante),
    INDEX idx_cita_mascota_fecha (mascota_id, fecha_hora)
);

GRANT SELECT, INSERT ON refugio_db.citas TO 'app_usuario'@'%';
GRANT UPDATE (estado) ON refugio_db.citas TO 'app_usuario'@'%';

FLUSH PRIVILEGES;
