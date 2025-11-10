from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from db.database import get_db
from schemas.libro import Libro, LibroCreate, LibroUpdate
from crud import crud_libros

router = APIRouter()

@router.post("/", response_model=Libro, status_code=status.HTTP_201_CREATED, summary="Agregar un nuevo libro")
def crear_libro(libro: LibroCreate, db: Session = Depends(get_db)):
    """
    Agrega un nuevo libro a la biblioteca.
    - **titulo**: Título del libro.
    - **autor**: Autor del libro.
    - **anio_publicacion**: Año de publicación.
    - **isbn**: Código ISBN único.
    """
    # Verificar si el ISBN ya existe
    db_libro = crud_libros.get_libro_by_isbn(db, isbn=libro.isbn)
    if db_libro:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un libro con este ISBN ya existe."
        )
    return crud_libros.create_libro(db=db, libro=libro)


@router.get("/", response_model=List[Libro], summary="Listar libros")
def listar_libros(
    autor: str | None = None, 
    anio: int | None = None, 
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """
    Lista todos los libros con paginación.
    - Se puede filtrar opcionalmente por **autor** y/o **año de publicación**.
    """
    libros = crud_libros.get_libros(db, autor=autor, anio=anio, skip=skip, limit=limit)
    return libros


@router.get("/buscar/", response_model=List[Libro], summary="Buscar libros por título o autor")
def buscar_libros_endpoint(
    query: str, 
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """
    Busca libros que coincidan (parcialmente, sin importar mayúsculas)
    con el término de búsqueda en el **título** o el **autor**.
    """
    libros = crud_libros.buscar_libros(db, query_str=query, skip=skip, limit=limit)
    if not libros:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontraron libros que coincidan con la búsqueda."
        )
    return libros


@router.get("/{libro_id}", response_model=Libro, summary="Obtener un libro por ID")
def obtener_libro(libro_id: int, db: Session = Depends(get_db)):
    """
    Obtiene los detalles de un libro específico usando su ID.
    """
    db_libro = crud_libros.get_libro(db, libro_id=libro_id)
    if db_libro is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Libro no encontrado."
        )
    return db_libro


@router.put("/{libro_id}", response_model=Libro, summary="Actualizar un libro")
def actualizar_libro(libro_id: int, libro: LibroUpdate, db: Session = Depends(get_db)):
    """
    Actualiza la información de un libro existente usando su ID.
    Solo se actualizan los campos proporcionados en el request.
    """
    db_libro = crud_libros.get_libro(db, libro_id=libro_id)
    if db_libro is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Libro no encontrado."
        )
    
    # Verificar si el nuevo ISBN ya existe en otro libro
    if libro.isbn:
        libro_isbn_existente = crud_libros.get_libro_by_isbn(db, isbn=libro.isbn)
        if libro_isbn_existente and libro_isbn_existente.id != libro_id:
             raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El nuevo ISBN ya está en uso por otro libro."
            )

    return crud_libros.update_libro(db=db, db_libro=db_libro, libro_update=libro)


@router.delete("/{libro_id}", response_model=Libro, summary="Eliminar un libro")
def eliminar_libro(libro_id: int, db: Session = Depends(get_db)):
    """
    Elimina un libro de la base de datos usando su ID.
    """
    db_libro = crud_libros.get_libro(db, libro_id=libro_id)
    if db_libro is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Libro no encontrado."
        )
    return crud_libros.delete_libro(db=db, db_libro=db_libro)