# FastNotesService – Documentación de API

## 1. Descripción general

FastNotesService es el microservicio encargado de gestionar las notas rápidas de los usuarios dentro de Nootra.

Permite crear, consultar y eliminar notas personales, proporcionando una forma sencilla de almacenar información breve que el usuario necesita tener disponible rápidamente.

Cada nota está asociada al identificador único del usuario autenticado, lo que permite mantener separada la información de cada cuenta.

El servicio utiliza SQLAlchemy para interactuar con la base de datos y Pydantic para validar la información recibida y estructurar las respuestas.

Además, implementa autenticación mediante JSON Web Tokens (JWT), verificando la identidad del usuario antes de permitir el acceso a las operaciones de notas.

### 1.1 Tecnologías utilizadas

- Python
- FastAPI
- SQLAlchemy ORM
- Pydantic
- PostgreSQL
- PyJWT
- JSON Web Tokens (JWT)
- Uvicorn (servidor ASGI utilizado para ejecutar la aplicación)

### 1.2 URL base

```text
/
```

Las rutas del servicio se encuentran agrupadas bajo el prefijo:

```text
/fast-notes
```

Los endpoints disponibles son:

```text
POST   /fast-notes/
GET    /fast-notes/
DELETE /fast-notes/{note_id}
```

El servicio también dispone de un endpoint de comprobación de estado:

```text
GET /health
```

**Nota:** El archivo `main.py` registra directamente el router de Fast Notes, sin agregar un prefijo global `/api`.

### 1.3 Información de la aplicación

| Propiedad | Valor |
|---|---|
| Nombre | Fast Notes Service |
| Versión | 1.0.0 |
| Descripción | A service for managing personal quick notes. |
| Framework | FastAPI |
| Etiqueta de endpoints | Fast Notes |

### 1.4 Autenticación

Todos los endpoints relacionados con la administración de notas requieren un token JWT válido.

La autenticación se implementa mediante `HTTPBearer` y la dependencia `get_current_user`.

El cliente debe enviar el token en la cabecera HTTP `Authorization`.

Formato:

```http
Authorization: Bearer {accessToken}
```

El sistema valida:

- La firma del token.
- El algoritmo de firma configurado.
- El emisor (`issuer`).
- La audiencia (`audience`).
- La vigencia del token, cuando contiene una fecha de expiración.
- La existencia del identificador del usuario en el claim `sub`.
- Que el identificador pueda convertirse en un UUID válido.

El identificador obtenido del JWT se utiliza para asociar las operaciones con el usuario autenticado.

### 1.5 Tipos de contenido

| Tipo | Uso |
|---|---|
| `application/json` | Envío y recepción de información de las notas. |

### 1.6 Consideraciones sobre los ejemplos

Los identificadores UUID, fechas, contenidos de notas y tokens incluidos en los ejemplos son ilustrativos.

Representan la estructura de los datos y no valores reales generados durante una ejecución del servicio.

---

# 2. Endpoints

## 2.1 Crear nota rápida

**Método:** `POST`

**Ruta:** `/fast-notes/`

**Autenticación:** Requerida.

### Descripción

Permite crear una nueva nota rápida asociada al usuario autenticado.

El usuario debe proporcionar el contenido de la nota y seleccionar uno de los colores disponibles.

El sistema valida que el contenido no esté vacío y que no supere los 150 caracteres.

También comprueba que el color enviado pertenezca a los valores permitidos.

Una vez validados los datos, el servicio crea un registro en la tabla `fast_notes`, asigna un identificador UUID y lo relaciona con el usuario autenticado mediante `user_id`.

Finalmente, guarda los cambios en la base de datos y devuelve la información de la nota creada.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Request

```json
{
  "note": "Recordar terminar la actividad de programación.",
  "color": "yellow"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `note` | Obligatorio. Debe contener al menos 1 carácter. |
| `note` | Máximo 150 caracteres. |
| `note` | No puede estar vacío ni contener únicamente espacios en blanco. |
| `note` | Se eliminan los espacios en blanco al principio y al final mediante `strip()`. |
| `color` | Obligatorio. Debe pertenecer a los colores permitidos. |

Los colores disponibles son:

```text
yellow
green
red
pink
blue
purple
orange
```

El identificador del usuario no se recibe en el cuerpo de la solicitud. Se obtiene automáticamente a partir del token JWT.

### Response – 201 Created

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "note": "Recordar terminar la actividad de programación.",
  "color": "yellow",
  "created_at": "2026-12-03T16:30:00Z"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `201 Created` | Nota creada correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | Los datos enviados no cumplen las validaciones. |
| `500 Internal Server Error` | Error interno durante la creación de la nota. |

### Consideraciones

- Cada nota recibe un UUID como identificador.
- La nota queda asociada al usuario autenticado.
- El campo `created_at` se genera automáticamente mediante la base de datos.
- El contenido se almacena después de eliminar espacios en blanco al principio y al final.
- El servicio realiza un `commit()` para guardar la operación.
- Después de guardar, ejecuta `refresh()` para recuperar los valores actualizados del registro.
- Si ocurre un error durante la creación, se realiza un `rollback()`.

---

## 2.2 Obtener notas rápidas

**Método:** `GET`

**Ruta:** `/fast-notes/`

**Autenticación:** Requerida.

### Descripción

Permite consultar todas las notas rápidas pertenecientes al usuario autenticado.

El sistema obtiene el identificador del usuario a partir del token JWT y realiza una consulta en la tabla `fast_notes`.

La consulta filtra los registros utilizando el campo `user_id`, evitando que el usuario pueda consultar las notas pertenecientes a otras cuentas.

Los resultados se ordenan por fecha de creación de forma descendente, mostrando primero las notas más recientes.

Si el usuario no tiene notas registradas, el servicio devuelve una lista vacía.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

No requiere cuerpo de solicitud.

### Response – 200 OK

Cuando el usuario tiene notas registradas:

```json
[
  {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "note": "Recordar terminar la actividad de programación.",
    "color": "yellow",
    "created_at": "2026-12-03T16:30:00Z"
  },
  {
    "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "note": "Preparar documentación de Nootra.",
    "color": "blue",
    "created_at": "2026-12-02T11:15:00Z"
  },
  {
    "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
    "note": "Revisar pendientes del proyecto.",
    "color": "green",
    "created_at": "2026-12-01T09:20:00Z"
  }
]
```

Cuando el usuario no tiene notas registradas:

```json
[]
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Notas obtenidas correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- Solamente se consultan las notas del usuario autenticado.
- Los resultados se ordenan mediante `created_at.desc()`.
- La respuesta contiene una lista de objetos `FastNoteResponse`.
- Si no existen registros, se devuelve una lista vacía.
- La consulta no modifica los datos almacenados.
- Actualmente no se implementa paginación en este endpoint.

---

## 2.3 Eliminar nota rápida

**Método:** `DELETE`

**Ruta:** `/fast-notes/{note_id}`

**Autenticación:** Requerida.

### Descripción

Permite eliminar una nota rápida perteneciente al usuario autenticado.

El identificador de la nota se proporciona como parámetro de ruta (`note_id`).

El sistema busca la nota utilizando dos condiciones:

- El identificador único de la nota (`id`).
- El identificador del propietario (`user_id`).

Esto permite comprobar que la nota exista y que pertenezca al usuario que realiza la solicitud.

Si no se encuentra una nota que cumpla ambas condiciones, el servicio devuelve un error `404 Not Found`.

Cuando la nota existe y pertenece al usuario autenticado, se elimina el registro de la base de datos y se confirma la operación mediante `commit()`.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `note_id` | UUID | Identificador único de la nota que se desea eliminar. |

### Request

No requiere cuerpo de solicitud.

Ejemplo de URL:

```text
DELETE /fast-notes/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Response – 200 OK

```json
{
  "message": "Fast note deleted successfully"
}
```

### Response – 404 Not Found

Cuando la nota no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Fast note not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Nota eliminada correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | La nota no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la eliminación. |

### Consideraciones

- El usuario solamente puede eliminar sus propias notas.
- El servicio verifica la propiedad del registro antes de eliminarlo.
- No se permite eliminar una nota perteneciente a otro usuario mediante su identificador.
- Si la nota no existe o pertenece a otra cuenta, se devuelve el mismo mensaje de error.
- La operación se confirma mediante `commit()`.
- Si ocurre una excepción durante el proceso, se realiza un `rollback()`.

---

## 2.4 Comprobar estado del servicio

**Método:** `GET`

**Ruta:** `/health`

**Autenticación:** No requerida.

### Descripción

Permite comprobar que la aplicación FastNotesService responde correctamente a las solicitudes HTTP.

Este endpoint devuelve información básica sobre el estado de la aplicación y el nombre del servicio.

No requiere autenticación ni parámetros adicionales.

### Request

No requiere headers de autenticación ni cuerpo de solicitud.

### Response – 200 OK

```json
{
  "status": "ok",
  "service": "Fast Notes Service"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | La aplicación responde correctamente. |
| `500 Internal Server Error` | Error interno que impide procesar la solicitud. |

### Consideraciones

- El endpoint es público.
- No utiliza la dependencia `get_current_user`.
- No necesita conexión a la base de datos para generar su respuesta.
- Su objetivo es comprobar la disponibilidad básica del endpoint de la aplicación.
- No representa una comprobación integral del estado de PostgreSQL ni de otros servicios externos.

---

# 3. Resumen de endpoints

| # | Método | Endpoint | Descripción | Autenticación |
|---|---|---|---|---|
| 1 | `POST` | `/fast-notes/` | Crear una nota rápida. | Sí |
| 2 | `GET` | `/fast-notes/` | Consultar las notas del usuario autenticado. | Sí |
| 3 | `DELETE` | `/fast-notes/{note_id}` | Eliminar una nota rápida. | Sí |
| 4 | `GET` | `/health` | Comprobar el estado básico del servicio. | No |

---

# 4. Validaciones de entrada

FastNotesService utiliza Pydantic para validar los datos recibidos por los endpoints.

Las validaciones se encuentran definidas en el esquema `FastNoteCreate`.

El objetivo es garantizar que las notas cumplan las condiciones establecidas antes de almacenarse en la base de datos.

## 4.1 Creación de notas

El esquema `FastNoteCreate` contiene los siguientes campos:

| Campo | Tipo | Obligatorio | Validaciones |
|---|---|---|---|
| `note` | String | Sí | Mínimo 1 y máximo 150 caracteres. |
| `color` | String | Sí | Debe ser uno de los siete colores permitidos. |

### Validación del contenido

El contenido de la nota debe cumplir las siguientes condiciones:

- No puede estar vacío.
- Debe contener al menos un carácter.
- No puede superar los 150 caracteres.
- No puede contener únicamente espacios en blanco.
- Se eliminan los espacios al inicio y al final mediante el método `strip()`.

Ejemplo válido:

```json
{
  "note": "Terminar el módulo de notas rápidas.",
  "color": "blue"
}
```

Ejemplo inválido:

```json
{
  "note": "     ",
  "color": "blue"
}
```

El segundo ejemplo es rechazado porque, después de eliminar los espacios en blanco, el contenido queda vacío.

## 4.2 Validación de colores

El campo `color` utiliza un tipo `Literal` de Python para restringir los valores permitidos.

Los colores disponibles son:

| Color | Valor |
|---|---|
| Amarillo | `yellow` |
| Verde | `green` |
| Rojo | `red` |
| Rosa | `pink` |
| Azul | `blue` |
| Morado | `purple` |
| Naranja | `orange` |

No se permiten valores diferentes a los establecidos.

Ejemplo inválido:

```json
{
  "note": "Nota de prueba",
  "color": "black"
}
```

La solicitud anterior genera un error de validación porque `black` no forma parte de los colores permitidos.

## 4.3 Validación del identificador de nota

El endpoint de eliminación requiere un identificador UUID.

El parámetro `note_id` se declara con el tipo `UUID`, por lo que FastAPI realiza la conversión y validación correspondiente.

Ejemplo válido:

```text
a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

Un identificador con formato incorrecto produce una respuesta `422 Unprocessable Entity`.

## 4.4 Validaciones de respuesta

El esquema `FastNoteResponse` define la estructura de los datos devueltos por los endpoints de creación y consulta.

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | UUID | Identificador único de la nota. |
| `note` | String | Contenido de la nota. |
| `color` | Literal | Color asignado a la nota. |
| `created_at` | DateTime | Fecha y hora de creación. |

El esquema utiliza `ConfigDict(from_attributes=True)` para permitir que Pydantic construya las respuestas directamente a partir de los atributos de los modelos SQLAlchemy.

## 4.5 Validaciones en la base de datos

Además de las validaciones de Pydantic, el modelo `FastNote` implementa restricciones mediante `CheckConstraint`.

Se establecen las siguientes condiciones:

| Restricción | Descripción |
|---|---|
| `ck_fast_notes_note_not_empty` | Impide almacenar contenido vacío después de aplicar `trim()`. |
| `ck_fast_notes_color` | Limita los colores a los valores permitidos. |

Estas restricciones agregan una segunda capa de validación directamente en la base de datos.

## 4.6 Consideraciones generales

- Los esquemas Pydantic validan las solicitudes antes de ejecutar la lógica de negocio.
- Los campos obligatorios deben estar presentes.
- Los colores se restringen mediante `Literal`.
- Las fechas se devuelven mediante objetos `datetime`.
- Los identificadores utilizan UUID.
- Las restricciones de base de datos complementan las validaciones de entrada.
- FastAPI utiliza respuestas `422 Unprocessable Entity` para errores de validación de solicitudes.

---

# 5. Seguridad

FastNotesService implementa mecanismos de autenticación y control de acceso para proteger las notas personales de los usuarios.

## 5.1 Autenticación mediante JWT

El servicio utiliza JSON Web Tokens para identificar a los usuarios que realizan solicitudes a los endpoints protegidos.

La autenticación se implementa mediante la dependencia `get_current_user`.

Esta dependencia utiliza `HTTPBearer` para obtener el token enviado en la cabecera `Authorization`.

Formato:

```http
Authorization: Bearer {accessToken}
```

Una vez recibido el token, se ejecuta la función `decode_access_token`, encargada de verificar su validez.

## 5.2 Validación del token

El módulo `core/security.py` utiliza PyJWT para decodificar y validar los tokens.

Se comprueban los siguientes elementos:

| Elemento | Descripción |
|---|---|
| Firma | Verifica que el token haya sido firmado con la clave configurada. |
| Algoritmo | Comprueba el algoritmo autorizado mediante `jwt_algorithm`. |
| Issuer | Valida el emisor configurado. |
| Audience | Valida la audiencia configurada. |
| Expiración | Verifica la vigencia del token cuando contiene el claim `exp`. |

Si la validación falla, PyJWT genera una excepción que se transforma en un error de credenciales.

## 5.3 Identificación del usuario

El servicio obtiene el identificador del usuario a partir del claim:

```text
sub
```

El valor se convierte en un UUID y se utiliza como identificador del usuario autenticado.

Si el claim `sub` no existe o contiene un identificador inválido, la solicitud es rechazada.

Esto permite que los endpoints trabajen directamente con el usuario autenticado, sin aceptar un `user_id` proporcionado por el cliente.

## 5.4 Protección de notas por propietario

El servicio implementa aislamiento de información mediante el campo `user_id`.

Cuando se consultan las notas, el repositorio utiliza la siguiente condición:

```python
.where(FastNote.user_id == user_id)
```

De esta manera, cada usuario solamente puede recuperar sus propias notas.

En la operación de eliminación se comprueban tanto el identificador de la nota como el identificador de su propietario.

Esto evita que un usuario pueda eliminar notas pertenecientes a otra cuenta.

## 5.5 Manejo de errores de autenticación

Cuando el token no puede validarse, el servicio devuelve:

```json
{
  "detail": "Could not validate credentials"
}
```

El código HTTP correspondiente es:

```text
401 Unauthorized
```

Cuando no se proporcionan credenciales o no se utiliza el esquema Bearer requerido, `HTTPBearer` utiliza por defecto una respuesta:

```text
403 Forbidden
```

## 5.6 Manejo de transacciones

El servicio utiliza transacciones para mantener la integridad de las operaciones de escritura.

En las operaciones de creación y eliminación:

- Se ejecutan las modificaciones correspondientes.
- Se utiliza `commit()` para confirmar los cambios.
- En caso de excepción, se utiliza `rollback()` para revertir la transacción.
- Se registran los errores mediante el módulo `logging`.

Las operaciones de consulta no realizan modificaciones en los registros.

## 5.7 Consideraciones de seguridad

- Todos los endpoints de notas requieren autenticación JWT.
- El servicio no recibe el identificador del propietario desde el cuerpo de la solicitud.
- Las consultas y eliminaciones comprueban la propiedad de los registros.
- Los tokens se validan mediante PyJWT.
- La clave secreta se obtiene de la configuración externa.
- No se almacenan contraseñas ni tokens de acceso dentro de las notas.
- En los archivos compartidos no se observa una implementación propia de emisión o renovación de tokens; el servicio se encarga de validar los tokens recibidos.

---

# 6. Base de datos y configuración

FastNotesService utiliza SQLAlchemy ORM para interactuar con la base de datos.

La información de las notas se almacena en la tabla `fast_notes`.

## 6.1 Modelo FastNote

El modelo `FastNote` representa una nota rápida dentro del sistema.

Nombre de la tabla:

```text
fast_notes
```

### Estructura de la tabla

| Campo | Tipo de dato | Restricciones | Descripción |
|---|---|---|---|
| `id` | UUID | Primary Key, no nulo | Identificador único de la nota. |
| `user_id` | UUID | No nulo, indexado | Identificador del propietario de la nota. |
| `note` | VARCHAR(150) | No nulo | Contenido de la nota. |
| `color` | VARCHAR(20) | No nulo | Color asignado a la nota. |
| `created_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha y hora de creación. |

### Consideraciones del modelo

- El campo `id` utiliza `uuid4` para generar identificadores únicos.
- El campo `user_id` permite identificar al propietario.
- El campo `note` almacena un máximo de 150 caracteres.
- El campo `color` almacena uno de los siete colores permitidos.
- El campo `created_at` utiliza `func.now()` para generar automáticamente la fecha de creación.
- Se crea un índice sobre `user_id` para facilitar las consultas por propietario.
- El modelo implementa restricciones para evitar notas vacías y colores no permitidos.
- En el modelo compartido no se declara una relación ni una clave foránea hacia la tabla de usuarios.

## 6.2 Repositorio

El módulo `repositories/fast_note.py` contiene las operaciones de acceso a datos.

Se encarga de interactuar directamente con SQLAlchemy.

Entre sus funciones se encuentran:

| Función | Responsabilidad |
|---|---|
| `create()` | Construir y agregar una nueva nota a la sesión de base de datos. |
| `get_all()` | Consultar todas las notas de un usuario. |
| `get_by_id()` | Buscar una nota mediante su UUID y propietario. |
| `delete()` | Eliminar un registro existente. |

El repositorio utiliza consultas SQLAlchemy y no realiza directamente la confirmación final de las transacciones.

## 6.3 Servicio de negocio

El módulo `services/fast_note.py` contiene la lógica de negocio.

Se encarga de coordinar las operaciones entre las rutas y el repositorio.

Sus responsabilidades son:

| Función | Responsabilidad |
|---|---|
| `create_fast_note()` | Crear una nota, confirmar la transacción y recuperar el registro actualizado. |
| `get_fast_notes()` | Obtener las notas pertenecientes al usuario. |
| `delete_fast_note()` | Comprobar la propiedad de una nota, eliminarla y confirmar la transacción. |

El servicio también incorpora registro de eventos y manejo de excepciones mediante `logging`.

## 6.4 Gestión de sesiones

El módulo `database/session.py` configura el motor de SQLAlchemy y la administración de sesiones.

Se utiliza:

```python
create_engine(
    settings.database_url,
    pool_pre_ping=True
)
```

El parámetro `pool_pre_ping=True` permite comprobar que una conexión del conjunto de conexiones siga disponible antes de utilizarla.

La fábrica de sesiones se configura mediante:

```python
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)
```

La función `get_db()` proporciona una sesión para cada solicitud mediante el sistema de dependencias de FastAPI.

Cuando finaliza el uso de la sesión, esta se cierra mediante el administrador de contexto.

## 6.5 Configuración del servicio

El archivo `core/config.py` utiliza `pydantic-settings` para administrar los parámetros de configuración.

Los valores se obtienen del archivo `.env` y de las variables de entorno disponibles.

### Parámetros de configuración

| Parámetro | Uso |
|---|---|
| `app_name` | Nombre de la aplicación. |
| `debug` | Activa o desactiva el modo de depuración. |
| `port` | Puerto configurado para el servicio. |
| `database_url` | Cadena de conexión con la base de datos. |
| `secret_key` | Clave secreta utilizada para validar los JWT. |
| `jwt_algorithm` | Algoritmo autorizado para validar los tokens. |
| `jwt_issuer` | Emisor esperado de los tokens. |
| `jwt_audience` | Audiencia esperada de los tokens. |

Los valores sensibles deben mantenerse fuera del código fuente.

No se deben compartir ni publicar las credenciales de base de datos o las claves secretas utilizadas para validar los tokens.

## 6.6 Inicialización de la aplicación

El archivo `main.py` crea la instancia principal de FastAPI.

La aplicación se configura con:

| Propiedad | Valor |
|---|---|
| `title` | Fast Notes Service |
| `description` | A service for managing personal quick notes. |
| `version` | 1.0.0 |
| `debug` | Valor obtenido de `settings.debug`. |

El router de notas se registra mediante:

```python
app.include_router(fast_note_router)
```

El servicio también incorpora una ruta pública de comprobación:

```text
GET /health
```

### Documentación interactiva

FastAPI genera automáticamente documentación OpenAPI.

Las rutas predeterminadas son:

```text
/docs
/redoc
/openapi.json
```

La interfaz Swagger permite consultar los endpoints, revisar sus esquemas y probar las solicitudes.

Para probar los endpoints protegidos, se debe proporcionar un JWT válido utilizando la opción de autorización de Swagger.

---

# 7. Consideraciones finales

FastNotesService proporciona la funcionalidad de notas rápidas dentro de la plataforma Nootra.

Su responsabilidad principal es permitir que los usuarios almacenen y administren información breve de manera independiente y segura.

Las funcionalidades implementadas permiten:

- Crear notas rápidas.
- Asignar colores a las notas.
- Consultar todas las notas del usuario autenticado.
- Ordenar las notas por fecha de creación.
- Eliminar notas mediante su identificador UUID.
- Mantener separados los registros de cada usuario.
- Validar la información mediante Pydantic.
- Aplicar restricciones adicionales directamente en la base de datos.
- Autenticar las solicitudes mediante JWT.
- Administrar las operaciones de base de datos utilizando SQLAlchemy.
- Comprobar la disponibilidad básica de la aplicación mediante un endpoint de salud.

El microservicio mantiene separadas las responsabilidades de sus componentes:

- **Routes:** reciben las solicitudes HTTP y devuelven las respuestas.
- **Schemas:** validan los datos de entrada y definen la estructura de las respuestas.
- **Models:** representan las entidades y tablas de la base de datos.
- **Services:** implementan la lógica de negocio y administran las transacciones.
- **Repositories:** realizan las operaciones de acceso a datos.
- **Dependencies:** proporcionan la autenticación y los recursos necesarios para ejecutar las solicitudes.
- **Core:** centraliza la configuración y los mecanismos de seguridad.
- **Database:** administra las conexiones y sesiones de SQLAlchemy.

FastNotesService forma parte de la arquitectura de microservicios de Nootra y proporciona un componente independiente para la administración de notas rápidas de los usuarios.