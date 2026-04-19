# Proyecto-geoespacial
# Sistema de Registro de Puntos de Interés Geoespacial

## Descripción
Aplicación web que permite registrar, consultar y visualizar puntos de interés geográfico en un mapa interactivo.

El sistema utiliza una arquitectura basada en contenedores con Docker, integrando una base de datos geoespacial, un servidor de aplicaciones y un proxy web.

---

## Tecnologías utilizadas

- Backend: FastAPI (Python)
- Base de datos: PostgreSQL + PostGIS
- Proxy: Nginx
- Mapas: Leaflet.js + OpenStreetMap
- Contenedores: Docker + Docker Compose

---

## Estructura del proyecto
proyecto-geoespacial/
│
├── docker-compose.yml
├── .env
├── db/
│ └── init.sql
├── app/
│ ├── main.py
│ ├── Dockerfile
│ └── requirements.txt
└── nginx/
└── nginx.conf


---

## Requisitos

- Ubuntu
- Docker
- Docker Compose

---
