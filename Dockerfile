# 1. Imagen base
FROM python:3.11-slim

# 2. Directorio de trabajo
WORKDIR /app

# 3. Copiar solo los archivos de dependencias
COPY requirements.txt .

# 4. Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copiar el código de tu aplicación
# Copia el *contenido* de 'app' (local) a '/app' (contenedor)
COPY ./app .

# 6. Copiar el código de tus pruebas
COPY ./test ./test

# 7. Exponer el puerto
EXPOSE 8000

# 8. El CMD ahora es simple, porque 'main.py' está en '/app'
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]