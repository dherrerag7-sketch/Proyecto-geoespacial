CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE puntos (
    id SERIAL PRIMARY KEY,
    nombre TEXT,
    descripcion TEXT,
    categoria TEXT,
    ubicacion GEOGRAPHY(POINT, 4326)
);

INSERT INTO puntos (nombre, descripcion, categoria, ubicacion)
VALUES
('Parque Central', 'Centro de la ciudad', 'cultural', ST_GeogFromText('POINT(-90.5133 14.6407)')),
('Gasolinera Uno', 'Servicio 24h', 'servicio', ST_GeogFromText('POINT(-90.5150 14.6410)')),
('Museo Nacional', 'Historia del país', 'cultural', ST_GeogFromText('POINT(-90.5200 14.6420)')),
('Restaurante X', 'Comida típica', 'gastronomico', ST_GeogFromText('POINT(-90.5180 14.6390)')),
('Volcán Pacaya', 'Atracción natural', 'natural', ST_GeogFromText('POINT(-90.6010 14.3810)'));
