# API REST de Biblioteca con FastAPI

API REST para gestionar una colección de libros, desarrollada con **FastAPI**, **PostgreSQL** (SQLAlchemy) y contenerizada con **Docker**.

## Características
- Operaciones CRUD completas para libros.
- Paginación (`skip` y `limit`), filtrado por autor/año y búsqueda parcial por título o autor.
- Documentación interactiva automática con **Swagger UI** y **ReDoc**.
- Suite de pruebas unitarias y de integración con **Pytest** (aisladas en SQLite en memoria).
- Contenerización con **Docker** y **Docker Compose**.

## Prerrequisitos
- Docker (v20.0+) y Docker Compose (v2.0+)
- Git

## Instalación y Ejecución (Docker)

1. Clonar el repositorio:
   `git clone [https://github.com/santisazalema/biblioteca-api-prueba.git](https://github.com/santisazalema/biblioteca-api-prueba.git)`
   `cd biblioteca-api-prueba`

2. Configurar variables de entorno:
   `cp .env.example .env`

3. Construir y levantar los contenedores:
   `docker-compose up --build -d`

4. Acceder a la API:
   - API Principal: http://localhost:8000/
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Ejecución de Pruebas

Con los contenedores activos, ejecuta:
`docker-compose exec api python -m pytest -v`

Para detener y limpiar los contenedores:
`docker-compose down`
