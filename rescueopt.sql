-- RescueOpt: esquema y datos de ejemplo
-- Tres tablas: el mapa (tramo), los camiones de bomberos y las emergencias.
-- Un camión atiende muchas emergencias a lo largo del día (1:N).

DROP TABLE IF EXISTS emergencia;
DROP TABLE IF EXISTS camion;
DROP TABLE IF EXISTS tramo;

-- Las aristas del grafo: calles entre barrios vecinos y los minutos que tarda un camión
CREATE TABLE tramo (
    origen  TEXT NOT NULL,
    destino TEXT NOT NULL,
    minutos INTEGER NOT NULL CHECK (minutos > 0),   -- Dijkstra lo necesita
    PRIMARY KEY (origen, destino)
);

CREATE TABLE camion (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre     TEXT NOT NULL,
    barrio     TEXT NOT NULL,                        -- barrio de su parque de bomberos
    disponible INTEGER NOT NULL DEFAULT 1 CHECK (disponible IN (0, 1))
);

CREATE TABLE emergencia (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo      TEXT NOT NULL,
    barrio    TEXT NOT NULL,
    camion_id INTEGER REFERENCES camion(id),         -- NULL mientras está pendiente
    minutos   INTEGER                                -- lo que tarda en llegar el camión
);

-- El mapa (datos inventados): 12 barrios de Madrid
INSERT INTO tramo VALUES
    ('Centro', 'Chamberí', 6),     ('Centro', 'Salamanca', 7),
    ('Centro', 'Retiro', 6),       ('Centro', 'Arganzuela', 5),
    ('Centro', 'Latina', 5),       ('Centro', 'Moncloa', 7),
    ('Chamberí', 'Moncloa', 5),    ('Chamberí', 'Tetuán', 5),
    ('Chamberí', 'Salamanca', 6),  ('Chamberí', 'Chamartín', 7),
    ('Salamanca', 'Chamartín', 6), ('Salamanca', 'Retiro', 4),
    ('Retiro', 'Arganzuela', 5),   ('Retiro', 'Vallecas', 8),
    ('Arganzuela', 'Usera', 5),    ('Arganzuela', 'Latina', 6),
    ('Latina', 'Carabanchel', 5),  ('Latina', 'Moncloa', 9),
    ('Carabanchel', 'Usera', 6),   ('Usera', 'Vallecas', 9),
    ('Tetuán', 'Chamartín', 5),    ('Tetuán', 'Moncloa', 8);

-- Cinco camiones, cada uno en el barrio de su parque
INSERT INTO camion (nombre, barrio) VALUES
    ('Bomba 1', 'Centro'),
    ('Bomba 2', 'Tetuán'),
    ('Bomba 3', 'Carabanchel'),
    ('Escala 1', 'Retiro'),
    ('Bomba 4', 'Vallecas');

-- Emergencias pendientes, en orden de llegada
INSERT INTO emergencia (tipo, barrio) VALUES
    ('Incendio de vivienda', 'Arganzuela'),
    ('Accidente de tráfico', 'Moncloa'),
    ('Incendio de contenedor', 'Chamberí'),
    ('Rescate en ascensor', 'Salamanca');
