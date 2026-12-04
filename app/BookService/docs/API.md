# BookService API Documentation

## 1. Información general

BookService es un microservicio de Nootra encargado de administrar libros, notas y archivos adjuntos de los usuarios.

Permite crear, consultar, actualizar, eliminar, archivar, marcar como favoritos y publicar recursos. También proporciona funcionalidades de paginación, filtros, almacenamiento de archivos y consulta de recursos públicos.

### Información de la API

| Propiedad | Valor |
|---|---|
| Servicio | BookService |
| Versión | 1.1.0 |
| Framework | FastAPI |
| Base de datos | PostgreSQL |
| Caché | Redis |
| Autenticación | JWT Bearer |
| Formato de intercambio | JSON |
| Documentación interactiva | `/docs` |
| Documentación alternativa | `/redoc` |

### Prefijo de rutas

Las rutas se registran directamente en la aplicación, sin un prefijo global adicional.

Por lo tanto, los endpoints se encuentran organizados en los siguientes grupos:

- `/books`
- `/notes`
- `/attachments`

La URL base depende del entorno en el que se encuentre desplegado el servicio.

---

## 2. Autenticación y seguridad

Los endpoints de BookService requieren un token de acceso JWT válido, excepto que se indique expresamente lo contrario.

La autenticación se realiza mediante la dependencia `get_current_user`, que obtiene el identificador UUID del usuario autenticado a partir del token.

### Encabezado de autenticación

```http
Authorization: Bearer <ACCESS_TOKEN>
```

### Ejemplo

```http
GET /books
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

### Validación del token

El servicio valida los siguientes elementos del JWT:

- Firma del token.
- Algoritmo de firma configurado.
- Emisor (`issuer`).
- Audiencia (`audience`).
- Vigencia del token.

Los valores de configuración se obtienen de los parámetros definidos para el servicio.

Si el token es inválido o ha expirado, la autenticación no se completa y la solicitud es rechazada.

### Protección de datos

BookService utiliza cifrado simétrico Fernet para proteger información sensible almacenada en la base de datos.

Los campos cifrados son:

**Libros:**
- `title`
- `description`
- `content`
- `category`
- `semester`
- `tags`

**Notas:**
- `title`
- `content`

Los datos se descifran antes de construir las respuestas de la API.

Los archivos adjuntos se almacenan físicamente en el directorio `storage/attachments`.

### Caché

Redis se utiliza para almacenar temporalmente información consultada individualmente.

Las claves utilizadas son:

```text
book:{book_id}:{user_id}
note:{note_id}:{user_id}
attachment:{attachment_id}:{user_id}
```

Cuando se actualiza, elimina o modifica el estado de un recurso, el servicio invalida su entrada correspondiente en caché.

Si Redis presenta errores, el servicio registra el incidente y continúa utilizando la base de datos cuando es posible.

---

# 3. API de libros (Books)

Este módulo administra los libros de cada usuario. Cada libro puede contener información descriptiva, contenido, categoría, semestre, etiquetas y configuraciones de visibilidad.

Los libros pueden encontrarse activos, archivados, marcados como favoritos o publicados.

## 3.1 Crear un libro

**Endpoint**

```http
POST /books
```

**Descripción**

Crea un nuevo libro asociado al usuario autenticado. La información se almacena en PostgreSQL y los campos sensibles se cifran antes de confirmar la transacción.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Request Body

```json
{
    "parent_id": null,
    "title": "Matemáticas",
    "description": "Apuntes de matemáticas",
    "content": "Contenido inicial del libro",
    "color": "#3498db",
    "icon": "calculator",
    "category": "Ciencias",
    "semester": "Sexto semestre",
    "tags": "matematicas, algebra, calculo",
    "is_public": false,
    "is_archived": false,
    "is_favorite": false
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `parent_id` | UUID / null | No | Identificador del libro padre, si corresponde. |
| `title` | string | Sí | Título del libro. |
| `description` | string / null | No | Descripción del libro. |
| `content` | string / null | No | Contenido del libro. |
| `color` | string / null | No | Color asociado al libro. |
| `icon` | string / null | No | Icono asociado al libro. |
| `category` | string | Sí | Categoría del libro. |
| `semester` | string / null | No | Semestre académico. |
| `tags` | string / null | No | Etiquetas del libro. |
| `is_public` | boolean | No | Indica si el libro es público. Por defecto `false`. |
| `is_archived` | boolean | No | Indica si el libro está archivado. Por defecto `false`. |
| `is_favorite` | boolean | No | Indica si el libro es favorito. Por defecto `false`. |

### Respuesta exitosa

**Código:** `201 Created`

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "parent_id": null,
    "user_id": "123e4567-e89b-12d3-a456-426614174000",
    "title": "Matemáticas",
    "description": "Apuntes de matemáticas",
    "content": "Contenido inicial del libro",
    "color": "#3498db",
    "icon": "calculator",
    "category": "Ciencias",
    "semester": "Sexto semestre",
    "tags": "matematicas, algebra, calculo",
    "is_public": false,
    "is_archived": false,
    "is_favorite": false,
    "order_count": 0,
    "view_count": 0,
    "file_count": 0,
    "word_count": 0,
    "note_count": 0,
    "last_accessed_at": null,
    "created_at": "2026-11-29T12:00:00",
    "updated_at": "2026-11-29T12:00:00"
}
```

---

## 3.2 Obtener libros activos

**Endpoint**

```http
GET /books
```

**Descripción**

Obtiene los libros activos del usuario autenticado. Los libros archivados no se incluyen en este resultado.

La información se devuelve mediante paginación.

**Autenticación:** Requerida.

**Límite:** 50 solicitudes por minuto.

### Query Parameters

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| `page` | integer | No | `1` | Mínimo 1. |
| `page_size` | integer | No | `25` | Entre 1 y 100. |

### Ejemplo

```http
GET /books?page=1&page_size=25
```

### Respuesta exitosa

**Código:** `200 OK`

```json
{
    "books": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "parent_id": null,
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "title": "Matemáticas",
            "description": "Apuntes de matemáticas",
            "content": "Contenido del libro",
            "color": "#3498db",
            "icon": "calculator",
            "category": "Ciencias",
            "semester": "Sexto semestre",
            "tags": "algebra, calculo",
            "is_public": false,
            "is_archived": false,
            "is_favorite": false,
            "order_count": 0,
            "view_count": 0,
            "file_count": 0,
            "word_count": 0,
            "note_count": 0,
            "last_accessed_at": null,
            "created_at": "2026-11-29T12:00:00",
            "updated_at": "2026-11-29T12:00:00"
        }
    ],
    "page": 1,
    "page_size": 25,
    "total_items": 1,
    "total_pages": 1
}
```

---

## 3.3 Obtener libros archivados

**Endpoint**

```http
GET /books/archived
```

**Descripción**

Obtiene los libros archivados del usuario autenticado. Permite consultar los recursos que fueron retirados de la lista de libros activos.

La información se devuelve mediante paginación.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Query Parameters

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| `page` | integer | No | `1` | Mínimo 1. |
| `page_size` | integer | No | `25` | Entre 1 y 100. |

### Ejemplo

```http
GET /books/archived?page=1&page_size=25
```

### Respuesta exitosa

**Código:** `200 OK`

```json
{
    "books": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "parent_id": null,
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "title": "Historia",
            "description": "Apuntes de historia",
            "content": null,
            "color": "#e67e22",
            "icon": "book",
            "category": "Humanidades",
            "semester": "Quinto semestre",
            "tags": "historia",
            "is_public": false,
            "is_archived": true,
            "is_favorite": false,
            "order_count": 1,
            "view_count": 0,
            "file_count": 0,
            "word_count": 0,
            "note_count": 0,
            "last_accessed_at": null,
            "created_at": "2026-11-29T12:00:00",
            "updated_at": "2026-11-29T12:00:00"
        }
    ],
    "page": 1,
    "page_size": 25,
    "total_items": 1,
    "total_pages": 1
}
```

---

## 3.4 Obtener libros públicos

**Endpoint**

```http
GET /books/public_books
```

**Descripción**

Obtiene los libros que tienen habilitada la visibilidad pública.

Los resultados no se restringen al propietario del recurso, ya que la consulta se realiza sobre los libros publicados.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Query Parameters

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| `page` | integer | No | `1` | Mínimo 1. |
| `page_size` | integer | No | `25` | Entre 1 y 100. |

### Ejemplo

```http
GET /books/public_books?page=1&page_size=25
```

### Respuesta exitosa

**Código:** `200 OK`

```json
{
    "books": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "parent_id": null,
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "title": "Programación",
            "description": "Material público de programación",
            "content": "Introducción a Python",
            "color": "#2ecc71",
            "icon": "code",
            "category": "Informática",
            "semester": "Sexto semestre",
            "tags": "python, programacion",
            "is_public": true,
            "is_archived": false,
            "is_favorite": false,
            "order_count": 0,
            "view_count": 10,
            "file_count": 2,
            "word_count": 120,
            "note_count": 3,
            "last_accessed_at": null,
            "created_at": "2026-11-29T12:00:00",
            "updated_at": "2026-11-29T12:00:00"
        }
    ],
    "page": 1,
    "page_size": 25,
    "total_items": 1,
    "total_pages": 1
}
```

---

## 3.5 Obtener un libro por ID

**Endpoint**

```http
GET /books/{book_id}
```

**Descripción**

Obtiene la información de un libro específico perteneciente al usuario autenticado.

La consulta utiliza Redis como caché para reducir las consultas repetidas a PostgreSQL.

**Autenticación:** Requerida.

**Límite:** 50 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro. |

### Ejemplo

```http
GET /books/550e8400-e29b-41d4-a716-446655440000
```

### Respuesta exitosa

**Código:** `200 OK`

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "parent_id": null,
    "user_id": "123e4567-e89b-12d3-a456-426614174000",
    "title": "Matemáticas",
    "description": "Apuntes de matemáticas",
    "content": "Contenido del libro",
    "color": "#3498db",
    "icon": "calculator",
    "category": "Ciencias",
    "semester": "Sexto semestre",
    "tags": "algebra, calculo",
    "is_public": false,
    "is_archived": false,
    "is_favorite": false,
    "order_count": 0,
    "view_count": 0,
    "file_count": 0,
    "word_count": 0,
    "note_count": 0,
    "last_accessed_at": null,
    "created_at": "2026-11-29T12:00:00",
    "updated_at": "2026-11-29T12:00:00"
}
```

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el libro no existe o no pertenece al usuario autenticado.

---

## 3.6 Actualizar un libro

**Endpoint**

```http
PUT /books/{book_id}
```

**Descripción**

Actualiza la información de un libro existente.

Los campos enviados se modifican, mientras que los campos omitidos conservan su valor anterior. Los campos sensibles modificados se cifran antes de almacenarse.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro. |

### Request Body

```json
{
    "title": "Matemáticas avanzadas",
    "description": "Material actualizado",
    "category": "Ciencias exactas",
    "semester": "Séptimo semestre",
    "is_favorite": true
}
```

Todos los campos de `BookUpdate` son opcionales.

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `BookResponse` actualizado, con la misma estructura descrita en el endpoint de creación.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el libro no existe o no pertenece al usuario autenticado.

---

## 3.7 Eliminar un libro

**Endpoint**

```http
DELETE /books/{book_id}
```

**Descripción**

Elimina un libro perteneciente al usuario autenticado.

La eliminación se confirma en PostgreSQL y se invalida la entrada correspondiente en Redis.

**Autenticación:** Requerida.

**Límite:** 50 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro. |

### Ejemplo

```http
DELETE /books/550e8400-e29b-41d4-a716-446655440000
```

### Respuesta exitosa

**Código:** `200 OK`

```json
true
```

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el libro no existe o no pertenece al usuario autenticado.

---

## 3.8 Marcar o desmarcar un libro como favorito

**Endpoint**

```http
POST /books/favorite
```

**Descripción**

Alterna el estado de favorito de un libro.

Si el libro no está marcado como favorito, se activa esta condición. Si ya está marcado, se desactiva.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Request Body

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `id` | UUID | Sí | Identificador del libro. |

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `BookResponse` con el nuevo valor de `is_favorite`.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el libro no existe o no pertenece al usuario autenticado.

---

## 3.9 Archivar o desarchivar un libro

**Endpoint**

```http
POST /books/archive
```

**Descripción**

Alterna el estado de archivado de un libro.

Permite enviar un libro a la sección de archivados o devolverlo a la lista de libros activos.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Request Body

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `id` | UUID | Sí | Identificador del libro. |

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `BookResponse` con el nuevo valor de `is_archived`.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el libro no existe o no pertenece al usuario autenticado.

---

## 3.10 Publicar o retirar un libro

**Endpoint**

```http
POST /books/publish
```

**Descripción**

Alterna la visibilidad pública de un libro.

Cuando se habilita la publicación, el libro puede aparecer en las consultas de libros públicos. Cuando se deshabilita, deja de estar disponible mediante dichas consultas.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Request Body

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `id` | UUID | Sí | Identificador del libro. |

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `BookResponse` con el nuevo valor de `is_public`.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el libro no existe o no pertenece al usuario autenticado.

---

# 4. API de notas (Notes)

Este módulo permite administrar notas asociadas a los libros de los usuarios.

Las notas cuentan con título, contenido y opciones de visibilidad, archivado y favoritos.

Los campos `title` y `content` se almacenan cifrados mediante Fernet.

## 4.1 Crear una nota

**Endpoint**

```http
POST /notes
```

**Descripción**

Crea una nota asociada a un libro.

El libro y la nota quedan relacionados mediante sus identificadores. La información sensible se cifra antes de guardarse en la base de datos.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Request Body

```json
{
    "book_id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Introducción al álgebra",
    "content": "Conceptos fundamentales del álgebra.",
    "is_public": false,
    "is_archived": false,
    "is_favorite": false
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro asociado. |
| `title` | string | Sí | Título de la nota. |
| `content` | string / null | No | Contenido de la nota. |
| `is_public` | boolean | No | Indica si la nota es pública. Por defecto `false`. |
| `is_archived` | boolean | No | Indica si la nota está archivada. Por defecto `false`. |
| `is_favorite` | boolean | No | Indica si la nota es favorita. Por defecto `false`. |

### Respuesta exitosa

**Código:** `201 Created`

```json
{
    "id": "660e8400-e29b-41d4-a716-446655440000",
    "book_id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "123e4567-e89b-12d3-a456-426614174000",
    "title": "Introducción al álgebra",
    "content": "Conceptos fundamentales del álgebra.",
    "is_public": false,
    "is_archived": false,
    "is_favorite": false,
    "view_count": 0,
    "word_count": 4,
    "created_at": "2026-11-29T12:00:00",
    "updated_at": "2026-11-29T12:00:00"
}
```

---

## 4.2 Obtener notas públicas de un libro

**Endpoint**

```http
GET /notes/public_notes
```

**Descripción**

Obtiene las notas que tienen habilitada la visibilidad pública dentro de un libro específico.

Los resultados se devuelven mediante paginación y no se restringen al propietario del recurso.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Query Parameters

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| `book_id` | UUID | Sí | - | Identificador del libro. |
| `page` | integer | No | `1` | Mínimo 1. |
| `page_size` | integer | No | `25` | Entre 1 y 100. |

### Ejemplo

```http
GET /notes/public_notes?book_id=550e8400-e29b-41d4-a716-446655440000&page=1&page_size=25
```

### Respuesta exitosa

**Código:** `200 OK`

```json
{
    "notes": [
        {
            "id": "660e8400-e29b-41d4-a716-446655440000",
            "book_id": "550e8400-e29b-41d4-a716-446655440000",
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "title": "Introducción al álgebra",
            "content": "Conceptos fundamentales del álgebra.",
            "is_public": true,
            "is_archived": false,
            "is_favorite": false,
            "view_count": 5,
            "word_count": 4,
            "created_at": "2026-11-29T12:00:00",
            "updated_at": "2026-11-29T12:00:00"
        }
    ],
    "page": 1,
    "page_size": 25,
    "total_items": 1,
    "total_pages": 1
}
```

---

## 4.3 Obtener notas activas de un libro

**Endpoint**

```http
GET /notes/{book_id}
```

**Descripción**

Obtiene las notas activas pertenecientes a un libro del usuario autenticado.

Las notas archivadas se excluyen del resultado.

**Autenticación:** Requerida.

**Límite:** 50 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro. |

### Query Parameters

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| `page` | integer | No | `1` | Mínimo 1. |
| `page_size` | integer | No | `25` | Entre 1 y 100. |

### Ejemplo

```http
GET /notes/550e8400-e29b-41d4-a716-446655440000?page=1&page_size=25
```

### Respuesta exitosa

**Código:** `200 OK`

```json
{
    "notes": [
        {
            "id": "660e8400-e29b-41d4-a716-446655440000",
            "book_id": "550e8400-e29b-41d4-a716-446655440000",
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "title": "Introducción al álgebra",
            "content": "Conceptos fundamentales del álgebra.",
            "is_public": false,
            "is_archived": false,
            "is_favorite": false,
            "view_count": 0,
            "word_count": 4,
            "created_at": "2026-11-29T12:00:00",
            "updated_at": "2026-11-29T12:00:00"
        }
    ],
    "page": 1,
    "page_size": 25,
    "total_items": 1,
    "total_pages": 1
}
```

---

## 4.4 Obtener notas archivadas de un libro

**Endpoint**

```http
GET /notes/{book_id}/archived
```

**Descripción**

Obtiene las notas archivadas pertenecientes a un libro del usuario autenticado.

La información se devuelve mediante paginación.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro. |

### Query Parameters

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| `page` | integer | No | `1` | Mínimo 1. |
| `page_size` | integer | No | `25` | Entre 1 y 100. |

### Ejemplo

```http
GET /notes/550e8400-e29b-41d4-a716-446655440000/archived?page=1&page_size=25
```

### Respuesta exitosa

**Código:** `200 OK`

Devuelve un objeto `NotesResponse` con las notas cuyo estado `is_archived` es `true`.

---

## 4.5 Obtener una nota por ID

**Endpoint**

```http
GET /notes/{book_id}/{note_id}
```

**Descripción**

Obtiene una nota específica perteneciente a un libro y al usuario autenticado.

La consulta utiliza Redis como caché para reducir consultas repetidas a PostgreSQL.

**Autenticación:** Requerida.

**Límite:** 50 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro. |
| `note_id` | UUID | Sí | Identificador de la nota. |

### Ejemplo

```http
GET /notes/550e8400-e29b-41d4-a716-446655440000/660e8400-e29b-41d4-a716-446655440000
```

### Respuesta exitosa

**Código:** `200 OK`

```json
{
    "id": "660e8400-e29b-41d4-a716-446655440000",
    "book_id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "123e4567-e89b-12d3-a456-426614174000",
    "title": "Introducción al álgebra",
    "content": "Conceptos fundamentales del álgebra.",
    "is_public": false,
    "is_archived": false,
    "is_favorite": false,
    "view_count": 0,
    "word_count": 4,
    "created_at": "2026-11-29T12:00:00",
    "updated_at": "2026-11-29T12:00:00"
}
```

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando la nota no existe o no corresponde al libro y usuario indicados.

---

## 4.6 Actualizar una nota

**Endpoint**

```http
PUT /notes/{book_id}/{note_id}
```

**Descripción**

Actualiza la información de una nota existente.

Los campos enviados se modifican y los campos omitidos conservan su valor anterior. Los campos sensibles modificados se cifran antes de guardarse.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro. |
| `note_id` | UUID | Sí | Identificador de la nota. |

### Request Body

```json
{
    "book_id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Álgebra avanzada",
    "content": "Contenido actualizado de la nota.",
    "is_favorite": true
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro. |
| `title` | string / null | No | Nuevo título de la nota. |
| `content` | string / null | No | Nuevo contenido de la nota. |
| `is_public` | boolean / null | No | Estado de visibilidad pública. |
| `is_archived` | boolean / null | No | Estado de archivado. |
| `is_favorite` | boolean / null | No | Estado de favorito. |

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `NoteResponse` actualizado.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando la nota no existe o no corresponde al libro y usuario indicados.

---

## 4.7 Eliminar una nota

**Endpoint**

```http
DELETE /notes/{book_id}/{note_id}
```

**Descripción**

Elimina una nota perteneciente al libro y usuario autenticados.

La eliminación se confirma en PostgreSQL y se invalida la entrada correspondiente en Redis.

**Autenticación:** Requerida.

**Límite:** 50 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `book_id` | UUID | Sí | Identificador del libro. |
| `note_id` | UUID | Sí | Identificador de la nota. |

### Ejemplo

```http
DELETE /notes/550e8400-e29b-41d4-a716-446655440000/660e8400-e29b-41d4-a716-446655440000
```

### Respuesta exitosa

**Código:** `200 OK`

```json
true
```

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando la nota no existe o no corresponde al libro y usuario indicados.

---

## 4.8 Marcar o desmarcar una nota como favorita

**Endpoint**

```http
POST /notes/favorite
```

**Descripción**

Alterna el estado de favorito de una nota.

Si la nota no está marcada como favorita, se activa esta condición. Si ya está marcada, se desactiva.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Request Body

```json
{
    "id": "660e8400-e29b-41d4-a716-446655440000",
    "book_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `id` | UUID | Sí | Identificador de la nota. |
| `book_id` | UUID | Sí | Identificador del libro. |

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `NoteResponse` con el nuevo valor de `is_favorite`.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando la nota no existe o no corresponde al libro y usuario indicados.

---

## 4.9 Archivar o desarchivar una nota

**Endpoint**

```http
POST /notes/archive
```

**Descripción**

Alterna el estado de archivado de una nota.

Permite enviar una nota a la sección de archivados o devolverla a la lista de notas activas.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Request Body

```json
{
    "id": "660e8400-e29b-41d4-a716-446655440000",
    "book_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `id` | UUID | Sí | Identificador de la nota. |
| `book_id` | UUID | Sí | Identificador del libro. |

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `NoteResponse` con el nuevo valor de `is_archived`.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando la nota no existe o no corresponde al libro y usuario indicados.

---

## 4.10 Publicar o retirar una nota

**Endpoint**

```http
POST /notes/publish
```

**Descripción**

Alterna la visibilidad pública de una nota.

Cuando se habilita la publicación, la nota puede aparecer en las consultas de notas públicas de su libro.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Request Body

```json
{
    "id": "660e8400-e29b-41d4-a716-446655440000",
    "book_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `id` | UUID | Sí | Identificador de la nota. |
| `book_id` | UUID | Sí | Identificador del libro. |

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `NoteResponse` con el nuevo valor de `is_public`.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando la nota no existe o no corresponde al libro y usuario indicados.

---

# 5. API de archivos adjuntos (Attachments)

Este módulo permite cargar, consultar, actualizar y eliminar archivos asociados a los libros de los usuarios.

También permite establecer su visibilidad pública, marcarlos como favoritos y consultar archivos públicos.

Los archivos se almacenan físicamente en el servidor y su información descriptiva se registra en PostgreSQL.

## 5.1 Subir un archivo adjunto

**Endpoint**

```http
POST /attachments
```

**Descripción**

Carga un archivo y lo asocia a un libro existente del usuario autenticado.

El servicio verifica que el libro pertenezca al usuario, valida el nombre y extensión del archivo, comprueba su tamaño y almacena el archivo en el directorio `storage/attachments`.

El nombre físico se genera mediante un UUID para evitar conflictos entre archivos.

**Autenticación:** Requerida.

**Límite:** 10 solicitudes por minuto.

### Content-Type

```http
Content-Type: multipart/form-data
```

### Form Data

| Campo | Tipo | Obligatorio | Valor predeterminado | Descripción |
|---|---|---|---|---|
| `book_id` | UUID | Sí | - | Identificador del libro asociado. |
| `is_public` | boolean | No | `false` | Define si el archivo será público. |
| `file` | file | Sí | - | Archivo que se desea cargar. |

### Extensiones permitidas

| Categoría | Extensiones |
|---|---|
| Documentos | `.pdf`, `.doc`, `.docx`, `.txt`, `.ppt`, `.pptx`, `.xls`, `.xlsx`, `.csv` |
| Imágenes | `.png`, `.jpg`, `.jpeg`, `.webp`, `.gif` |
| Videos | `.mp4`, `.webm`, `.mov` |
| Otros | `.zip` |

### Restricciones

- El tamaño máximo permitido es de 50 MB.
- No se permiten archivos vacíos.
- El archivo debe tener un nombre válido.
- La extensión debe encontrarse dentro de la lista permitida.
- El libro asociado debe existir y pertenecer al usuario autenticado.

### Ejemplo en Postman

Seleccionar `Body` → `form-data`:

| Key | Type | Value |
|---|---|---|
| `book_id` | Text | UUID del libro |
| `is_public` | Text | false |
| `file` | File | Seleccionar archivo |

### Respuesta exitosa

**Código:** `201 Created`

```json
{
    "id": "770e8400-e29b-41d4-a716-446655440000",
    "book_id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "123e4567-e89b-12d3-a456-426614174000",
    "filename": "f3b7a1c9d2e4.pdf",
    "original_filename": "documento.pdf",
    "file_type": "document",
    "file_size_bytes": 204800,
    "mime_type": "application/pdf",
    "is_public": false,
    "is_favorite": false,
    "view_count": 0,
    "download_count": 0,
    "last_accessed_at": null,
    "created_at": "2026-11-29T12:00:00",
    "updated_at": "2026-11-29T12:00:00"
}
```

### Respuestas de error

**Código:** `400 Bad Request`

Puede ocurrir cuando:

- El libro no existe o el usuario no tiene acceso.
- El archivo no tiene nombre.
- La extensión no está permitida.
- El archivo está vacío.
- El archivo supera el límite de 50 MB.

---

## 5.2 Obtener archivos públicos

**Endpoint**

```http
GET /attachments/public
```

**Descripción**

Obtiene los archivos adjuntos que tienen habilitada la visibilidad pública.

Permite filtrar por categoría de archivo, tipo MIME y nombre del archivo.

Los resultados se devuelven mediante paginación.

**Autenticación:** Requerida.

**Límite:** 30 solicitudes por minuto.

### Query Parameters

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| `page` | integer | No | `1` | Mínimo 1. |
| `page_size` | integer | No | `20` | Entre 1 y 100. |
| `file_type` | string | No | `null` | Categoría del archivo. |
| `mime_type` | string | No | `null` | Tipo MIME del archivo. |
| `search` | string | No | `null` | Entre 1 y 255 caracteres. |

### Ejemplo

```http
GET /attachments/public?page=1&page_size=20&file_type=document
```

También es posible buscar por nombre:

```http
GET /attachments/public?search=apuntes
```

### Respuesta exitosa

**Código:** `200 OK`

```json
{
    "items": [
        {
            "id": "770e8400-e29b-41d4-a716-446655440000",
            "book_id": "550e8400-e29b-41d4-a716-446655440000",
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "filename": "f3b7a1c9d2e4.pdf",
            "original_filename": "documento.pdf",
            "file_type": "document",
            "file_size_bytes": 204800,
            "mime_type": "application/pdf",
            "is_public": true,
            "is_favorite": false,
            "view_count": 0,
            "download_count": 0,
            "last_accessed_at": null,
            "created_at": "2026-11-29T12:00:00",
            "updated_at": "2026-11-29T12:00:00"
        }
    ],
    "total": 1,
    "page": 1,
    "page_size": 20,
    "pages": 1
}
```

---

## 5.3 Obtener archivos del usuario

**Endpoint**

```http
GET /attachments
```

**Descripción**

Obtiene los archivos adjuntos pertenecientes al usuario autenticado.

Permite filtrar los resultados por libro, categoría, tipo MIME, visibilidad pública, favoritos y nombre del archivo.

Los resultados se devuelven mediante paginación.

**Autenticación:** Requerida.

**Límite:** 30 solicitudes por minuto.

### Query Parameters

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Descripción |
|---|---|---|---|---|
| `page` | integer | No | `1` | Página solicitada. |
| `page_size` | integer | No | `20` | Cantidad de elementos por página. |
| `book_id` | UUID | No | `null` | Filtra por libro. |
| `file_type` | string | No | `null` | Filtra por categoría de archivo. |
| `mime_type` | string | No | `null` | Filtra por tipo MIME. |
| `is_public` | boolean | No | `null` | Filtra por visibilidad pública. |
| `is_favorite` | boolean | No | `null` | Filtra por estado de favorito. |
| `search` | string | No | `null` | Busca por nombre original del archivo. |

### Restricciones

- `page` debe ser mayor o igual a 1.
- `page_size` debe encontrarse entre 1 y 100.
- `search` debe contener entre 1 y 255 caracteres cuando se proporciona.

### Ejemplo

```http
GET /attachments?page=1&page_size=20&file_type=image&is_favorite=true
```

### Respuesta exitosa

**Código:** `200 OK`

Devuelve un objeto `AttachmentListResponse`, con la siguiente estructura:

```json
{
    "items": [
        {
            "id": "770e8400-e29b-41d4-a716-446655440000",
            "book_id": "550e8400-e29b-41d4-a716-446655440000",
            "user_id": "123e4567-e89b-12d3-a456-426614174000",
            "filename": "f3b7a1c9d2e4.png",
            "original_filename": "diagrama.png",
            "file_type": "image",
            "file_size_bytes": 102400,
            "mime_type": "image/png",
            "is_public": false,
            "is_favorite": true,
            "view_count": 0,
            "download_count": 0,
            "last_accessed_at": null,
            "created_at": "2026-11-29T12:00:00",
            "updated_at": "2026-11-29T12:00:00"
        }
    ],
    "total": 1,
    "page": 1,
    "page_size": 20,
    "pages": 1
}
```

---

## 5.4 Obtener un archivo por ID

**Endpoint**

```http
GET /attachments/{attachment_id}
```

**Descripción**

Obtiene los metadatos de un archivo adjunto perteneciente al usuario autenticado.

La consulta utiliza Redis como caché para reducir consultas repetidas a PostgreSQL.

**Autenticación:** Requerida.

**Límite:** 50 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `attachment_id` | UUID | Sí | Identificador del archivo adjunto. |

### Ejemplo

```http
GET /attachments/770e8400-e29b-41d4-a716-446655440000
```

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `AttachmentResponse`.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el archivo no existe o no pertenece al usuario autenticado.

---

## 5.5 Actualizar los metadatos de un archivo

**Endpoint**

```http
PUT /attachments/{attachment_id}
```

**Descripción**

Actualiza los metadatos y la configuración de visibilidad de un archivo adjunto.

Permite modificar su nombre, nombre original, categoría de archivo y estados de publicación y favorito.

Los campos omitidos conservan su valor anterior.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `attachment_id` | UUID | Sí | Identificador del archivo adjunto. |

### Request Body

```json
{
    "filename": "documento_actualizado.pdf",
    "original_filename": "apuntes_actualizados.pdf",
    "file_type": "document",
    "is_public": true,
    "is_favorite": true
}
```

### Parámetros

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `filename` | string / null | No | Nombre almacenado del archivo. |
| `original_filename` | string / null | No | Nombre original del archivo. |
| `file_type` | string / null | No | Categoría del archivo. |
| `is_public` | boolean / null | No | Estado de visibilidad pública. |
| `is_favorite` | boolean / null | No | Estado de favorito. |

### Validaciones

- `filename`: entre 1 y 255 caracteres.
- `original_filename`: entre 1 y 255 caracteres.
- `file_type`: entre 1 y 100 caracteres.

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `AttachmentResponse` actualizado.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el archivo no existe o no pertenece al usuario autenticado.

---

## 5.6 Eliminar un archivo adjunto

**Endpoint**

```http
DELETE /attachments/{attachment_id}
```

**Descripción**

Elimina el registro del archivo adjunto de PostgreSQL y posteriormente intenta eliminar el archivo físico del almacenamiento local.

También invalida su entrada correspondiente en Redis.

Si no es posible eliminar el archivo físico, el registro de la base de datos permanece eliminado y el incidente se registra en los logs.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `attachment_id` | UUID | Sí | Identificador del archivo adjunto. |

### Ejemplo

```http
DELETE /attachments/770e8400-e29b-41d4-a716-446655440000
```

### Respuesta exitosa

**Código:** `200 OK`

```json
true
```

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el archivo no existe o no pertenece al usuario autenticado.

---

## 5.7 Marcar o desmarcar un archivo como favorito

**Endpoint**

```http
POST /attachments/{attachment_id}/favorite
```

**Descripción**

Alterna el estado de favorito de un archivo adjunto.

Si el archivo no está marcado como favorito, se activa esta condición. Si ya está marcado, se desactiva.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `attachment_id` | UUID | Sí | Identificador del archivo adjunto. |

### Ejemplo

```http
POST /attachments/770e8400-e29b-41d4-a716-446655440000/favorite
```

No requiere cuerpo de solicitud.

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `AttachmentResponse` con el nuevo valor de `is_favorite`.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el archivo no existe o no pertenece al usuario autenticado.

---

## 5.8 Publicar o retirar un archivo adjunto

**Endpoint**

```http
POST /attachments/{attachment_id}/public
```

**Descripción**

Alterna la visibilidad pública de un archivo adjunto.

Cuando se habilita la publicación, el archivo aparece en las consultas de archivos públicos. Cuando se deshabilita, deja de aparecer en dichas consultas.

**Autenticación:** Requerida.

**Límite:** 20 solicitudes por minuto.

### Path Parameters

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `attachment_id` | UUID | Sí | Identificador del archivo adjunto. |

### Ejemplo

```http
POST /attachments/770e8400-e29b-41d4-a716-446655440000/public
```

No requiere cuerpo de solicitud.

### Respuesta exitosa

**Código:** `200 OK`

Devuelve el objeto `AttachmentResponse` con el nuevo valor de `is_public`.

### Respuesta de error

**Código:** `404 Not Found`

Se devuelve cuando el archivo no existe o no pertenece al usuario autenticado.

---

# 6. Modelos de respuesta

Esta sección describe los modelos utilizados por los endpoints del servicio.

## 6.1 BookResponse

Representa la información de un libro.

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | UUID | Identificador del libro. |
| `parent_id` | UUID / null | Identificador del libro padre. |
| `user_id` | UUID | Propietario del libro. |
| `title` | string | Título. |
| `description` | string / null | Descripción. |
| `content` | string / null | Contenido. |
| `color` | string / null | Color asociado. |
| `icon` | string / null | Icono asociado. |
| `category` | string | Categoría. |
| `semester` | string / null | Semestre académico. |
| `tags` | string / null | Etiquetas. |
| `is_public` | boolean | Visibilidad pública. |
| `is_archived` | boolean | Estado de archivado. |
| `is_favorite` | boolean | Estado de favorito. |
| `order_count` | integer | Valor asociado al campo `order_index` del modelo. |
| `view_count` | integer | Cantidad de visualizaciones. |
| `file_count` | integer | Cantidad de archivos asociados. |
| `word_count` | integer | Cantidad de palabras. |
| `note_count` | integer | Cantidad de notas asociadas. |
| `last_accessed_at` | datetime / null | Último acceso. |
| `created_at` | datetime | Fecha de creación. |
| `updated_at` | datetime | Fecha de actualización. |

## 6.2 BooksResponse

Representa una colección paginada de libros.

| Campo | Tipo | Descripción |
|---|---|---|
| `books` | BookResponse[] | Lista de libros. |
| `page` | integer | Página actual. |
| `page_size` | integer | Cantidad de elementos por página. |
| `total_items` | integer | Total de libros encontrados. |
| `total_pages` | integer | Cantidad total de páginas. |

## 6.3 NoteResponse

Representa la información de una nota.

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | UUID | Identificador de la nota. |
| `book_id` | UUID | Libro al que pertenece. |
| `user_id` | UUID | Propietario de la nota. |
| `title` | string | Título. |
| `content` | string / null | Contenido. |
| `is_public` | boolean | Visibilidad pública. |
| `is_archived` | boolean | Estado de archivado. |
| `is_favorite` | boolean | Estado de favorito. |
| `view_count` | integer | Cantidad de visualizaciones. |
| `word_count` | integer | Cantidad de palabras. |
| `created_at` | datetime | Fecha de creación. |
| `updated_at` | datetime | Fecha de actualización. |

## 6.4 NotesResponse

Representa una colección paginada de notas.

| Campo | Tipo | Descripción |
|---|---|---|
| `notes` | NoteResponse[] | Lista de notas. |
| `page` | integer | Página actual. |
| `page_size` | integer | Cantidad de elementos por página. |
| `total_items` | integer | Total de notas encontradas. |
| `total_pages` | integer | Cantidad total de páginas. |

## 6.5 AttachmentResponse

Representa la información de un archivo adjunto.

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | UUID | Identificador del archivo. |
| `book_id` | UUID | Libro asociado. |
| `user_id` | UUID | Propietario del archivo. |
| `filename` | string | Nombre del archivo almacenado. |
| `original_filename` | string | Nombre original. |
| `file_type` | string | Categoría del archivo. |
| `file_size_bytes` | integer | Tamaño en bytes. |
| `mime_type` | string | Tipo MIME. |
| `is_public` | boolean | Visibilidad pública. |
| `is_favorite` | boolean | Estado de favorito. |
| `view_count` | integer | Cantidad de visualizaciones. |
| `download_count` | integer | Cantidad de descargas. |
| `last_accessed_at` | datetime / null | Último acceso. |
| `created_at` | datetime | Fecha de creación. |
| `updated_at` | datetime | Fecha de actualización. |

## 6.6 AttachmentListResponse

Representa una colección paginada de archivos adjuntos.

| Campo | Tipo | Descripción |
|---|---|---|
| `items` | AttachmentResponse[] | Lista de archivos. |
| `total` | integer | Total de archivos encontrados. |
| `page` | integer | Página actual. |
| `page_size` | integer | Cantidad de elementos por página. |
| `pages` | integer | Cantidad total de páginas. |

---

# 7. Manejo de errores

BookService utiliza un formato de respuesta de errores basado en una estructura común para facilitar su identificación y tratamiento por parte de los clientes.

Las excepciones se procesan mediante manejadores globales registrados en `main.py`.

## 7.1 Estructura general de error

```json
{
    "type": "https://api.nootra.com/problems/http-404",
    "title": "Not Found",
    "status": 404,
    "detail": "Book not found",
    "instance": "/books/550e8400-e29b-41d4-a716-446655440000",
    "code": "HTTP_404",
    "traceId": "c3c4d5e6-f7a8-49b0-9123-456789abcdef"
}
```

### Campos

| Campo | Tipo | Descripción |
|---|---|---|
| `type` | string | URI que identifica el tipo de error. |
| `title` | string | Descripción general del error. |
| `status` | integer | Código HTTP. |
| `detail` | string | Explicación del problema. |
| `instance` | string | Ruta donde ocurrió el error. |
| `code` | string | Código identificador del error. |
| `traceId` | string | Identificador único de seguimiento de la solicitud. |
| `errors` | object | Detalles de validación, cuando corresponde. |

## 7.2 Errores HTTP

| Código HTTP | Código interno | Descripción |
|---|---|---|
| `400 Bad Request` | `HTTP_400` | Solicitud incorrecta o archivo inválido. |
| `401 Unauthorized` | - | Token ausente, inválido o expirado, según el mecanismo de autenticación. |
| `404 Not Found` | `HTTP_404` | Recurso inexistente o no accesible para el usuario. |
| `422 Unprocessable Entity` | - | No es el formato utilizado por el manejador personalizado de validación de solicitudes. |
| `429 Too Many Requests` | `RATE_LIMIT_EXCEEDED` | Se superó el límite de solicitudes permitido. |
| `500 Internal Server Error` | `INTERNAL_ERROR` | Error inesperado durante el procesamiento. |

**Nota:** Las respuestas de autenticación pueden depender del comportamiento de la dependencia `get_current_user`, cuyo código de implementación no forma parte de esta documentación.

## 7.3 Errores de validación

Las solicitudes que no cumplen con las restricciones de los parámetros o modelos Pydantic son procesadas por el manejador `RequestValidationError`.

El servicio transforma estos errores en respuestas `400 Bad Request`.

### Ejemplo

```json
{
    "type": "https://api.nootra.com/problems/validation-error",
    "title": "Validation failed",
    "status": 400,
    "detail": "One or more fields are invalid.",
    "instance": "/books",
    "code": "VALIDATION_ERROR",
    "traceId": "c3c4d5e6-f7a8-49b0-9123-456789abcdef",
    "errors": {
        "page": [
            "Input should be greater than or equal to 1"
        ]
    }
}
```

El campo `errors` contiene los nombres de los campos que presentaron problemas y sus respectivos mensajes de validación.

## 7.4 Límite de solicitudes

El servicio utiliza SlowAPI para limitar la cantidad de solicitudes que puede realizar un cliente.

Cada endpoint tiene su propio límite configurado.

Cuando se supera el límite, se devuelve:

**Código:** `429 Too Many Requests`

```json
{
    "type": "https://api.nootra.com/problems/rate-limit-exceeded",
    "title": "Too many requests",
    "status": 429,
    "detail": "Please try again later.",
    "instance": "/books",
    "code": "RATE_LIMIT_EXCEEDED",
    "traceId": "c3c4d5e6-f7a8-49b0-9123-456789abcdef",
    "retryAfterSeconds": 60
}
```

También se incluyen los encabezados:

```http
Retry-After: 60
X-Request-ID: c3c4d5e6-f7a8-49b0-9123-456789abcdef
```

---

# 8. Registro y seguimiento de solicitudes

BookService incorpora un middleware HTTP para registrar información sobre las solicitudes recibidas.

Cada solicitud recibe un identificador único (`request_id`) que permite relacionar los registros asociados a una operación.

### Encabezado de respuesta

```http
X-Request-ID: c3c4d5e6-f7a8-49b0-9123-456789abcdef
```

### Información registrada

- Identificador de seguimiento.
- Ruta solicitada.
- Método HTTP.
- Código de respuesta.
- Tiempo de procesamiento en milisegundos.

Esta información facilita la identificación de errores y el seguimiento de operaciones dentro del servicio.

---

# 9. Resumen de endpoints

## Books

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/books` | Crear un libro. |
| GET | `/books` | Obtener libros activos. |
| GET | `/books/archived` | Obtener libros archivados. |
| GET | `/books/public_books` | Obtener libros públicos. |
| GET | `/books/{book_id}` | Obtener un libro por ID. |
| PUT | `/books/{book_id}` | Actualizar un libro. |
| DELETE | `/books/{book_id}` | Eliminar un libro. |
| POST | `/books/favorite` | Alternar favorito de un libro. |
| POST | `/books/archive` | Alternar archivado de un libro. |
| POST | `/books/publish` | Alternar publicación de un libro. |

## Notes

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/notes` | Crear una nota. |
| GET | `/notes/public_notes` | Obtener notas públicas de un libro. |
| GET | `/notes/{book_id}` | Obtener notas activas de un libro. |
| GET | `/notes/{book_id}/archived` | Obtener notas archivadas de un libro. |
| GET | `/notes/{book_id}/{note_id}` | Obtener una nota por ID. |
| PUT | `/notes/{book_id}/{note_id}` | Actualizar una nota. |
| DELETE | `/notes/{book_id}/{note_id}` | Eliminar una nota. |
| POST | `/notes/favorite` | Alternar favorito de una nota. |
| POST | `/notes/archive` | Alternar archivado de una nota. |
| POST | `/notes/publish` | Alternar publicación de una nota. |

## Attachments

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/attachments` | Subir un archivo adjunto. |
| GET | `/attachments/public` | Obtener archivos públicos. |
| GET | `/attachments` | Obtener archivos del usuario. |
| GET | `/attachments/{attachment_id}` | Obtener un archivo por ID. |
| PUT | `/attachments/{attachment_id}` | Actualizar metadatos de un archivo. |
| DELETE | `/attachments/{attachment_id}` | Eliminar un archivo adjunto. |
| POST | `/attachments/{attachment_id}/favorite` | Alternar favorito de un archivo. |
| POST | `/attachments/{attachment_id}/public` | Alternar visibilidad pública de un archivo. |

---

# 10. Consideraciones técnicas

- La API utiliza UUID para identificar libros, notas, archivos y usuarios.
- La persistencia se realiza mediante SQLAlchemy y PostgreSQL.
- Redis se utiliza para almacenar temporalmente información consultada individualmente.
- Los campos sensibles de libros y notas se protegen mediante cifrado Fernet.
- Las operaciones de creación, actualización y eliminación utilizan transacciones de base de datos.
- Los recursos privados se consultan utilizando el identificador del usuario autenticado.
- Los recursos públicos se consultan mediante filtros de visibilidad.
- Los resultados de las consultas de colección utilizan paginación.
- Los archivos adjuntos tienen un límite de carga de 50 MB.
- Los archivos adjuntos se almacenan en el sistema de archivos del servicio.
- La invalidación de caché se realiza después de las operaciones que modifican los recursos.
- Los errores inesperados se registran y se devuelven mediante una respuesta genérica, sin exponer detalles internos.

## Consideraciones sobre funcionalidades de archivos

El módulo de archivos adjuntos administra la carga, metadatos, visibilidad y eliminación de archivos.

La implementación documentada no expone endpoints para descargar archivos, consultar su contenido físico o generar enlaces de descarga.

Los campos `view_count`, `download_count` y `last_accessed_at` forman parte del modelo de respuesta, pero los endpoints presentados no implementan operaciones específicas para incrementar dichos contadores.

---

**Documento correspondiente a:** BookService  
**Proyecto:** Nootra  
**Versión de la API:** 1.1.0  
**Framework:** FastAPI  
**Estado:** Documentación de endpoints implementados