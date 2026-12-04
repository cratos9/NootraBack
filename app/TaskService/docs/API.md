# TaskService – Documentación de API

## 1. Descripción general

TaskService es el microservicio encargado de gestionar las tareas personales de los usuarios dentro de Nootra.

Permite crear, consultar, modificar, fijar y eliminar tareas, proporcionando herramientas para organizar las actividades y pendientes de cada usuario.

Cada tarea está asociada al identificador único del usuario autenticado, lo que permite mantener separada la información de cada cuenta.

El servicio permite almacenar un título, una descripción opcional, el estado de fijación de la tarea y las fechas correspondientes a su creación y última actualización.

Además, implementa paginación para consultar las tareas en grupos de resultados, facilitando la administración de grandes cantidades de registros.

El servicio utiliza SQLAlchemy para interactuar con la base de datos, Pydantic para validar la información recibida y JSON Web Tokens (JWT) para autenticar las solicitudes.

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

Las rutas del servicio se encuentran agrupadas bajo el siguiente prefijo:

```text
/tasks
```

Los endpoints disponibles para la administración de tareas son:

```text
POST   /tasks
GET    /tasks
GET    /tasks/{task_id}
PATCH  /tasks/{task_id}/pin
PATCH  /tasks/{task_id}
DELETE /tasks/{task_id}
```

El servicio también dispone de un endpoint para comprobar su estado:

```text
GET /health
```

**Nota:** El archivo `main.py` registra directamente el router de tareas, sin agregar un prefijo global `/api`.

### 1.3 Información de la aplicación

| Propiedad | Valor |
|---|---|
| Nombre | Task Service |
| Versión | 1.0.0 |
| Descripción | A service for managing user tasks. |
| Framework | FastAPI |
| Etiqueta de endpoints | Tasks |

### 1.4 Autenticación

Todos los endpoints relacionados con la administración de tareas requieren un token JWT válido.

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
| `application/json` | Envío y recepción de información de las tareas. |

### 1.6 Consideraciones sobre los ejemplos

Los identificadores UUID, fechas, títulos, descripciones y tokens incluidos en los ejemplos son ilustrativos.

Representan la estructura de los datos y no valores reales generados durante una ejecución del servicio.

---

# 2. Endpoints

## 2.1 Crear tarea

**Método:** `POST`

**Ruta:** `/tasks`

**Autenticación:** Requerida.

### Descripción

Permite crear una nueva tarea asociada al usuario autenticado.

El usuario debe proporcionar un título obligatorio y puede incluir una descripción opcional.

El sistema valida que el título no esté vacío y que no supere los 200 caracteres.

La descripción puede contener hasta 5000 caracteres y también puede omitirse o enviarse como `null`.

Una vez validados los datos, el servicio crea un registro en la tabla `tasks`, genera un identificador UUID y lo relaciona con el usuario autenticado mediante el campo `user_id`.

Las tareas nuevas se crean con el atributo `is_pinned` establecido inicialmente en `false`.

Finalmente, se guardan los cambios en la base de datos y se devuelve la información de la tarea creada.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Request

```json
{
  "title": "Terminar documentación de Nootra",
  "description": "Completar la documentación de los microservicios FastAPI."
}
```

También es posible crear una tarea sin descripción:

```json
{
  "title": "Revisar pendientes del proyecto"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `title` | Obligatorio. Mínimo 1 y máximo 200 caracteres. |
| `title` | No puede estar vacío ni contener únicamente espacios en blanco. |
| `title` | Se eliminan los espacios en blanco al principio y al final mediante `strip()`. |
| `description` | Opcional. Permite valores `null`. |
| `description` | Máximo 5000 caracteres. |

El identificador del usuario no se recibe en el cuerpo de la solicitud. Se obtiene automáticamente a partir del token JWT.

El estado `is_pinned` tampoco se recibe durante la creación, ya que se establece automáticamente en `false`.

### Response – 201 Created

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Terminar documentación de Nootra",
  "description": "Completar la documentación de los microservicios FastAPI.",
  "is_pinned": false,
  "created_at": "2026-12-03T16:30:00Z",
  "updated_at": "2026-12-03T16:30:00Z"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `201 Created` | Tarea creada correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | Los datos enviados no cumplen las validaciones. |
| `500 Internal Server Error` | Error interno durante la creación de la tarea. |

### Consideraciones

- Cada tarea recibe un UUID como identificador.
- La tarea queda asociada al usuario autenticado.
- El estado `is_pinned` se establece inicialmente en `false`.
- La fecha `created_at` se genera automáticamente mediante la base de datos.
- La fecha `updated_at` también se genera inicialmente mediante la base de datos.
- El servicio realiza un `commit()` para guardar la operación.
- Después de guardar, ejecuta `refresh()` para recuperar los valores actualizados del registro.
- Si ocurre un error durante la creación, se realiza un `rollback()`.

---

## 2.2 Obtener todas las tareas

**Método:** `GET`

**Ruta:** `/tasks`

**Autenticación:** Requerida.

### Descripción

Permite consultar las tareas pertenecientes al usuario autenticado.

El sistema obtiene el identificador del usuario a partir del token JWT y realiza una consulta en la tabla `tasks`.

La consulta filtra los registros utilizando el campo `user_id`, evitando que el usuario pueda consultar tareas pertenecientes a otras cuentas.

Los resultados se organizan siguiendo dos criterios principales:

1. Las tareas fijadas aparecen primero.
2. Dentro de cada grupo, las tareas más recientes aparecen antes.

También se implementa paginación para controlar la cantidad de registros devueltos en cada solicitud.

La respuesta incluye las tareas encontradas, la página actual, el tamaño de página, el número total de elementos y el número total de páginas.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de consulta

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| `page` | Integer | No | `1` | Mínimo 1. |
| `page_size` | Integer | No | `25` | Mínimo 1 y máximo 100. |

### Ejemplo de solicitud

```http
GET /tasks?page=1&page_size=25
```

También es posible utilizar los valores predeterminados:

```http
GET /tasks
```

### Response – 200 OK

```json
{
  "tasks": [
    {
      "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
      "title": "Entregar documentación de TaskService",
      "description": "Revisar todos los endpoints del microservicio.",
      "is_pinned": true,
      "created_at": "2026-12-03T16:30:00Z",
      "updated_at": "2026-12-03T17:00:00Z"
    },
    {
      "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
      "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
      "title": "Revisar módulo de calendario",
      "description": "Comprobar las operaciones del CalendarService.",
      "is_pinned": false,
      "created_at": "2026-12-02T11:15:00Z",
      "updated_at": "2026-12-02T11:15:00Z"
    },
    {
      "id": "d4e5f6a7-b8c9-0123-def0-234567890123",
      "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
      "title": "Preparar presentación del proyecto",
      "description": null,
      "is_pinned": false,
      "created_at": "2026-12-01T09:20:00Z",
      "updated_at": "2026-12-01T09:20:00Z"
    }
  ],
  "page": 1,
  "page_size": 25,
  "total_items": 3,
  "total_pages": 1
}
```

Cuando el usuario no tiene tareas registradas:

```json
{
  "tasks": [],
  "page": 1,
  "page_size": 25,
  "total_items": 0,
  "total_pages": 0
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Tareas obtenidas correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | Los parámetros de paginación no cumplen las validaciones. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- Solamente se consultan las tareas del usuario autenticado.
- Las tareas fijadas aparecen antes que las tareas normales.
- Las tareas se ordenan por fecha de creación descendente.
- Cuando dos tareas tienen la misma fecha de creación, se utiliza el UUID como criterio adicional de ordenamiento descendente.
- La paginación utiliza `offset` y `limit` mediante SQLAlchemy.
- El tamaño máximo permitido por página es de 100 tareas.
- Si no existen registros, se devuelve una lista vacía.
- El número total de páginas se calcula mediante `ceil(total_items / page_size)`.
- Cuando no existen tareas, el total de páginas es `0`.

---

## 2.3 Obtener tarea por identificador

**Método:** `GET`

**Ruta:** `/tasks/{task_id}`

**Autenticación:** Requerida.

### Descripción

Permite consultar una tarea específica mediante su identificador UUID.

El sistema recibe el identificador a través del parámetro de ruta `task_id` y busca el registro correspondiente en la base de datos.

La búsqueda utiliza dos condiciones:

- El identificador único de la tarea (`id`).
- El identificador del propietario (`user_id`).

Esto permite comprobar que la tarea exista y que pertenezca al usuario autenticado.

Si la tarea existe y pertenece al usuario, se devuelve su información completa.

Cuando no se encuentra un registro que cumpla ambas condiciones, el servicio devuelve un error `404 Not Found`.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `task_id` | UUID | Identificador único de la tarea que se desea consultar. |

### Request

No requiere cuerpo de solicitud.

Ejemplo de URL:

```http
GET /tasks/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Terminar documentación de Nootra",
  "description": "Completar la documentación de los microservicios FastAPI.",
  "is_pinned": false,
  "created_at": "2026-12-03T16:30:00Z",
  "updated_at": "2026-12-03T16:30:00Z"
}
```

### Response – 404 Not Found

Cuando la tarea no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Task not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Tarea obtenida correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | La tarea no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- La búsqueda se realiza mediante el identificador UUID.
- Se verifica que la tarea pertenezca al usuario autenticado.
- No es posible consultar directamente una tarea perteneciente a otra cuenta.
- La consulta no modifica los registros almacenados.
- Si la tarea no existe o pertenece a otro usuario, se devuelve el mismo mensaje de error.

---

## 2.4 Fijar o desfijar tarea

**Método:** `PATCH`

**Ruta:** `/tasks/{task_id}/pin`

**Autenticación:** Requerida.

### Descripción

Permite modificar el estado de fijación de una tarea.

Esta funcionalidad permite marcar una tarea como importante para que aparezca antes que las tareas normales al consultar la lista de actividades.

El usuario debe proporcionar el identificador de la tarea y el nuevo valor del campo `is_pinned`.

El sistema comprueba que la tarea exista y que pertenezca al usuario autenticado.

Cuando la tarea se encuentra, actualiza su estado y guarda los cambios en la base de datos.

La operación permite tanto fijar como desfijar una tarea.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `task_id` | UUID | Identificador único de la tarea. |

### Request

Para fijar una tarea:

```json
{
  "is_pinned": true
}
```

Para desfijar una tarea:

```json
{
  "is_pinned": false
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `is_pinned` | Obligatorio. Debe ser un valor booleano. |

Los valores permitidos son:

```text
true
false
```

### Response – 200 OK

Ejemplo al fijar una tarea:

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Terminar documentación de Nootra",
  "description": "Completar la documentación de los microservicios FastAPI.",
  "is_pinned": true,
  "created_at": "2026-12-03T16:30:00Z",
  "updated_at": "2026-12-03T17:15:00Z"
}
```

### Response – 404 Not Found

Cuando la tarea no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Task not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Estado de fijación actualizado correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | La tarea no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador o el cuerpo de la solicitud no cumplen las validaciones. |
| `500 Internal Server Error` | Error interno durante la actualización del estado. |

### Consideraciones

- El estado de fijación se controla mediante el campo `is_pinned`.
- El valor `true` indica que la tarea está fijada.
- El valor `false` indica que la tarea no está fijada.
- La tarea debe pertenecer al usuario autenticado.
- La fecha `updated_at` se actualiza cuando se modifica el registro.
- Después de modificar el estado, el servicio confirma la transacción y recupera el registro actualizado.
- Las tareas fijadas aparecen primero en el endpoint de consulta general.

---

## 2.5 Actualizar tarea

**Método:** `PATCH`

**Ruta:** `/tasks/{task_id}`

**Autenticación:** Requerida.

### Descripción

Permite modificar la información de una tarea existente sin necesidad de enviar todos sus campos.

El usuario puede actualizar el título, la descripción o ambos campos.

El sistema busca la tarea mediante su identificador UUID y comprueba que pertenezca al usuario autenticado.

Los campos que no se proporcionan en la solicitud conservan su valor actual.

Si el usuario envía un nuevo título, el sistema elimina los espacios en blanco al principio y al final y comprueba que el contenido no esté vacío.

La descripción puede actualizarse con un nuevo texto o establecerse en `null` para eliminar su contenido.

Una vez realizadas las modificaciones, el sistema guarda los cambios y devuelve la información actualizada de la tarea.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `task_id` | UUID | Identificador único de la tarea que se desea modificar. |

### Request

Ejemplo para actualizar el título y la descripción:

```json
{
  "title": "Finalizar documentación de TaskService",
  "description": "Revisar y completar todos los apartados de la documentación."
}
```

Ejemplo para actualizar solamente el título:

```json
{
  "title": "Revisar documentación de Nootra"
}
```

Ejemplo para actualizar solamente la descripción:

```json
{
  "description": "Pendiente de revisión final."
}
```

Ejemplo para eliminar la descripción existente:

```json
{
  "description": null
}
```

Todos los campos son opcionales, pero deben respetarse las reglas de validación cuando se proporcionan.

### Validaciones

| Campo | Regla |
|---|---|
| `title` | Opcional. Si se proporciona, debe contener entre 1 y 200 caracteres. |
| `title` | No puede estar vacío ni contener únicamente espacios en blanco. |
| `title` | Se eliminan los espacios en blanco al principio y al final mediante `strip()`. |
| `title` | No puede enviarse explícitamente como `null`. |
| `description` | Opcional. Permite valores `null`. |
| `description` | Máximo 5000 caracteres. |

### Comportamiento de los campos

| Situación | Comportamiento |
|---|---|
| Campo omitido | Conserva el valor actual. |
| `title` con texto válido | Actualiza el título. |
| `title` con cadena vacía | Genera un error de validación. |
| `title` con espacios en blanco | Genera un error de validación. |
| `title` con valor `null` | Genera un error `422 Unprocessable Entity`. |
| `description` con texto | Actualiza la descripción. |
| `description` con valor `null` | Elimina el contenido de la descripción. |

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Finalizar documentación de TaskService",
  "description": "Revisar y completar todos los apartados de la documentación.",
  "is_pinned": false,
  "created_at": "2026-12-03T16:30:00Z",
  "updated_at": "2026-12-03T17:30:00Z"
}
```

### Response – 404 Not Found

Cuando la tarea no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Task not found"
}
```

### Response – 422 Unprocessable Entity

Cuando se proporciona un título con valor `null`:

```json
{
  "detail": "Task title cannot be null"
}
```

Cuando el título está vacío o no cumple las restricciones de longitud, FastAPI devuelve un error de validación.

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Tarea actualizada correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | La tarea no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | Los datos enviados no cumplen las validaciones. |
| `500 Internal Server Error` | Error interno durante la actualización. |

### Consideraciones

- La actualización se realiza mediante el método HTTP `PATCH`.
- No es necesario enviar todos los campos de la tarea.
- Los campos omitidos no se modifican.
- La descripción puede establecerse en `null`.
- El título no puede establecerse en `null`.
- El identificador del usuario no se modifica durante la actualización.
- El estado `is_pinned` se administra mediante un endpoint independiente.
- El servicio utiliza `model_dump(exclude_unset=True)` para identificar únicamente los campos proporcionados.
- La fecha `updated_at` se actualiza cuando se modifica el registro.
- La operación se confirma mediante `commit()`.
- Si ocurre una excepción durante la actualización, se realiza un `rollback()`.

---

## 2.6 Eliminar tarea

**Método:** `DELETE`

**Ruta:** `/tasks/{task_id}`

**Autenticación:** Requerida.

### Descripción

Permite eliminar una tarea existente mediante su identificador UUID.

El sistema comprueba que la tarea exista y que pertenezca al usuario autenticado.

La búsqueda utiliza el identificador de la tarea y el identificador del propietario.

Cuando la tarea existe y pertenece al usuario, se elimina el registro de la base de datos y se confirma la transacción.

Si la tarea no existe o pertenece a otra cuenta, se devuelve un error `404 Not Found`.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `task_id` | UUID | Identificador único de la tarea que se desea eliminar. |

### Request

No requiere cuerpo de solicitud.

Ejemplo de URL:

```http
DELETE /tasks/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Response – 200 OK

```json
true
```

### Response – 404 Not Found

Cuando la tarea no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Task not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Tarea eliminada correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | La tarea no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la eliminación. |

### Consideraciones

- La eliminación se realiza mediante el identificador UUID.
- El sistema verifica que la tarea pertenezca al usuario autenticado.
- No se permite eliminar tareas pertenecientes a otras cuentas.
- La respuesta exitosa es un valor booleano `true`.
- La operación se confirma mediante `commit()`.
- Si ocurre una excepción durante el proceso, se realiza un `rollback()`.
- La eliminación afecta al registro de la tarea en la base de datos.

---

## 2.7 Comprobar estado del servicio

**Método:** `GET`

**Ruta:** `/health`

**Autenticación:** No requerida.

### Descripción

Permite comprobar que la aplicación TaskService responde correctamente a las solicitudes HTTP.

Este endpoint devuelve información básica sobre el estado de la aplicación y el nombre del microservicio.

No requiere autenticación, parámetros ni cuerpo de solicitud.

### Request

No requiere headers de autenticación ni cuerpo de solicitud.

### Response – 200 OK

```json
{
  "status": "ok",
  "service": "Task Service"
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
| 1 | `POST` | `/tasks` | Crear una nueva tarea. | Sí |
| 2 | `GET` | `/tasks` | Consultar tareas con paginación. | Sí |
| 3 | `GET` | `/tasks/{task_id}` | Consultar una tarea por identificador. | Sí |
| 4 | `PATCH` | `/tasks/{task_id}/pin` | Fijar o desfijar una tarea. | Sí |
| 5 | `PATCH` | `/tasks/{task_id}` | Actualizar información de una tarea. | Sí |
| 6 | `DELETE` | `/tasks/{task_id}` | Eliminar una tarea. | Sí |
| 7 | `GET` | `/health` | Comprobar el estado del servicio. | No |

---

# 4. Validaciones de entrada

TaskService utiliza Pydantic para validar los datos recibidos en las solicitudes.

Las validaciones se encuentran definidas en los esquemas `TaskCreate`, `TaskUpdate` y `TaskPinUpdate`.

El objetivo es garantizar que la información de las tareas cumpla las condiciones establecidas antes de procesar las operaciones correspondientes.

## 4.1 Creación de tareas

El esquema `TaskCreate` contiene los siguientes campos:

| Campo | Tipo | Obligatorio | Validaciones |
|---|---|---|---|
| `title` | String | Sí | Mínimo 1 y máximo 200 caracteres. |
| `description` | String | No | Permite `null`. Máximo 5000 caracteres. |

### Validación del título

El título debe cumplir las siguientes condiciones:

- Es obligatorio.
- Debe contener al menos un carácter.
- No puede superar los 200 caracteres.
- No puede estar vacío.
- No puede contener únicamente espacios en blanco.
- Se eliminan los espacios al inicio y al final mediante `strip()`.

Ejemplo válido:

```json
{
  "title": "Terminar proyecto de software",
  "description": "Completar las actividades pendientes."
}
```

Ejemplo inválido:

```json
{
  "title": "     ",
  "description": "Completar las actividades pendientes."
}
```

El segundo ejemplo es rechazado porque, después de eliminar los espacios en blanco, el título queda vacío.

### Validación de la descripción

La descripción es opcional y puede cumplir las siguientes condiciones:

- Puede omitirse.
- Puede recibir el valor `null`.
- Puede contener una cadena de texto.
- No puede superar los 5000 caracteres.

## 4.2 Actualización de tareas

El esquema `TaskUpdate` permite modificar parcialmente la información de una tarea.

| Campo | Tipo | Obligatorio | Validaciones |
|---|---|---|---|
| `title` | String o null | No | Si se proporciona un texto, debe tener entre 1 y 200 caracteres y no estar vacío. No permite `null` explícito en la ruta de actualización. |
| `description` | String o null | No | Máximo 5000 caracteres. Permite `null`. |

### Consideraciones sobre los campos

- Los campos omitidos mantienen sus valores actuales.
- El título puede actualizarse mediante una cadena válida.
- El título no puede enviarse explícitamente como `null`.
- La descripción puede actualizarse con un nuevo texto.
- La descripción puede establecerse en `null` para eliminar su contenido.
- Se utiliza `exclude_unset=True` para distinguir los campos enviados de los campos omitidos.

## 4.3 Actualización del estado de fijación

El esquema `TaskPinUpdate` permite modificar el estado de fijación de una tarea.

| Campo | Tipo | Obligatorio | Validaciones |
|---|---|---|---|
| `is_pinned` | Boolean | Sí | Debe contener un valor booleano. |

Los valores disponibles son:

```text
true
false
```

El valor `true` indica que la tarea está fijada.

El valor `false` indica que la tarea no está fijada.

## 4.4 Validación de parámetros de paginación

El endpoint de consulta general utiliza parámetros de consulta para controlar la cantidad de resultados.

| Parámetro | Tipo | Valor predeterminado | Validaciones |
|---|---|---|---|
| `page` | Integer | 1 | Debe ser mayor o igual a 1. |
| `page_size` | Integer | 25 | Debe estar entre 1 y 100. |

Ejemplos de solicitudes válidas:

```http
GET /tasks?page=1&page_size=25
GET /tasks?page=2&page_size=10
GET /tasks?page=3&page_size=50
```

Ejemplos de solicitudes inválidas:

```http
GET /tasks?page=0&page_size=25
GET /tasks?page=1&page_size=0
GET /tasks?page=1&page_size=150
```

Las solicitudes anteriores generan errores `422 Unprocessable Entity`.

## 4.5 Validación de identificadores

Los endpoints que reciben `task_id` utilizan el tipo UUID.

Los identificadores deben tener un formato válido para poder convertirse correctamente al tipo correspondiente.

Ejemplo válido:

```text
a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

Un identificador con formato incorrecto produce una respuesta `422 Unprocessable Entity`.

## 4.6 Validaciones de respuesta

El esquema `TaskResponse` establece la estructura de la información devuelta para una tarea.

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | UUID | Identificador único de la tarea. |
| `user_id` | UUID | Identificador del propietario. |
| `title` | String | Título de la tarea. |
| `description` | String o null | Descripción opcional. |
| `is_pinned` | Boolean | Indica si la tarea está fijada. |
| `created_at` | DateTime | Fecha y hora de creación. |
| `updated_at` | DateTime | Fecha y hora de última actualización. |

El esquema utiliza `ConfigDict(from_attributes=True)` para permitir que Pydantic construya las respuestas directamente a partir de los atributos de los modelos SQLAlchemy.

## 4.7 Consideraciones generales

- Las solicitudes se validan mediante Pydantic antes de ejecutar la lógica de negocio.
- Los campos obligatorios deben estar presentes.
- Los títulos no pueden contener únicamente espacios en blanco.
- Las descripciones son opcionales.
- Los valores de fecha se manejan mediante objetos `datetime`.
- Los identificadores utilizan UUID.
- Los errores de validación producen respuestas `422 Unprocessable Entity`.
- Los campos omitidos durante una actualización no se modifican.

---

# 5. Seguridad

TaskService implementa mecanismos de autenticación y control de acceso para proteger las tareas personales de los usuarios.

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

## 5.4 Protección de tareas por propietario

El servicio implementa aislamiento de información mediante el campo `user_id`.

Cuando se consultan todas las tareas, el repositorio utiliza el identificador del usuario para filtrar los resultados.

En las operaciones individuales se comprueban tanto el identificador de la tarea como el identificador de su propietario.

Esto se aplica en las operaciones de:

- Consulta individual.
- Actualización de información.
- Fijación o desfijación.
- Eliminación.

De esta manera, un usuario no puede modificar ni eliminar directamente las tareas pertenecientes a otra cuenta mediante el conocimiento de su UUID.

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

En las operaciones de creación, actualización, fijación y eliminación:

- Se realizan las modificaciones correspondientes.
- Se utiliza `commit()` para confirmar los cambios.
- En caso de excepción, se utiliza `rollback()` para revertir la transacción.
- Se utiliza `refresh()` cuando es necesario recuperar los valores actualizados del registro.
- Se registran determinados errores mediante el módulo `logging`.

Las operaciones de consulta no realizan modificaciones en los registros.

## 5.7 Consideraciones de seguridad

- Todos los endpoints de administración de tareas requieren autenticación JWT.
- El servicio no recibe el identificador del propietario desde el cuerpo de las solicitudes.
- Las consultas y modificaciones individuales comprueban la propiedad de los registros.
- Los tokens se validan mediante PyJWT.
- La clave secreta se obtiene de la configuración externa.
- No se observa una implementación propia de emisión o renovación de tokens en los archivos compartidos.
- La responsabilidad de este servicio es validar los tokens recibidos y proteger las operaciones relacionadas con las tareas.

---

# 6. Base de datos y configuración

TaskService utiliza SQLAlchemy ORM para interactuar con la base de datos.

La información de las tareas se almacena en la tabla `tasks`.

## 6.1 Modelo Task

El modelo `Task` representa una tarea dentro del sistema.

Nombre de la tabla:

```text
tasks
```

### Estructura de la tabla

| Campo | Tipo de dato | Restricciones | Descripción |
|---|---|---|---|
| `id` | UUID | Primary Key, no nulo | Identificador único de la tarea. |
| `user_id` | UUID | No nulo, indexado | Identificador del propietario de la tarea. |
| `title` | TEXT | No nulo | Título de la tarea. |
| `description` | TEXT | Nullable | Descripción opcional de la tarea. |
| `is_pinned` | BOOLEAN | No nulo, valor predeterminado `false` | Indica si la tarea está fijada. |
| `created_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha y hora de creación. |
| `updated_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha y hora de última actualización. |

### Consideraciones del modelo

- El campo `id` utiliza `uuid4` para generar identificadores únicos.
- El campo `user_id` permite identificar al propietario de cada tarea.
- El campo `title` almacena el título de la tarea.
- El campo `description` permite almacenar una descripción opcional.
- El campo `is_pinned` utiliza un valor booleano.
- El estado inicial de `is_pinned` es `false`.
- El campo `created_at` utiliza `func.now()` para generar automáticamente la fecha de creación.
- El campo `updated_at` utiliza `func.now()` para establecer inicialmente la fecha de modificación.
- Se utiliza `onupdate=func.now()` para actualizar el campo `updated_at` cuando SQLAlchemy modifica el registro.
- Se crea un índice sobre `user_id` para facilitar las consultas por propietario.
- En el modelo compartido no se declara una relación ni una clave foránea hacia la tabla de usuarios.
- El modelo no incluye restricciones `CheckConstraint` adicionales.

Aunque los campos `title` y `description` se almacenan como `TEXT`, las reglas de longitud se establecen mediante los esquemas Pydantic.

## 6.2 Repositorio

El módulo `repositories/task.py` contiene las operaciones de acceso a datos.

Se encarga de interactuar directamente con SQLAlchemy para consultar y modificar los registros de tareas.

Entre sus funciones se encuentran:

| Función | Responsabilidad |
|---|---|
| `create()` | Construir y agregar una nueva tarea a la sesión de base de datos. |
| `get_by_id()` | Buscar una tarea mediante su UUID y propietario. |
| `get_all()` | Consultar las tareas de un usuario aplicando paginación y ordenamiento. |
| `update()` | Modificar los campos proporcionados de una tarea existente. |
| `delete()` | Eliminar un registro existente. |
| `set_pinned()` | Modificar el estado de fijación de una tarea. |

### Consulta de tareas

El repositorio utiliza los siguientes criterios de ordenamiento:

1. `is_pinned` de forma descendente.
2. `created_at` de forma descendente.
3. `id` de forma descendente.

Esto permite mostrar primero las tareas fijadas y después las más recientes.

La consulta también utiliza:

- `offset()` para determinar desde qué registro comenzar.
- `limit()` para establecer la cantidad máxima de resultados.

El repositorio obtiene el total de tareas mediante una consulta `COUNT`, utilizando ese resultado para calcular posteriormente la paginación.

## 6.3 Servicio de negocio

El módulo `services/task.py` contiene la lógica de negocio del microservicio.

Se encarga de coordinar las operaciones entre las rutas y el repositorio.

Sus responsabilidades son:

| Función | Responsabilidad |
|---|---|
| `create_task()` | Crear una tarea, confirmar la transacción y recuperar el registro actualizado. |
| `get_task_by_id()` | Obtener una tarea mediante su UUID y propietario. |
| `get_tasks()` | Consultar tareas y construir la respuesta con información de paginación. |
| `update_task()` | Obtener una tarea, modificar sus campos y confirmar los cambios. |
| `delete_task()` | Comprobar la propiedad de una tarea y eliminarla. |
| `set_task_pinned()` | Modificar el estado de fijación de una tarea. |

El servicio también incorpora:

- Manejo de transacciones mediante `commit()` y `rollback()`.
- Recuperación de registros actualizados mediante `refresh()`.
- Registro de determinados eventos y excepciones mediante `logging`.
- Cálculo del total de páginas utilizando `ceil()`.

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
| `title` | Task Service |
| `description` | A service for managing user tasks. |
| `version` | 1.0.0 |
| `debug` | Valor obtenido de `settings.debug`. |

El router de tareas se registra mediante:

```python
app.include_router(task_router)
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

TaskService proporciona la funcionalidad de administración de tareas dentro de la plataforma Nootra.

Su responsabilidad principal es permitir que los usuarios organicen sus actividades y pendientes mediante tareas independientes asociadas a sus cuentas.

Las funcionalidades implementadas permiten:

- Crear tareas con título y descripción opcional.
- Consultar las tareas pertenecientes al usuario autenticado.
- Obtener una tarea específica mediante su identificador UUID.
- Actualizar parcialmente la información de una tarea.
- Fijar tareas importantes.
- Desfijar tareas cuando dejan de ser prioritarias.
- Eliminar tareas existentes.
- Ordenar las tareas fijadas antes que las normales.
- Consultar los registros utilizando paginación.
- Mantener separados los registros de cada usuario.
- Validar la información mediante Pydantic.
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

TaskService forma parte de la arquitectura de microservicios de Nootra y proporciona un componente independiente para la organización y administración de las tareas personales de los usuarios.