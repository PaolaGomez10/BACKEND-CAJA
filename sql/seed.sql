-- Banco Andino - Datos de prueba
-- PostgreSQL seed (passwords hasheadas con bcrypt)

-- ============================================
-- USUARIOS
-- ============================================
INSERT INTO usuarios (usuario, password_hash, nombre, rol) VALUES
('12345678', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Maria Quispe', 'cliente'),
('87654321', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Juan Perez', 'cliente'),
('A001', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Carlos Soto', 'asesor'),
('A002', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Rosa Garcia', 'asesor'),
('admin', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Comite Central', 'admin');

-- ============================================
-- CLIENTES
-- ============================================
INSERT INTO clientes (usuario_id, documento, telefono, direccion, email) VALUES
(1, '12345678', '999888777', 'Av. Principal 123, Lima', 'maria@email.com'),
(2, '87654321', '999111222', 'Jr. Las Flores 456, Lima', 'juan@email.com');

-- ============================================
-- ASESORES
-- ============================================
INSERT INTO asesores (usuario_id, codigo_empleado, telefono, zona) VALUES
(3, 'A001', '987654321', 'Lima Centro'),
(4, 'A002', '987654322', 'Lima Norte');

-- ============================================
-- CUENTAS DE AHORRO
-- ============================================
INSERT INTO cuentas_ahorro (cliente_id, numero_cuenta, saldo, moneda) VALUES
(1, '001-1234567890', 15000.00, 'PEN'),
(1, '001-0987654321', 500.00, 'USD'),
(2, '001-1122334455', 8500.00, 'PEN');

-- ============================================
-- MOVIMIENTOS
-- ============================================
INSERT INTO movimientos (cuenta_id, tipo, monto, descripcion, fecha) VALUES
(1, 'deposito', 5000.00, 'Deposito en ventanilla', CURRENT_TIMESTAMP - INTERVAL '30 days'),
(1, 'deposito', 10000.00, 'Transferencia recibida', CURRENT_TIMESTAMP - INTERVAL '15 days'),
(1, 'retiro', 2000.00, 'Retiro cajero automatico', CURRENT_TIMESTAMP - INTERVAL '7 days'),
(2, 'deposito', 500.00, 'Deposito inicial', CURRENT_TIMESTAMP - INTERVAL '60 days'),
(3, 'deposito', 8500.00, 'Deposito inicial', CURRENT_TIMESTAMP - INTERVAL '45 days'),
(3, 'retiro', 1200.00, 'Retiro ventanilla', CURRENT_TIMESTAMP - INTERVAL '10 days');
