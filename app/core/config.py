# Usamos Pydantic-Settings para cargar variables de entorno
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # La URL de la base de datos se cargará desde el archivo .env
    DATABASE_URL: str

    class Config:
        env_file = ".env"

settings = Settings()