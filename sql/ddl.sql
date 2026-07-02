-- Banco Andino - Core Mobile
-- PostgreSQL DDL

CREATE DATABASE bd_core_mobile;

\c bd_core_mobile;

-- ============================================
-- USUARIOS Y ROLES
-- ============================================

CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    usuario VARCHAR(20) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    rol VARCHAR(20) NOT NULL CHECK (rol IN ('cliente', 'asesor', 'supervisor', 'admin')),
    intentos INTEGER DEFAULT 0,
    bloqueado_hasta TIMESTAMP
);

CREATE TABLE clientes (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER UNIQUE NOT NULL REFERENCES usuarios(id),
    documento VARCHAR(20) NOT NULL,
    telefono VARCHAR(15) NOT NULL,
    direccion VARCHAR(200) NOT NULL,
    email VARCHAR(100) NOT NULL
);

CREATE TABLE asesores (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER UNIQUE NOT NULL REFERENCES usuarios(id),
    codigo_empleado VARCHAR(20) NOT NULL,
    telefono VARCHAR(15) NOT NULL,
    zona VARCHAR(100) NOT NULL
);

-- ============================================
-- PRODUCTOS FINANCIEROS
-- ============================================

CREATE TABLE cuentas_ahorro (
    id SERIAL PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES usuarios(id),
    numero_cuenta VARCHAR(30) UNIQUE NOT NULL,
    saldo DECIMAL(12,2) DEFAULT 0,
    moneda VARCHAR(3) DEFAULT 'PEN'
);

CREATE TABLE movimientos (
    id SERIAL PRIMARY KEY,
    cuenta_id INTEGER NOT NULL REFERENCES cuentas_ahorro(id),
    tipo VARCHAR(30) NOT NULL,
    monto DECIMAL(12,2) NOT NULL,
    descripcion VARCHAR(200) NOT NULL,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- SOLICITUDES Y CREDITOS
-- ============================================

CREATE TABLE solicitudes_credito (
    id SERIAL PRIMARY KEY,
    expediente VARCHAR(30) UNIQUE NOT NULL,
    cliente_id INTEGER NOT NULL REFERENCES usuarios(id),
    monto DECIMAL(12,2) NOT NULL,
    plazo_meses INTEGER NOT NULL,
    destino VARCHAR(100) NOT NULL,
    estado VARCHAR(30) DEFAULT 'enviado',
    observacion TEXT DEFAULT '',
    latitud DECIMAL(10,7),
    longitud DECIMAL(10,7),
    ingreso DECIMAL(12,2),
    gasto DECIMAL(12,2),
    buro VARCHAR(20),
    monto_aprobado DECIMAL(12,2),
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE creditos (
    id SERIAL PRIMARY KEY,
    solicitud_id INTEGER UNIQUE NOT NULL REFERENCES solicitudes_credito(id),
    cliente_id INTEGER NOT NULL REFERENCES usuarios(id),
    monto DECIMAL(12,2) NOT NULL,
    tea DECIMAL(6,4) DEFAULT 0.4092,
    plazo_meses INTEGER NOT NULL,
    cuota DECIMAL(12,2) NOT NULL,
    saldo DECIMAL(12,2) NOT NULL
);

CREATE TABLE cronograma_pagos (
    id SERIAL PRIMARY KEY,
    credito_id INTEGER NOT NULL REFERENCES creditos(id),
    cuota_nro INTEGER NOT NULL,
    fecha_vencimiento DATE NOT NULL,
    monto_cuota DECIMAL(12,2) NOT NULL,
    capital DECIMAL(12,2) NOT NULL,
    interes DECIMAL(12,2) NOT NULL,
    saldo DECIMAL(12,2) NOT NULL
);

-- ============================================
-- DOCUMENTOS Y FIRMAS
-- ============================================

CREATE TABLE documentos_solicitud (
    id SERIAL PRIMARY KEY,
    solicitud_id INTEGER NOT NULL REFERENCES solicitudes_credito(id),
    nombre VARCHAR(100) NOT NULL,
    tipo VARCHAR(30) NOT NULL,
    archivo_base64 TEXT NOT NULL
);

CREATE TABLE firmas (
    id SERIAL PRIMARY KEY,
    solicitud_id INTEGER UNIQUE NOT NULL REFERENCES solicitudes_credito(id),
    firma_base64 TEXT NOT NULL
);

-- ============================================
-- SINCRONIZACION
-- ============================================

CREATE TABLE sync_outbox (
    id SERIAL PRIMARY KEY,
    entidad VARCHAR(50) NOT NULL,
    operacion VARCHAR(20) NOT NULL,
    payload TEXT NOT NULL,
    estado VARCHAR(20) DEFAULT 'pendiente',
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE sync_log (
    id SERIAL PRIMARY KEY,
    entidad VARCHAR(50) NOT NULL,
    operacion VARCHAR(20) NOT NULL,
    resultado VARCHAR(20) NOT NULL,
    detalle VARCHAR(200) NOT NULL,
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tablas espejo para sincronizacion con nucleo financiero
CREATE TABLE cr_clientes (LIKE clientes INCLUDING ALL);
CREATE TABLE cr_solicitudes (LIKE solicitudes_credito INCLUDING ALL);
CREATE TABLE cr_creditos (LIKE creditos INCLUDING ALL);
CREATE TABLE cr_cronogramas (LIKE cronograma_pagos INCLUDING ALL);
CREATE TABLE cr_movimientos (LIKE movimientos INCLUDING ALL);

-- ============================================
-- INDICES
-- ============================================

CREATE INDEX idx_solicitudes_cliente ON solicitudes_credito(cliente_id);
CREATE INDEX idx_solicitudes_estado ON solicitudes_credito(estado);
CREATE INDEX idx_creditos_cliente ON creditos(cliente_id);
CREATE INDEX idx_cronograma_credito ON cronograma_pagos(credito_id);
CREATE INDEX idx_movimientos_cuenta ON movimientos(cuenta_id);
CREATE INDEX idx_sync_outbox_estado ON sync_outbox(estado);
