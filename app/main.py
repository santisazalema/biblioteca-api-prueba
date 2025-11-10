from fastapi import FastAPI
from db.database import engine, Base
from api.v1.endpoints import libros
import time
import logging

# --- Configuración de Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Creación de Tablas ---
# En un entorno de producción real, usarías Alembic para migraciones.
# Para esta prueba, creamos las tablas al iniciar si no existen.
def create_tables():
    max_retries = 5
    retries = 0
    while retries < max_retries:
        try:
            logger.info("Intentando conectar a la base de datos...")
            Base.metadata.create_all(bind=engine)
            logger.info("Tablas creadas exitosamente (o ya existían).")
            break # Salir del bucle si la conexión es exitosa
        except Exception as e:
            logger.warning(f"Error al conectar a la DB: {e}. Reintentando en 5s...")
            retries += 1
            time.sleep(5)
    
    if retries == max_retries:
        logger.error("No se pudo conectar a la base de datos después de varios intentos.")
        # Opcional: salir de la aplicación si la DB es crítica
        # exit(1)


# --- Evento de Inicio (Startup) ---
# @app.on_event("startup") # Descomentar si no usas Docker Compose
def on_startup():
    # Este reintento es útil si la API se inicia antes que la DB en Docker Compose
    create_tables()

# Llamamos a la función directamente para esta prueba
# (En Docker, es mejor que el 'depends_on' maneje esto)
on_startup() 

# --- Creación de la App FastAPI ---
app = FastAPI(
    title="API de la Biblioteca",
    description="Una API REST para gestionar libros usando FastAPI, PostgreSQL y SQLAlchemy.",
    version="1.0.0"
)

# --- Inclusión de Rutas ---
# Incluimos el router de libros con un prefijo
app.include_router(
    libros.router,
    prefix="/api/v1/libros",
    tags=["Libros"]
)

# --- Ruta Raíz ---
@app.get("/")
def read_root():
    return {"mensaje": "Bienvenido a la API de la Biblioteca. Visita /docs para la documentación de Swagger."}