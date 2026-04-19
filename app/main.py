from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from sqlalchemy import create_engine, text
from pydantic import BaseModel
import os

app = FastAPI()

DB_URL = f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@db:5432/{os.getenv('POSTGRES_DB')}"
engine = create_engine(DB_URL)

class Punto(BaseModel):
    nombre: str
    descripcion: str
    categoria: str
    lat: float
    lon: float

@app.post("/api/puntos")
def crear_punto(punto: Punto):
    with engine.connect() as conn:
        conn.execute(text("""
            INSERT INTO puntos (nombre, descripcion, categoria, ubicacion)
            VALUES (
                :nombre,
                :descripcion,
                :categoria,
                ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography
            );
        """), punto.dict())
        conn.commit()
    return {"mensaje": "creado"}

@app.put("/api/puntos/{id}")
def editar_punto(id: int, punto: Punto):
    with engine.connect() as conn:
        conn.execute(text("""
            UPDATE puntos
            SET nombre=:nombre,
                descripcion=:descripcion,
                categoria=:categoria,
                ubicacion = ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography
            WHERE id=:id
        """), {**punto.dict(), "id": id})
        conn.commit()
    return {"mensaje": "actualizado"}

@app.delete("/api/puntos/{id}")
def eliminar_punto(id: int):
    with engine.connect() as conn:
        conn.execute(text("DELETE FROM puntos WHERE id=:id"), {"id": id})
        conn.commit()
    return {"mensaje": "eliminado"}

@app.get("/api/puntos")
def get_puntos():
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT id, nombre, descripcion, categoria,
                   ST_Y(ubicacion::geometry) as lat,
                   ST_X(ubicacion::geometry) as lon
            FROM puntos;
        """))
        return [dict(row._mapping) for row in result]

@app.get("/api/puntos/cercanos")
def puntos_cercanos(lat: float, lon: float, radio: float):
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT id, nombre, descripcion, categoria,
                   ST_Y(ubicacion::geometry) as lat,
                   ST_X(ubicacion::geometry) as lon
            FROM puntos
            WHERE ST_DWithin(
                ubicacion,
                ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography,
                :radio
            );
        """), {"lat": lat, "lon": lon, "radio": radio})

        return [dict(row._mapping) for row in result]
@app.get("/", response_class=HTMLResponse)
def mapa():
    return """
    <html>
    <head>
        <title>Mapa</title>
        <link rel="stylesheet" href="https://unpkg.com/leaflet/dist/leaflet.css"/>
    </head>
    <body>
        <h2>Mapa de Puntos</h2>
        <div id="map" style="height: 500px;"></div>

        <script src="https://unpkg.com/leaflet/dist/leaflet.js"></script>
<script>
var map = L.map('map').setView([14.64, -90.51], 13);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);

let marcadores = [];
let circulo = null;

// Cargar puntos
function cargarPuntos(url) {
    fetch(url)
    .then(res => res.json())
    .then(data => {
        marcadores.forEach(m => map.removeLayer(m));
        marcadores = [];

        data.forEach(p => {
            let marker = L.marker([p.lat, p.lon]).addTo(map);
            marker.bindPopup(`<b>${p.nombre}</b>`);
            marcadores.push(marker);
        });
    });
}

// Inicial
cargarPuntos('/api/puntos');

// CLICK EN MAPA
map.on('click', function(e) {

    let radio = prompt("Ingrese radio en metros:");
    if (!radio) return;

    let nombre = prompt("Nombre del punto:");
    if (!nombre) return;

    let descripcion = prompt("Descripción:");
    if (!descripcion) return;

    let categoria = prompt("Categoría:");
    if (!categoria) return;

    // eliminar círculo anterior
    if (circulo) {
        map.removeLayer(circulo);
    }

    // dibujar círculo
    circulo = L.circle([e.latlng.lat, e.latlng.lng], {
        radius: radio,
        color: 'red',
        fillColor: '#f03',
        fillOpacity: 0.3
    }).addTo(map);

    // guardar punto
    fetch('/api/puntos', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            nombre: nombre,
            descripcion: descripcion,
            categoria: categoria,
            lat: e.latlng.lat,
            lon: e.latlng.lng
        })
    })
    .then(res => res.json())
    .then(() => {
        // cargar puntos cercanos
        let url = `/api/puntos/cercanos?lat=${e.latlng.lat}&lon=${e.latlng.lng}&radio=${radio}`;
        cargarPuntos(url);
    })
    .catch(err => {
        alert("Error al crear punto");
        console.error(err);
    });
});
</script>
    </body>
    </html>
    """
