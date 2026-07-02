-- Banco Andino - 30 Casos de prueba para originacion de creditos
-- Cada caso incluye datos del cliente y resultado esperado
-- PostgreSQL

-- ============================================
-- 30 CLIENTES DE PRUEBA
-- ============================================

-- Primero crear los usuarios
INSERT INTO usuarios (usuario, password_hash, nombre, rol) VALUES
('10000001', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Ana Torres', 'cliente'),
('10000002', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Pedro Ramirez', 'cliente'),
('10000003', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Lucia Fernandez', 'cliente'),
('10000004', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Miguel Angel', 'cliente'),
('10000005', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Carmen Flores', 'cliente'),
('10000006', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Jose Castillo', 'cliente'),
('10000007', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Rosa Mendoza', 'cliente'),
('10000008', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Luis Vargas', 'cliente'),
('10000009', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Elena Rojas', 'cliente'),
('10000010', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Carlos Silva', 'cliente'),
('10000011', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Diana Paredes', 'cliente'),
('10000012', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Oscar Delgado', 'cliente'),
('10000013', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Sofia Gutierrez', 'cliente'),
('10000014', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Diego Hurtado', 'cliente'),
('10000015', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Maria Luna', 'cliente'),
('10000016', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Andres Navarrete', 'cliente'),
('10000017', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Patricia Ormeño', 'cliente'),
('10000018', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Fernando Paz', 'cliente'),
('10000019', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Gabriela Quiroz', 'cliente'),
('10000020', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Hector Rios', 'cliente'),
('10000021', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Ines Salazar', 'cliente'),
('10000022', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Jorge Tapia', 'cliente'),
('10000023', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Karen Urbina', 'cliente'),
('10000024', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Leonardo Vega', 'cliente'),
('10000025', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Monica Yabar', 'cliente'),
('10000026', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Nelson Zambrano', 'cliente'),
('10000027', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Olga Acosta', 'cliente'),
('10000028', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Pablo Benavides', 'cliente'),
('10000029', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Raquel Chavez', 'cliente'),
('10000030', '$2b$12$LJ3m4ys3Lk0TSwHnbfOMiOXPm1Qlq5GzVqWfJkq9xHv5dCzKj7yOy', 'Samuel Diaz', 'cliente');

-- ============================================
-- INSERTAR CLIENTES CON DATOS DE NEGOCIO
-- ============================================
INSERT INTO clientes (usuario_id, documento, telefono, direccion, email) VALUES
(6, '10000001', '900000001', 'Av. Los Alamos 111, Lima', 'ana.torres@email.com'),
(7, '10000002', '900000002', 'Jr. Las Rosas 222, Lima', 'pedro.ramirez@email.com'),
(8, '10000003', '900000003', 'Calle Los Olivos 333, Lima', 'lucia.fernandez@email.com'),
(9, '10000004', '900000004', 'Av. Primavera 444, Lima', 'miguel.angel@email.com'),
(10, '10000005', '900000005', 'Jr. Los Claveles 555, Lima', 'carmen.flores@email.com'),
(11, '10000006', '900000006', 'Av. Industrial 666, Lima', 'jose.castillo@email.com'),
(12, '10000007', '900000007', 'Jr. Comercio 777, Lima', 'rosa.mendoza@email.com'),
(13, '10000008', '900000008', 'Av. La Marina 888, Lima', 'luis.vargas@email.com'),
(14, '10000009', '900000009', 'Calle Real 999, Lima', 'elena.rojas@email.com'),
(15, '10000010', '900000010', 'Av. Central 1010, Lima', 'carlos.silva@email.com'),
(16, '10000011', '900000011', 'Jr. Union 1111, Lima', 'diana.paredes@email.com'),
(17, '10000012', '900000012', 'Av. Los Pinos 1212, Lima', 'oscar.delgado@email.com'),
(18, '10000013', '900000013', 'Calle Los Sauces 1313, Lima', 'sofia.gutierrez@email.com'),
(19, '10000014', '900000014', 'Jr. Las Palmeras 1414, Lima', 'diego.hurtado@email.com'),
(20, '10000015', '900000015', 'Av. Los Jardines 1515, Lima', 'maria.luna@email.com'),
(21, '10000016', '900000016', 'Calle Bolognesi 1616, Lima', 'andres.navarrete@email.com'),
(22, '10000017', '900000017', 'Jr. Grau 1717, Lima', 'patricia.ormeno@email.com'),
(23, '10000018', '900000018', 'Av. San Martin 1818, Lima', 'fernando.paz@email.com'),
(24, '10000019', '900000019', 'Calle Union 1919, Lima', 'gabriela.quiroz@email.com'),
(25, '10000020', '900000020', 'Jr. Progreso 2020, Lima', 'hector.rios@email.com'),
(26, '10000021', '900000021', 'Av. Los Andres 2121, Lima', 'ines.salazar@email.com'),
(27, '10000022', '900000022', 'Calle Las Flores 2222, Lima', 'jorge.tapia@email.com'),
(28, '10000023', '900000023', 'Jr. Los Cerezos 2323, Lima', 'karen.urbina@email.com'),
(29, '10000024', '900000024', 'Av. El Sol 2424, Lima', 'leonardo.vega@email.com'),
(30, '10000025', '900000025', 'Calle La Luna 2525, Lima', 'monica.yabar@email.com'),
(31, '10000026', '900000026', 'Jr. Los Nogales 2626, Lima', 'nelson.zambrano@email.com'),
(32, '10000027', '900000027', 'Av. Los Tulipanes 2727, Lima', 'olga.acosta@email.com'),
(33, '10000028', '900000028', 'Calle Los Girasoles 2828, Lima', 'pablo.benavides@email.com'),
(34, '10000029', '900000029', 'Jr. Las Orquideas 2929, Lima', 'raquel.chavez@email.com'),
(35, '10000030', '900000030', 'Av. Los Cipreses 3030, Lima', 'samuel.diaz@email.com');

-- ============================================
-- SOLICITUDES DE CREDITO (CASOS DE PRUEBA)
-- ============================================
-- Los expedientes se generan automaticamente en el backend
-- Aqui insertamos solicitudes con datos variados para pruebas

INSERT INTO solicitudes_credito (expediente, cliente_id, monto, plazo_meses, destino, estado, ingreso, gasto, buro, latitud, longitud) VALUES
('DEMO-20260630-00001', 6, 5000, 12, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00002', 7, 10000, 18, 'Compra de mercaderia', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00003', 8, 15000, 24, 'Renovacion de local', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00004', 9, 3000, 6, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00005', 10, 25000, 36, 'Compra de equipo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00006', 11, 8000, 12, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00007', 12, 12000, 18, 'Ampliacion de negocio', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00008', 13, 20000, 24, 'Compra de vehiculo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00009', 14, 7000, 12, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00010', 15, 50000, 36, 'Maquinaria industrial', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00011', 16, 4000, 6, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00012', 17, 18000, 24, 'Remodelacion', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00013', 18, 6000, 12, 'Compra de insumos', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00014', 19, 30000, 36, 'Camion reparto', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00015', 20, 9000, 12, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00016', 21, 15000, 18, 'Apertura sucursal', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00017', 22, 3500, 6, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00018', 23, 22000, 24, 'Equipo computo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00019', 24, 11000, 18, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00020', 25, 45000, 36, 'Local comercial', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00021', 26, 5500, 12, 'Compra de materiales', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00022', 27, 28000, 24, 'Refrigeracion', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00023', 28, 7500, 12, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00024', 29, 35000, 36, 'Furgon reparto', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00025', 30, 4500, 6, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00026', 31, 16000, 18, 'Equipamiento', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00027', 32, 8500, 12, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00028', 33, 40000, 36, 'Local propio', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00029', 34, 6500, 12, 'Capital de trabajo', 'enviado', NULL, NULL, NULL, NULL, NULL),
('DEMO-20260630-00030', 35, 100000, 36, 'Inversion mayor', 'enviado', NULL, NULL, NULL, NULL, NULL);
