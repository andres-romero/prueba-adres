# Prueba Técnica ADRES

Aplicación web en Django con dos módulos:

1. **Caso 1 (CSV/TXT)**: carga un archivo plano separado por comas (sin encabezado), valida reglas de estructura y datos.  
   - Si el archivo es válido: guarda las filas en SQLite (`CsvRow`).  
   - Si hay errores: muestra tabla con fila, columna, dato y mensaje.

2. **Caso 2 (PDF)**: carga uno o varios PDFs, extrae el **CUFE** con regex y guarda en SQLite (`PdfInvoice`) junto con:  
   - nombre del archivo  
   - número de páginas  
   - CUFE  
   - peso del archivo (bytes)

En la vista de PDF se muestra el listado guardado en SQLite con **buscador y paginación**.

---

## Requisitos

- Python 3.11 o 3.12 (recomendado)
- pip

---

## Instalación

Clonar el repositorio:

```bash
git clone https://github.com/andres-romero/prueba-adres.git
cd prueba-adres
```

Crear y activar entorno virtual:

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```

Ejecutar migraciones (SQLite):

```bash
python manage.py makemigrations
python manage.py migrate
```

Iniciar servidor:

```bash
python manage.py runserver
```

Abrir en el navegador:

- http://127.0.0.1:8000/csv/
- http://127.0.0.1:8000/pdf/

---

## Caso 1 - Reglas de validación (archivo sin encabezado)

El archivo debe estar separado por comas y tener exactamente **5 columnas**:

1. Columna 1: solo números enteros con longitud **3 a 10** caracteres  
2. Columna 2: correo electrónico válido  
3. Columna 3: solo permite valores **CC** o **TI**  
4. Columna 4: número entero entre **500000 y 1500000**  
5. Columna 5: permite cualquier valor  

Resultados:
- Si hay errores: se muestra tabla con **fila, columna, dato y mensaje** y no se guarda nada en SQLite.
- Si es válido: se guarda en SQLite y se muestra mensaje de éxito.
- El archivo adjunto para la prueba llamado valido no pasaba todas las validaciones ya que 3 registros tenian valor menor a 500000 para hacer una validación que pasara correctamente se ajusto para que pasara todas las validaciones.

Tabla en SQLite: `CsvRow`

Campos:
- `source_file`
- `col1`
- `col2`
- `col3`
- `col4`
- `col5`
- `created_at`

---

## Caso 2 - Extracción CUFE (PDF)

Se extrae el CUFE usando la expresión regular:

```txt
(\b([0-9a-fA-F]\n*){95,100}\b)
```

El CUFE encontrado se normaliza eliminando espacios y saltos de línea internos.

Por cada PDF se almacena en SQLite:
- Nombre del archivo
- Número de páginas
- CUFE (si se encuentra)
- Peso del archivo en bytes

Tabla en SQLite: `PdfInvoice`

Campos:
- `file_name`
- `pages`
- `cufe`
- `file_size_bytes`
- `created_at`


---

## Notas

- La base de datos SQLite se crea en `db.sqlite3` después de ejecutar las migraciones.
