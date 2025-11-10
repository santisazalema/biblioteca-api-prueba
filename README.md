# Prueba Técnica: API REST de Biblioteca con FastAPI

Esta es una API REST para gestionar una colección de libros, desarrollada como parte de la prueba técnica para Desarrollador Backend Python.

La aplicación utiliza FastAPI, PostgreSQL (con SQLAlchemy) y está contenerizada con Docker.

## Características

* **Crear, Leer, Actualizar y Eliminar (CRUD)** libros.
* **Listar** todos los libros con paginación.
* **Filtrar** la lista de libros por autor y/o año de publicación.
* **Buscar** libros por título o autor.
* **Documentación de API** automática con Swagger y ReDoc.
* **Pruebas unitarias** y de integración con Pytest.
* **Contenerización** completa con Docker y Docker Compose.

---

## 🚀 Cómo Empezar

### Prerrequisitos

* Docker (v20.0+)
* Docker Compose (v2.0+)
* Git (para clonar el repositorio)

### Instalación y Ejecución (Recomendado: Docker)

Este es el método preferido para ejecutar la aplicación, ya que gestiona tanto la API como la base de datos PostgreSQL automáticamente.

1.  **Clonar el repositorio:**
    ```bash
    git clone [URL_DE_TU_REPOSITORIO]
    cd biblioteca_api
    ```

2.  **Crear el archivo `.env`:**
    Crea un archivo llamado `.env` en la raíz del proyecto (`biblioteca_api/`) y añade las variables de entorno para la base de datos:
    ```ini
    DATABASE_URL=postgresql://postgres:mysecretpassword@db:5432/biblioteca_db
    ```

3.  **Construir y Ejecutar con Docker Compose:**
    Este comando construirá la imagen de la API y levantará los contenedores de la API y de la base de datos.
    ```bash
    docker-compose up --build -d
    ```

    * `-d` ejecuta los contenedores en segundo plano (detached).

### Acceso a la API

Una vez que los contenedores estén en funcionamiento:

* **API Principal:** [http://localhost:8000/](http://localhost:8000/)
* **Documentación Swagger (Interactiva):** [http://localhost:8000/docs](http://localhost:8000/docs)
* **Documentación ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

### Ejecución de Pruebas

Las pruebas están diseñadas para ejecutarse contra una base de datos de prueba en memoria (SQLite) para no interferir con la base de datos principal de PostgreSQL.

Puedes ejecutar las pruebas dentro del contenedor de la API para asegurar que el entorno es consistente.

1.  **Asegúrate de que los contenedores estén corriendo** (`docker-compose up -d`).
2.  **Ejecuta Pytest dentro del contenedor `api`:**
    ```bash
    docker-compose exec api pytest
    ```

---

## 🔌 Preguntas Adicionales (Opcionales)

#### 1. ¿Cómo manejarías la autenticación y autorización?

Implementaría **autenticación basada en tokens JWT (OAuth2)**.

* **Autenticación:** Crearía endpoints `/login` y `/register`. El login validaría al usuario contra la base de datos (con contraseñas hasheadas) y generaría un token JWT de acceso (y uno de refresco).
* **Autorización:** Protegería los endpoints (POST, PUT, DELETE) usando una **dependencia de FastAPI (`Depends(oauth2_scheme)`)**. Esta dependencia decodificaría el token JWT del *header* `Authorization` y verificaría su validez. Se podrían implementar "scopes" o roles (ej. `admin` vs. `user`) para permitir que solo los administradores puedan eliminar libros.

#### 2. ¿Qué estrategias utilizarías para escalar la aplicación?

* **Escalado Horizontal (API):** Dado que la API es *stateless* (sin estado), podemos ejecutar múltiples instancias del contenedor de la API detrás de un **balanceador de carga** (como Nginx o Traefik).
* **Escalado de Base de Datos:** Implementar **réplicas de lectura (Read Replicas)**. La instancia principal de PostgreSQL manejaría las escrituras (POST, PUT, DELETE), mientras que las réplicas manejarían las lecturas (GET), que suelen ser más frecuentes.
* **Caching:** Implementaría una capa de caché (como **Redis**) para las solicitudes GET más comunes (ej. la lista de libros o búsquedas populares). Esto reduciría drásticamente la carga en la base de datos.

#### 3. ¿Cómo implementarías la paginación?

La paginación ya está implementada en los endpoints `GET /` y `GET /buscar/` usando parámetros de consulta `skip` y `limit`.

* `GET /api/v1/libros?skip=0&limit=10` (Página 1)
* `GET /api/v1/libros?skip=10&limit=10` (Página 2)

En el backend, esto se traduce directamente a los métodos `.offset(skip).limit(limit)` de SQLAlchemy.

#### 4. ¿Cómo asegurarías la seguridad de la aplicación?

* **Inyección SQL:** **SQLAlchemy (el ORM) ya nos protege** de esto, ya que parametriza todas las consultas y nunca concatena strings de SQL.
* **Validación de Datos:** **Pydantic (Schemas)** es nuestra primera línea de defensa. Valida que los tipos de datos sean correctos (ej. `anio_publicacion` es un `int`) antes de que la lógica de negocio se ejecute.
* **Gestión de Secretos:** Usar el archivo `.env` (y **nunca** subirlo a GitHub) para almacenar la URL de la base de datos y futuros secretos de JWT.
* **XSS (Cross-Site Scripting):** Dado que es una API REST que solo devuelve JSON, el riesgo es bajo (el cliente/frontend es responsable de renderizar los datos de forma segura). FastAPI y Swagger UI manejan esto correctamente.
* **Dependencias:** Usar herramientas como `dependabot` (en GitHub) para escanear y alertar sobre vulnerabilidades en las librerías de `requirements.txt`.