# Mensajeros Urbanos

Aplicacion web desarrollada con Flask para una empresa de mensajeria urbana. Incluye:

- Pagina principal con logo, encabezado, mapa, servicios y costos.
- Login para acceso a panel interno.
- Formulario web para registrar solicitudes de servicio.
- Persistencia en SQLite.
- Datos iniciales de usuario y servicios.
- Visualizacion de solicitudes recibidas en el panel.

## Requisitos

- Python 3.10 o superior

## Instalacion

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Acceso inicial

- Usuario: `admin`
- Contrasena: `admin123`

## Base de datos

La base de datos SQLite se crea automaticamente en `database.db` al iniciar la aplicacion por primera vez.
