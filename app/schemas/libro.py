from pydantic import BaseModel
from typing import Optional

# --- Esquema Base ---
# Campos comunes, sin ID (no sabemos el ID al crear)
class LibroBase(BaseModel):
    titulo: str
    autor: str
    anio_publicacion: int
    isbn: str

# --- Esquema para Crear ---
# Hereda de Base, usado en el endpoint POST (request)
class LibroCreate(LibroBase):
    pass

# --- Esquema para Actualizar ---
# Todos los campos son opcionales para el PUT/PATCH (request)
class LibroUpdate(BaseModel):
    titulo: Optional[str] = None
    autor: Optional[str] = None
    anio_publicacion: Optional[int] = None
    isbn: Optional[str] = None

# --- Esquema para Leer ---
# Usado para las respuestas de la API (response)
# Incluye el 'id' y le dice a Pydantic que está bien leer desde el ORM
class Libro(LibroBase):
    id: int

    class Config:
        from_attributes = True # Anteriormente 'orm_mode = True'