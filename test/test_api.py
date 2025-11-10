from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from models.libro import Libro # Asegúrate de que el modelo se importe si es necesario

# --- Pruebas del Endpoint de Libros ---

def test_crear_libro(client: TestClient):
    """Prueba la creación de un nuevo libro."""
    response = client.post(
        "/api/v1/libros/",
        json={
            "titulo": "Cien Años de Soledad",
            "autor": "Gabriel García Márquez",
            "anio_publicacion": 1967,
            "isbn": "978-0307350444"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["titulo"] == "Cien Años de Soledad"
    assert data["autor"] == "Gabriel García Márquez"
    assert "id" in data

def test_crear_libro_isbn_duplicado(client: TestClient):
    """Prueba que no se puede crear un libro con ISBN duplicado."""
    # Crear el primer libro (como en la prueba anterior)
    client.post(
        "/api/v1/libros/",
        json={
            "titulo": "El Quijote",
            "autor": "Miguel de Cervantes",
            "anio_publicacion": 1605,
            "isbn": "978-8420412146"
        }
    )
    # Intentar crear otro con el mismo ISBN
    response = client.post(
        "/api/v1/libros/",
        json={
            "titulo": "Otro Libro",
            "autor": "Otro Autor",
            "anio_publicacion": 2000,
            "isbn": "978-8420412146"
        }
    )
    assert response.status_code == 400
    assert "ISBN ya existe" in response.json()["detail"]


def test_obtener_libro(client: TestClient):
    """Prueba obtener un libro por su ID."""
    # Primero crear un libro
    post_response = client.post(
        "/api/v1/libros/",
        json={
            "titulo": "1984",
            "autor": "George Orwell",
            "anio_publicacion": 1949,
            "isbn": "978-0451524935"
        }
    )
    libro_id = post_response.json()["id"]

    # Probar obtenerlo
    get_response = client.get(f"/api/v1/libros/{libro_id}")
    assert get_response.status_code == 200
    data = get_response.json()
    assert data["id"] == libro_id
    assert data["titulo"] == "1984"

def test_obtener_libro_no_encontrado(client: TestClient):
    """Prueba obtener un ID que no existe."""
    response = client.get("/api/v1/libros/9999")
    assert response.status_code == 404
    assert "Libro no encontrado" in response.json()["detail"]

def test_listar_libros_y_filtrar(client: TestClient, db_session: Session):
    """Prueba listar todos los libros y luego filtrar por autor y año."""
    # Crear datos de prueba
    client.post("/api/v1/libros/", json={"titulo": "Libro A", "autor": "Autor 1", "anio_publicacion": 2020, "isbn": "111"})
    client.post("/api/v1/libros/", json={"titulo": "Libro B", "autor": "Autor 2", "anio_publicacion": 2021, "isbn": "222"})
    client.post("/api/v1/libros/", json={"titulo": "Libro C", "autor": "Autor 1", "anio_publicacion": 2021, "isbn": "333"})

    # 1. Listar todos
    response = client.get("/api/v1/libros/")
    assert response.status_code == 200
    assert len(response.json()) == 3

    # 2. Filtrar por autor
    response = client.get("/api/v1/libros/?autor=Autor 1")
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["titulo"] == "Libro A"

    # 3. Filtrar por año
    response = client.get("/api/v1/libros/?anio=2021")
    assert response.status_code == 200
    assert len(response.json()) == 2
    
    # 4. Filtrar por autor Y año
    response = client.get("/api/v1/libros/?autor=Autor 1&anio=2021")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["titulo"] == "Libro C"

def test_buscar_libros(client: TestClient):
    """Prueba el endpoint de búsqueda por título o autor."""
    client.post("/api/v1/libros/", json={"titulo": "El Gran Gatsby", "autor": "F. Scott Fitzgerald", "anio_publicacion": 1925, "isbn": "444"})
    client.post("/api/v1/libros/", json={"titulo": "Matar un Ruiseñor", "autor": "Harper Lee", "anio_publicacion": 1960, "isbn": "555"})

    # 1. Buscar por título
    response = client.get("/api/v1/libros/buscar/?query=Gatsby")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["titulo"] == "El Gran Gatsby"

    # 2. Buscar por autor (parcial)
    response = client.get("/api/v1/libros/buscar/?query=Harper")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["autor"] == "Harper Lee"
    
    # 3. Búsqueda sin resultados
    response = client.get("/api/v1/libros/buscar/?query=Inexistente")
    assert response.status_code == 404

def test_actualizar_libro(client: TestClient):
    """Prueba actualizar un libro existente."""
    # Crear libro
    post_response = client.post("/api/v1/libros/", json={"titulo": "Original", "autor": "Original", "anio_publicacion": 2000, "isbn": "666"})
    libro_id = post_response.json()["id"]

    # Actualizarlo
    response = client.put(
        f"/api/v1/libros/{libro_id}",
        json={"titulo": "Título Actualizado", "anio_publicacion": 2022}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["titulo"] == "Título Actualizado"
    assert data["autor"] == "Original" # No debe cambiar lo que no se envía
    assert data["anio_publicacion"] == 2022
    
def test_eliminar_libro(client: TestClient):
    """Prueba eliminar un libro."""
    # Crear libro
    post_response = client.post("/api/v1/libros/", json={"titulo": "A Borrar", "autor": "Temp", "anio_publicacion": 2000, "isbn": "777"})
    libro_id = post_response.json()["id"]

    # Eliminarlo
    delete_response = client.delete(f"/api/v1/libros/{libro_id}")
    assert delete_response.status_code == 200
    assert delete_response.json()["titulo"] == "A Borrar"

    # Verificar que ya no está
    get_response = client.get(f"/api/v1/libros/{libro_id}")
    assert get_response.status_code == 404