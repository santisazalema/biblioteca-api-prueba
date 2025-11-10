from sqlalchemy.orm import Session
from sqlalchemy import or_
from models.libro import Libro
from schemas.libro import LibroCreate, LibroUpdate
# --- OBTENER (GET) ---

def get_libro(db: Session, libro_id: int):
    """Obtiene un libro por su ID."""
    return db.query(Libro).filter(Libro.id == libro_id).first()

def get_libros(db: Session, autor: str | None = None, anio: int | None = None, skip: int = 0, limit: int = 100):
    """Obtiene una lista de libros, con filtros opcionales por autor y año."""
    query = db.query(Libro)
    
    if autor:
        query = query.filter(Libro.autor.ilike(f"%{autor}%"))
    if anio:
        query = query.filter(Libro.anio_publicacion == anio)
        
    return query.offset(skip).limit(limit).all()

def buscar_libros(db: Session, query_str: str, skip: int = 0, limit: int = 100):
    """Busca libros por título o autor que coincidan con la cadena de búsqueda."""
    query_str_like = f"%{query_str}%"
    return db.query(Libro).filter(
        or_(
            Libro.titulo.ilike(query_str_like),
            Libro.autor.ilike(query_str_like)
        )
    ).offset(skip).limit(limit).all()

def get_libro_by_isbn(db: Session, isbn: str):
    """Obtiene un libro por su ISBN (para evitar duplicados)."""
    return db.query(Libro).filter(Libro.isbn == isbn).first()

# --- CREAR (POST) ---

def create_libro(db: Session, libro: LibroCreate):
    """Crea un nuevo libro en la base de datos."""
    db_libro = Libro(**libro.model_dump()) # Pydantic v2+
    db.add(db_libro)
    db.commit()
    db.refresh(db_libro)
    return db_libro

# --- ACTUALIZAR (PUT/PATCH) ---

def update_libro(db: Session, db_libro: Libro, libro_update: LibroUpdate):
    """Actualiza un libro existente."""
    # Obtiene los datos del schema de Pydantic que fueron seteados (no nulos)
    update_data = libro_update.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(db_libro, key, value)
        
    db.commit()
    db.refresh(db_libro)
    return db_libro

# --- ELIMINAR (DELETE) ---

def delete_libro(db: Session, db_libro: Libro):
    """Elimina un libro de la base de datos."""
    db.delete(db_libro)
    db.commit()
    return db_libro