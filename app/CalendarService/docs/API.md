# CalendarService – Documentación de API

## 1. Descripción general

CalendarService es el microservicio encargado de gestionar los eventos y actividades programadas de los usuarios dentro de Nootra.

Permite crear, consultar, actualizar y eliminar eventos, así como administrar su estado de finalización.

Cada evento está asociado al identificador único del usuario autenticado, lo que permite mantener separada la información de cada cuenta.

El servicio permite registrar información como el título, descripción, prioridad, color, fecha y hora de inicio, fecha y hora de finalización y si el evento corresponde a una actividad de día completo.

También incorpora mecanismos para identificar automáticamente si un evento está pendiente, completado o expirado, tomando como referencia su fecha de finalización y su estado de completado.

Además, permite filtrar los eventos por estado, prioridad y rango de fechas, facilitando la consulta y organización de las actividades del usuario.

El servicio utiliza SQLAlchemy para interactuar con la base de datos, Pydantic para validar los datos recibidos y JSON Web Tokens (JWT) para autenticar las solicitudes.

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
/calendar/events
```

Los endpoints disponibles para la administración de eventos son:

```text
POST   /calendar/events/
GET    /calendar/events/
GET    /calendar/events/{event_id}
PUT    /calendar/events/{event_id}
DELETE /calendar/events/{event_id}
PATCH  /calendar/events/{event_id}/complete
PATCH  /calendar/events/{event_id}/uncomplete
```

El servicio también dispone de un endpoint para comprobar su estado:

```text
GET /health
```

**Nota:** El archivo `main.py` registra directamente el router de eventos, sin agregar un prefijo global `/api`.

Las rutas de colección utilizan una barra diagonal final (`/`).

### 1.3 Información de la aplicación

| Propiedad | Valor |
|---|---|
| Nombre | Valor configurado mediante `app_name`. |
| Versión | 1.0.0 |
| Descripción | Calendar Service for managing scheduled events. |
| Framework | FastAPI |
| Etiqueta de endpoints | Calendar Events |

El nombre de la aplicación se obtiene mediante la configuración del servicio.

### 1.4 Autenticación

Todos los endpoints relacionados con la administración de eventos requieren un token JWT válido.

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
| `application/json` | Envío y recepción de información de los eventos. |

### 1.6 Consideraciones sobre los ejemplos

Los identificadores UUID, fechas, horarios, títulos, descripciones y tokens incluidos en los ejemplos son ilustrativos.

Representan la estructura de los datos y no valores reales generados durante una ejecución del servicio.

Las fechas de los ejemplos utilizan el formato ISO 8601 e incluyen información de zona horaria.

El servicio convierte las fechas recibidas a UTC antes de almacenarlas.

---

# 2. Endpoints

## 2.1 Crear evento

**Método:** `POST`

**Ruta:** `/calendar/events/`

**Autenticación:** Requerida.

### Descripción

Permite crear un nuevo evento asociado al usuario autenticado.

El usuario debe proporcionar un título, una fecha y hora de inicio y una fecha y hora de finalización.

También puede proporcionar una descripción opcional, seleccionar una prioridad, asignar un color y determinar si el evento corresponde a una actividad de día completo.

El sistema valida los datos recibidos y comprueba que las fechas incluyan información de zona horaria.

Posteriormente, las fechas se convierten a UTC para mantener un formato uniforme en el almacenamiento.

También se verifica que la fecha de finalización no sea anterior a la fecha de inicio.

Una vez validados los datos, el servicio crea un registro en la tabla `events`, genera un identificador UUID y lo relaciona con el usuario autenticado mediante el campo `user_id`.

Finalmente, guarda los cambios en la base de datos y devuelve la información del evento creado, incluyendo su estado calculado.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Request

```json
{
  "title": "Reunión de proyecto Nootra",
  "description": "Revisar los avances de los microservicios.",
  "priority": "high",
  "color": "blue",
  "start_datetime": "2026-12-05T09:00:00-07:00",
  "end_datetime": "2026-12-05T10:00:00-07:00",
  "all_day": false
}
```

También es posible crear un evento utilizando los valores predeterminados para prioridad, color y día completo:

```json
{
  "title": "Entregar actividad de programación",
  "start_datetime": "2026-12-06T14:00:00-07:00",
  "end_datetime": "2026-12-06T15:00:00-07:00"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `title` | Obligatorio. Mínimo 1 y máximo 150 caracteres. |
| `title` | No puede estar vacío ni contener únicamente espacios en blanco. |
| `title` | Se eliminan los espacios en blanco al principio y al final mediante `strip()`. |
| `description` | Opcional. Permite valores `null`. |
| `priority` | Opcional. Valor predeterminado: `medium`. |
| `color` | Opcional. Valor predeterminado: `blue`. |
| `start_datetime` | Obligatorio. Debe contener información de zona horaria. |
| `end_datetime` | Obligatorio. Debe contener información de zona horaria. |
| `end_datetime` | No puede ser anterior a `start_datetime`. |
| `all_day` | Opcional. Valor predeterminado: `false`. |

### Prioridades disponibles

```text
low
medium
high
urgent
```

### Colores disponibles

```text
yellow
green
red
pink
blue
purple
orange
```

### Ejemplo de conversión de fechas

El servicio convierte las fechas recibidas a UTC.

Por ejemplo, la siguiente fecha:

```text
2026-12-05T09:00:00-07:00
```

Se convierte a:

```text
2026-12-05T16:00:00Z
```

El identificador del usuario no se recibe en el cuerpo de la solicitud. Se obtiene automáticamente a partir del token JWT.

Los campos `is_completed` y `completed_at` tampoco se reciben durante la creación. El evento se crea inicialmente como no completado.

### Response – 201 Created

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Reunión de proyecto Nootra",
  "description": "Revisar los avances de los microservicios.",
  "priority": "high",
  "color": "blue",
  "start_datetime": "2026-12-05T16:00:00Z",
  "end_datetime": "2026-12-05T17:00:00Z",
  "all_day": false,
  "is_completed": false,
  "completed_at": null,
  "created_at": "2026-12-03T23:30:00Z",
  "updated_at": "2026-12-03T23:30:00Z",
  "status": "pending"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `201 Created` | Evento creado correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | Los datos enviados no cumplen las validaciones o las fechas no son válidas. |
| `500 Internal Server Error` | Error interno durante la creación del evento. |

### Consideraciones

- Cada evento recibe un UUID como identificador.
- El evento queda asociado al usuario autenticado.
- La prioridad predeterminada es `medium`.
- El color predeterminado es `blue`.
- El atributo `all_day` se establece inicialmente en `false`.
- El atributo `is_completed` se establece inicialmente en `false`.
- El atributo `completed_at` se establece inicialmente en `null`.
- Las fechas deben incluir información de zona horaria.
- Las fechas se convierten a UTC antes de almacenarse.
- La fecha `created_at` se genera automáticamente.
- La fecha `updated_at` se genera inicialmente con la fecha y hora actuales en UTC.
- El estado del evento se calcula antes de construir la respuesta.
- El servicio realiza un `commit()` para guardar la operación.
- Después de guardar, ejecuta `refresh()` para recuperar los valores actualizados del registro.
- Si ocurre un error durante la creación, se realiza un `rollback()`.

---

## 2.2 Obtener eventos

**Método:** `GET`

**Ruta:** `/calendar/events/`

**Autenticación:** Requerida.

### Descripción

Permite consultar los eventos pertenecientes al usuario autenticado.

El sistema obtiene el identificador del usuario a partir del token JWT y realiza una consulta en la tabla `events`.

La consulta filtra los registros utilizando el campo `user_id`, evitando que el usuario pueda consultar eventos pertenecientes a otras cuentas.

El endpoint permite aplicar filtros opcionales para obtener eventos según:

- Estado del evento.
- Prioridad.
- Fecha mínima de inicio.
- Fecha máxima de inicio.

Los resultados se ordenan por fecha de inicio de forma ascendente, mostrando primero los eventos más próximos según su fecha programada.

Si el usuario no tiene eventos registrados que cumplan los filtros, el servicio devuelve una lista vacía.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de consulta

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `status` | String | No | Permite filtrar por estado del evento. |
| `priority` | String | No | Permite filtrar por prioridad. |
| `start_date_from` | DateTime | No | Fecha mínima de inicio de los eventos. |
| `start_date_to` | DateTime | No | Fecha máxima de inicio de los eventos. |

### Valores permitidos para status

```text
pending
completed
expired
```

### Valores permitidos para priority

```text
low
medium
high
urgent
```

### Ejemplo de solicitud

Consultar todos los eventos:

```http
GET /calendar/events/
```

Consultar solamente eventos pendientes:

```http
GET /calendar/events/?status=pending
```

Consultar eventos de prioridad alta:

```http
GET /calendar/events/?priority=high
```

Consultar eventos entre dos fechas:

```http
GET /calendar/events/?start_date_from=2026-12-01T00:00:00Z&start_date_to=2026-12-31T23:59:59Z
```

Combinar varios filtros:

```http
GET /calendar/events/?status=pending&priority=high&start_date_from=2026-12-01T00:00:00Z&start_date_to=2026-12-31T23:59:59Z
```

### Validaciones

| Parámetro | Regla |
|---|---|
| `status` | Si se proporciona, debe ser `pending`, `completed` o `expired`. |
| `priority` | Si se proporciona, debe ser `low`, `medium`, `high` o `urgent`. |
| `start_date_from` | Si se proporciona, debe incluir información de zona horaria. |
| `start_date_to` | Si se proporciona, debe incluir información de zona horaria. |
| Rango de fechas | `start_date_to` no puede ser anterior a `start_date_from`. |

Las fechas recibidas se convierten a UTC antes de ejecutar la consulta.

Los parámetros de fecha se aplican sobre el campo `start_datetime` de los eventos.

Los filtros de fechas incluyen los límites establecidos:

- `start_date_from` utiliza una comparación mayor o igual.
- `start_date_to` utiliza una comparación menor o igual.

### Response – 200 OK

```json
[
  {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "title": "Reunión de proyecto Nootra",
    "description": "Revisar los avances de los microservicios.",
    "priority": "high",
    "color": "blue",
    "start_datetime": "2026-12-05T16:00:00Z",
    "end_datetime": "2026-12-05T17:00:00Z",
    "all_day": false,
    "is_completed": false,
    "completed_at": null,
    "created_at": "2026-12-03T23:30:00Z",
    "updated_at": "2026-12-03T23:30:00Z",
    "status": "pending"
  },
  {
    "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
    "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "title": "Entregar actividad de programación",
    "description": "Finalizar el ejercicio de desarrollo.",
    "priority": "medium",
    "color": "green",
    "start_datetime": "2026-12-06T21:00:00Z",
    "end_datetime": "2026-12-06T22:00:00Z",
    "all_day": false,
    "is_completed": false,
    "completed_at": null,
    "created_at": "2026-12-03T23:45:00Z",
    "updated_at": "2026-12-03T23:45:00Z",
    "status": "pending"
  }
]
```

Cuando el usuario no tiene eventos registrados o ninguno coincide con los filtros:

```json
[]
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Eventos obtenidos correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | Los filtros enviados no cumplen las validaciones o las fechas no son válidas. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- Solamente se consultan los eventos del usuario autenticado.
- Los filtros son opcionales y pueden combinarse.
- Los eventos se ordenan por `start_datetime` de forma ascendente.
- Los filtros de fecha se aplican sobre la fecha de inicio del evento.
- Las fechas se normalizan a UTC.
- Si no existen resultados, se devuelve una lista vacía.
- Actualmente no se implementa paginación en este endpoint.
- El estado de cada evento se calcula dinámicamente al construir la respuesta.
- Los eventos completados se consideran `completed`, incluso cuando su fecha de finalización ya pasó.
- Los eventos no completados cuya fecha de finalización ya pasó se consideran `expired`.

---

## 2.3 Obtener evento por identificador

**Método:** `GET`

**Ruta:** `/calendar/events/{event_id}`

**Autenticación:** Requerida.

### Descripción

Permite consultar un evento específico mediante su identificador UUID.

El sistema recibe el identificador a través del parámetro de ruta `event_id` y busca el registro correspondiente en la base de datos.

La búsqueda utiliza dos condiciones:

- El identificador único del evento (`id`).
- El identificador del propietario (`user_id`).

Esto permite comprobar que el evento exista y que pertenezca al usuario autenticado.

Si el evento existe y pertenece al usuario, se devuelve su información completa, incluyendo el estado calculado dinámicamente.

Cuando no se encuentra un registro que cumpla ambas condiciones, el servicio devuelve un error `404 Not Found`.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `event_id` | UUID | Identificador único del evento que se desea consultar. |

### Request

No requiere cuerpo de solicitud.

Ejemplo de URL:

```http
GET /calendar/events/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Reunión de proyecto Nootra",
  "description": "Revisar los avances de los microservicios.",
  "priority": "high",
  "color": "blue",
  "start_datetime": "2026-12-05T16:00:00Z",
  "end_datetime": "2026-12-05T17:00:00Z",
  "all_day": false,
  "is_completed": false,
  "completed_at": null,
  "created_at": "2026-12-03T23:30:00Z",
  "updated_at": "2026-12-03T23:30:00Z",
  "status": "pending"
}
```

### Response – 404 Not Found

Cuando el evento no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Event not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Evento obtenido correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | El evento no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- La búsqueda se realiza mediante el identificador UUID.
- Se verifica que el evento pertenezca al usuario autenticado.
- No es posible consultar directamente un evento perteneciente a otra cuenta.
- La consulta no modifica los registros almacenados.
- El estado se calcula antes de generar la respuesta.
- Si el evento no existe o pertenece a otro usuario, se devuelve el mismo mensaje de error.

---

## 2.4 Actualizar evento

**Método:** `PUT`

**Ruta:** `/calendar/events/{event_id}`

**Autenticación:** Requerida.

### Descripción

Permite actualizar la información de un evento existente.

El usuario puede proporcionar uno o varios campos para modificar el evento, sin necesidad de enviar nuevamente todos sus datos.

El sistema busca el evento mediante su identificador UUID y comprueba que pertenezca al usuario autenticado.

Los campos que no se proporcionan en la solicitud conservan sus valores actuales.

Se validan los valores recibidos y se comprueba que las fechas de inicio y finalización mantengan un rango válido, considerando tanto los nuevos valores como las fechas que permanecen sin cambios.

Los campos obligatorios del evento no pueden actualizarse utilizando valores `null`.

La descripción sí puede establecerse en `null` para eliminar su contenido.

Una vez realizadas las modificaciones, el sistema guarda los cambios en la base de datos y devuelve la información actualizada del evento.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `event_id` | UUID | Identificador único del evento que se desea modificar. |

### Request

Ejemplo para actualizar el título, descripción y prioridad:

```json
{
  "title": "Reunión general de Nootra",
  "description": "Revisar los avances finales del proyecto.",
  "priority": "urgent"
}
```

Ejemplo para modificar solamente la prioridad:

```json
{
  "priority": "high"
}
```

Ejemplo para cambiar las fechas:

```json
{
  "start_datetime": "2026-12-05T10:00:00-07:00",
  "end_datetime": "2026-12-05T11:30:00-07:00"
}
```

Ejemplo para actualizar el color y establecer el evento como actividad de día completo:

```json
{
  "color": "green",
  "all_day": true
}
```

Ejemplo para eliminar la descripción existente:

```json
{
  "description": null
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `title` | Opcional. Si se proporciona, debe contener entre 1 y 150 caracteres. |
| `title` | No puede estar vacío ni contener únicamente espacios en blanco. |
| `description` | Opcional. Permite valores `null`. |
| `priority` | Opcional. Debe ser `low`, `medium`, `high` o `urgent`. |
| `color` | Opcional. Debe ser uno de los siete colores permitidos. |
| `start_datetime` | Opcional. Si se proporciona, debe incluir información de zona horaria. |
| `end_datetime` | Opcional. Si se proporciona, debe incluir información de zona horaria. |
| `all_day` | Opcional. Debe ser un valor booleano. |
| Rango de fechas | La fecha de finalización no puede ser anterior a la fecha de inicio. |

### Campos que no permiten null

Los siguientes campos no pueden establecerse en `null`:

- `title`
- `priority`
- `color`
- `start_datetime`
- `end_datetime`
- `all_day`

Si alguno de estos campos se proporciona explícitamente con valor `null`, el servicio devuelve un error `422 Unprocessable Entity`.

### Comportamiento de los campos

| Situación | Comportamiento |
|---|---|
| Campo omitido | Conserva el valor actual. |
| `title` con texto válido | Actualiza el título. |
| `title` con espacios en blanco | Genera un error de validación. |
| `title` con valor `null` | Genera un error `422`. |
| `description` con texto | Actualiza la descripción. |
| `description` con valor `null` | Elimina el contenido de la descripción. |
| `priority` con valor válido | Actualiza la prioridad. |
| `priority` con valor `null` | Genera un error `422`. |
| `color` con valor válido | Actualiza el color. |
| `color` con valor `null` | Genera un error `422`. |
| `start_datetime` o `end_datetime` | Actualiza la fecha correspondiente después de convertirla a UTC. |
| `start_datetime` o `end_datetime` con valor `null` | Genera un error `422`. |
| `all_day` con valor booleano | Actualiza el indicador de día completo. |
| `all_day` con valor `null` | Genera un error `422`. |

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Reunión general de Nootra",
  "description": "Revisar los avances finales del proyecto.",
  "priority": "urgent",
  "color": "blue",
  "start_datetime": "2026-12-05T16:00:00Z",
  "end_datetime": "2026-12-05T17:00:00Z",
  "all_day": false,
  "is_completed": false,
  "completed_at": null,
  "created_at": "2026-12-03T23:30:00Z",
  "updated_at": "2026-12-04T00:15:00Z",
  "status": "pending"
}
```

### Response – 404 Not Found

Cuando el evento no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Event not found"
}
```

### Response – 422 Unprocessable Entity

Cuando se proporciona un rango de fechas incorrecto:

```json
{
  "detail": "End datetime cannot precede start datetime"
}
```

Cuando se intenta establecer un campo obligatorio como `null`:

```json
{
  "detail": "title cannot be null"
}
```

El mensaje cambia dependiendo del campo que incumpla la validación.

Cuando se intenta actualizar el evento sin proporcionar ningún campo:

```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": [
        "body"
      ],
      "msg": "Value error, At least one field must be provided"
    }
  ]
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Evento actualizado correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | El evento no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | Los datos enviados no cumplen las validaciones o el rango de fechas es incorrecto. |
| `500 Internal Server Error` | Error interno durante la actualización. |

### Consideraciones

- El endpoint utiliza el método HTTP `PUT`.
- La implementación permite modificar únicamente los campos enviados.
- Los campos omitidos conservan sus valores actuales.
- La descripción puede establecerse en `null`.
- Los campos obligatorios no pueden establecerse en `null`.
- Las fechas deben incluir información de zona horaria.
- Las fechas se convierten a UTC.
- El servicio valida el rango completo de fechas, incluyendo los valores que no se modifican.
- El estado `is_completed` no se modifica mediante este endpoint.
- El campo `completed_at` tampoco se modifica mediante este endpoint.
- La fecha `updated_at` se actualiza durante la modificación.
- La operación se confirma mediante `commit()`.
- Después de guardar, se utiliza `refresh()` para recuperar los valores actualizados.
- Si ocurre una excepción durante el proceso, se realiza un `rollback()`.

---

## 2.5 Eliminar evento

**Método:** `DELETE`

**Ruta:** `/calendar/events/{event_id}`

**Autenticación:** Requerida.

### Descripción

Permite eliminar un evento existente mediante su identificador UUID.

El sistema comprueba que el evento exista y que pertenezca al usuario autenticado.

La búsqueda utiliza el identificador del evento y el identificador del propietario.

Cuando el evento existe y pertenece al usuario, se elimina el registro de la base de datos y se confirma la transacción.

Si el evento no existe o pertenece a otra cuenta, se devuelve un error `404 Not Found`.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `event_id` | UUID | Identificador único del evento que se desea eliminar. |

### Request

No requiere cuerpo de solicitud.

Ejemplo de URL:

```http
DELETE /calendar/events/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Response – 200 OK

```json
{
  "message": "Event deleted successfully"
}
```

### Response – 404 Not Found

Cuando el evento no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Event not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Evento eliminado correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | El evento no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la eliminación. |

### Consideraciones

- La eliminación se realiza mediante el identificador UUID.
- El sistema verifica que el evento pertenezca al usuario autenticado.
- No se permite eliminar eventos pertenecientes a otras cuentas.
- La respuesta exitosa contiene un objeto JSON con un mensaje.
- La operación se confirma mediante `commit()`.
- Si ocurre una excepción durante el proceso, se realiza un `rollback()`.

---

## 2.6 Marcar evento como completado

**Método:** `PATCH`

**Ruta:** `/calendar/events/{event_id}/complete`

**Autenticación:** Requerida.

### Descripción

Permite marcar un evento como completado.

El sistema recibe el identificador UUID del evento y comprueba que pertenezca al usuario autenticado.

Cuando el evento existe, se actualizan los siguientes campos:

- `is_completed`: se establece en `true`.
- `completed_at`: se establece con la fecha y hora actuales en UTC.

Posteriormente, se guardan los cambios en la base de datos y se devuelve la información actualizada del evento.

El estado del evento se calcula como `completed`, independientemente de que su fecha de finalización ya haya pasado.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `event_id` | UUID | Identificador único del evento que se desea marcar como completado. |

### Request

No requiere cuerpo de solicitud.

Ejemplo de URL:

```http
PATCH /calendar/events/a1b2c3d4-e5f6-7890-abcd-ef1234567890/complete
```

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Reunión de proyecto Nootra",
  "description": "Revisar los avances de los microservicios.",
  "priority": "high",
  "color": "blue",
  "start_datetime": "2026-12-05T16:00:00Z",
  "end_datetime": "2026-12-05T17:00:00Z",
  "all_day": false,
  "is_completed": true,
  "completed_at": "2026-12-04T00:30:00Z",
  "created_at": "2026-12-03T23:30:00Z",
  "updated_at": "2026-12-04T00:30:00Z",
  "status": "completed"
}
```

### Response – 404 Not Found

Cuando el evento no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Event not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Evento marcado como completado correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | El evento no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la actualización del evento. |

### Consideraciones

- No requiere cuerpo de solicitud.
- El evento debe pertenecer al usuario autenticado.
- El campo `is_completed` se establece en `true`.
- El campo `completed_at` registra la fecha y hora actuales en UTC.
- El campo `updated_at` se actualiza durante la operación.
- El servicio confirma la transacción mediante `commit()`.
- Después de guardar, utiliza `refresh()` para recuperar los valores actualizados.
- El estado devuelto será `completed`.
- Los eventos completados conservan dicho estado aunque su fecha de finalización haya pasado.
- Si el evento ya estaba completado, la operación vuelve a establecer la fecha de finalización como la fecha y hora actuales.

---

## 2.7 Desmarcar evento como completado

**Método:** `PATCH`

**Ruta:** `/calendar/events/{event_id}/uncomplete`

**Autenticación:** Requerida.

### Descripción

Permite desmarcar un evento que anteriormente fue marcado como completado.

El sistema recibe el identificador UUID del evento y comprueba que pertenezca al usuario autenticado.

Cuando el evento existe, se actualizan los siguientes campos:

- `is_completed`: se establece en `false`.
- `completed_at`: se establece en `null`.

Posteriormente, se guardan los cambios en la base de datos y se devuelve la información actualizada del evento.

El estado se vuelve a calcular según la fecha de finalización del evento.

Por lo tanto, después de desmarcar un evento, su estado puede ser `pending` o `expired`, dependiendo de su fecha de finalización.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `event_id` | UUID | Identificador único del evento que se desea desmarcar como completado. |

### Request

No requiere cuerpo de solicitud.

Ejemplo de URL:

```http
PATCH /calendar/events/a1b2c3d4-e5f6-7890-abcd-ef1234567890/uncomplete
```

### Response – 200 OK

Ejemplo cuando el evento todavía no ha expirado:

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "title": "Reunión de proyecto Nootra",
  "description": "Revisar los avances de los microservicios.",
  "priority": "high",
  "color": "blue",
  "start_datetime": "2026-12-05T16:00:00Z",
  "end_datetime": "2026-12-05T17:00:00Z",
  "all_day": false,
  "is_completed": false,
  "completed_at": null,
  "created_at": "2026-12-03T23:30:00Z",
  "updated_at": "2026-12-04T00:45:00Z",
  "status": "pending"
}
```

Si el evento ya superó su fecha de finalización, la respuesta tendrá:

```json
{
  "is_completed": false,
  "completed_at": null,
  "status": "expired"
}
```

Los demás campos del evento se mantienen en la respuesta.

### Response – 404 Not Found

Cuando el evento no existe o no pertenece al usuario autenticado:

```json
{
  "detail": "Event not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Evento desmarcado como completado correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | El evento no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la actualización del evento. |

### Consideraciones

- No requiere cuerpo de solicitud.
- El evento debe pertenecer al usuario autenticado.
- El campo `is_completed` se establece en `false`.
- El campo `completed_at` se establece en `null`.
- El campo `updated_at` se actualiza durante la operación.
- El servicio confirma la transacción mediante `commit()`.
- Después de guardar, utiliza `refresh()` para recuperar los valores actualizados.
- Si la fecha de finalización todavía no ha pasado, el estado será `pending`.
- Si la fecha de finalización ya pasó, el estado será `expired`.
- Si ocurre una excepción durante el proceso, se realiza un `rollback()`.

---

## 2.8 Comprobar estado del servicio

**Método:** `GET`

**Ruta:** `/health`

**Autenticación:** No requerida.

### Descripción

Permite comprobar que la aplicación CalendarService responde correctamente a las solicitudes HTTP.

Este endpoint devuelve información básica sobre el estado de la aplicación y el nombre configurado para el microservicio.

No requiere autenticación, parámetros ni cuerpo de solicitud.

### Request

No requiere headers de autenticación ni cuerpo de solicitud.

### Response – 200 OK

```json
{
  "status": "ok",
  "service": "Calendar Service"
}
```

El valor de `service` depende de la configuración `app_name`.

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
| 1 | `POST` | `/calendar/events/` | Crear un evento. | Sí |
| 2 | `GET` | `/calendar/events/` | Consultar eventos con filtros opcionales. | Sí |
| 3 | `GET` | `/calendar/events/{event_id}` | Consultar un evento por identificador. | Sí |
| 4 | `PUT` | `/calendar/events/{event_id}` | Actualizar información de un evento. | Sí |
| 5 | `DELETE` | `/calendar/events/{event_id}` | Eliminar un evento. | Sí |
| 6 | `PATCH` | `/calendar/events/{event_id}/complete` | Marcar un evento como completado. | Sí |
| 7 | `PATCH` | `/calendar/events/{event_id}/uncomplete` | Desmarcar un evento como completado. | Sí |
| 8 | `GET` | `/health` | Comprobar el estado del servicio. | No |

---

# 4. Validaciones de entrada

CalendarService utiliza Pydantic para validar los datos recibidos en las solicitudes.

Las validaciones se encuentran definidas principalmente en los esquemas `EventCreate` y `EventUpdate`.

Además, el sistema implementa validaciones adicionales en las rutas y en la lógica de negocio para garantizar la integridad de los eventos.

## 4.1 Creación de eventos

El esquema `EventCreate` contiene los siguientes campos:

| Campo | Tipo | Obligatorio | Valor predeterminado | Validaciones |
|---|---|---|---|---|
| `title` | String | Sí | Ninguno | Mínimo 1 y máximo 150 caracteres. |
| `description` | String o null | No | `null` | Sin límite explícito de longitud en el esquema. |
| `priority` | Literal | No | `medium` | Debe ser uno de los valores permitidos. |
| `color` | Literal | No | `blue` | Debe ser uno de los colores permitidos. |
| `start_datetime` | DateTime | Sí | Ninguno | Debe incluir información de zona horaria. |
| `end_datetime` | DateTime | Sí | Ninguno | Debe incluir información de zona horaria y no ser anterior al inicio. |
| `all_day` | Boolean | No | `false` | Debe ser un valor booleano. |

### Validación del título

El título debe cumplir las siguientes condiciones:

- Es obligatorio.
- Debe contener al menos un carácter.
- No puede superar los 150 caracteres.
- No puede estar vacío.
- No puede contener únicamente espacios en blanco.
- Se eliminan los espacios al inicio y al final mediante `strip()`.

Ejemplo válido:

```json
{
  "title": "Reunión de equipo"
}
```

Ejemplo inválido:

```json
{
  "title": "      "
}
```

El segundo ejemplo es rechazado porque, después de eliminar los espacios en blanco, el título queda vacío.

### Validación de prioridad

El campo `priority` utiliza un tipo `Literal` para restringir los valores disponibles.

| Prioridad | Valor |
|---|---|
| Baja | `low` |
| Media | `medium` |
| Alta | `high` |
| Urgente | `urgent` |

Si no se proporciona una prioridad, se utiliza `medium`.

### Validación de colores

El campo `color` también utiliza un tipo `Literal`.

Los colores permitidos son:

```text
yellow
green
red
pink
blue
purple
orange
```

Si no se proporciona un color, se utiliza `blue`.

### Validación de fechas

Los campos `start_datetime` y `end_datetime` deben incluir información de zona horaria.

Ejemplo válido:

```text
2026-12-05T09:00:00-07:00
```

Ejemplo inválido:

```text
2026-12-05T09:00:00
```

La segunda fecha no contiene información de zona horaria.

El sistema convierte las fechas válidas a UTC antes de utilizarlas.

También comprueba que:

```text
end_datetime >= start_datetime
```

Si la fecha de finalización es anterior a la fecha de inicio, la solicitud es rechazada.

## 4.2 Actualización de eventos

El esquema `EventUpdate` permite modificar parcialmente la información de un evento.

| Campo | Tipo | Obligatorio | Validaciones |
|---|---|---|---|
| `title` | String o null | No | Si se proporciona un texto, debe tener entre 1 y 150 caracteres y no estar vacío. No permite `null` explícito en la operación de actualización. |
| `description` | String o null | No | Permite `null`. Sin límite explícito de longitud en el esquema. |
| `priority` | Literal o null | No | Debe ser uno de los valores permitidos y no puede establecerse como `null`. |
| `color` | Literal o null | No | Debe ser uno de los colores permitidos y no puede establecerse como `null`. |
| `start_datetime` | DateTime o null | No | Debe incluir zona horaria y no puede establecerse como `null`. |
| `end_datetime` | DateTime o null | No | Debe incluir zona horaria y no puede establecerse como `null`. |
| `all_day` | Boolean o null | No | Debe ser booleano y no puede establecerse como `null`. |

### Comportamiento de los campos

- Los campos omitidos conservan sus valores actuales.
- El título puede modificarse mediante una cadena válida.
- La descripción puede establecerse en `null`.
- La prioridad puede cambiarse por otro valor permitido.
- El color puede modificarse por otro color permitido.
- Las fechas pueden modificarse siempre que incluyan zona horaria.
- El indicador `all_day` puede cambiarse entre `true` y `false`.
- No se permite enviar valores `null` para los campos obligatorios del evento.

### Validación de solicitudes vacías

El esquema comprueba que se proporcione al menos un campo para actualizar.

Por lo tanto, no se permite enviar un objeto vacío:

```json
{}
```

Esta solicitud genera un error de validación.

### Validación del rango de fechas

El sistema comprueba que la fecha de finalización no sea anterior a la fecha de inicio.

Esta validación considera tanto los valores nuevos como los valores actuales que permanecen sin cambios.

Por ejemplo, si se modifica únicamente `start_datetime`, el servicio también comprueba que la nueva fecha de inicio no sea posterior a la fecha de finalización que ya estaba almacenada.

## 4.3 Validación de filtros de consulta

El endpoint de consulta general permite filtrar eventos mediante los siguientes parámetros:

| Parámetro | Tipo | Validaciones |
|---|---|---|
| `status` | Literal | `pending`, `completed` o `expired`. |
| `priority` | Literal | `low`, `medium`, `high` o `urgent`. |
| `start_date_from` | DateTime | Debe incluir información de zona horaria. |
| `start_date_to` | DateTime | Debe incluir información de zona horaria. |

Las fechas se convierten a UTC antes de realizar la consulta.

También se comprueba que la fecha máxima no sea anterior a la fecha mínima.

Ejemplo inválido:

```http
GET /calendar/events/?start_date_from=2026-12-10T00:00:00Z&start_date_to=2026-12-01T00:00:00Z
```

Respuesta:

```json
{
  "detail": "start_date_to cannot precede start_date_from"
}
```

## 4.4 Validaciones de respuesta

El esquema `EventResponse` define la estructura de los datos devueltos por los endpoints.

| Campo | Tipo | Descripción |
|---|---|---|
| `id` | UUID | Identificador único del evento. |
| `user_id` | UUID | Identificador del propietario. |
| `title` | String | Título del evento. |
| `description` | String o null | Descripción opcional. |
| `priority` | Literal | Prioridad del evento. |
| `color` | Literal | Color asignado al evento. |
| `start_datetime` | DateTime | Fecha y hora de inicio. |
| `end_datetime` | DateTime | Fecha y hora de finalización. |
| `all_day` | Boolean | Indica si es una actividad de día completo. |
| `is_completed` | Boolean | Indica si el evento fue marcado como completado. |
| `completed_at` | DateTime o null | Fecha y hora en que se completó el evento. |
| `created_at` | DateTime | Fecha y hora de creación. |
| `updated_at` | DateTime | Fecha y hora de última actualización. |
| `status` | Literal | Estado calculado del evento. |

El esquema utiliza `ConfigDict(from_attributes=True)` para permitir la construcción de respuestas a partir de atributos de los modelos SQLAlchemy.

El servicio prepara los datos del modelo y agrega el campo `status` antes de construir la respuesta.

## 4.5 Validaciones en la base de datos

Además de las validaciones de Pydantic, el modelo `Event` implementa restricciones mediante `CheckConstraint`.

Se establecen las siguientes condiciones:

| Restricción | Descripción |
|---|---|
| `ck_events_priority` | Impide almacenar prioridades diferentes de `low`, `medium`, `high` y `urgent`. |
| `ck_events_color` | Limita los colores a los siete valores permitidos. |
| `ck_events_datetime_range` | Impide almacenar eventos cuya fecha de finalización sea anterior a la fecha de inicio. |

Estas restricciones agregan una segunda capa de validación directamente en la base de datos.

## 4.6 Consideraciones generales

- Los datos de entrada se validan mediante Pydantic.
- Los títulos no pueden contener únicamente espacios en blanco.
- Las fechas deben incluir información de zona horaria.
- Las fechas se normalizan a UTC.
- Las prioridades se limitan a cuatro valores.
- Los colores se limitan a siete valores.
- El rango de fechas debe ser válido.
- La actualización exige al menos un campo.
- Los campos obligatorios no pueden establecerse en `null`.
- Las restricciones de la base de datos complementan las validaciones de entrada.
- FastAPI utiliza respuestas `422 Unprocessable Entity` para errores de validación.

---

# 5. Seguridad

CalendarService implementa mecanismos de autenticación y control de acceso para proteger los eventos personales de los usuarios.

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

## 5.4 Protección de eventos por propietario

El servicio implementa aislamiento de información mediante el campo `user_id`.

Cuando se consultan los eventos, el repositorio utiliza el identificador del usuario para filtrar los resultados.

En las operaciones individuales se comprueban tanto el identificador del evento como el identificador de su propietario.

Esto se aplica en las operaciones de:

- Consulta individual.
- Actualización.
- Eliminación.
- Marcado como completado.
- Desmarcado como completado.

De esta manera, un usuario no puede modificar ni eliminar directamente los eventos pertenecientes a otra cuenta mediante el conocimiento de su UUID.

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

## 5.6 Normalización de fechas

El servicio implementa controles sobre las fechas y horas utilizadas para administrar eventos.

Se comprueba que las fechas recibidas incluyan información de zona horaria y posteriormente se convierten a UTC.

Esto permite mantener un formato uniforme para el almacenamiento y las comparaciones de fechas.

La normalización también se aplica a los parámetros de fecha utilizados para filtrar eventos.

## 5.7 Manejo de transacciones

El servicio utiliza transacciones para mantener la integridad de las operaciones de escritura.

En las operaciones de creación, actualización, eliminación y cambio de estado:

- Se realizan las modificaciones correspondientes.
- Se utiliza `commit()` para confirmar los cambios.
- En caso de excepción durante las operaciones protegidas por transacción, se utiliza `rollback()` para revertir los cambios.
- Se utiliza `refresh()` cuando es necesario recuperar los valores actualizados del registro.

Las operaciones de consulta no realizan modificaciones en los registros.

## 5.8 Consideraciones de seguridad

- Todos los endpoints de administración de eventos requieren autenticación JWT.
- El servicio no recibe el identificador del propietario desde el cuerpo de las solicitudes.
- Las consultas y modificaciones individuales comprueban la propiedad de los registros.
- Los tokens se validan mediante PyJWT.
- La clave secreta se obtiene de la configuración externa.
- Las fechas se normalizan para evitar inconsistencias relacionadas con zonas horarias.
- No se observa una implementación propia de emisión o renovación de tokens en los archivos compartidos.
- La responsabilidad de este servicio es validar los tokens recibidos y proteger las operaciones relacionadas con los eventos.

---

# 6. Base de datos y configuración

CalendarService utiliza SQLAlchemy ORM para interactuar con la base de datos.

La información de los eventos se almacena en la tabla `events`.

## 6.1 Modelo Event

El modelo `Event` representa un evento programado dentro del sistema.

Nombre de la tabla:

```text
events
```

### Estructura de la tabla

| Campo | Tipo de dato | Restricciones | Descripción |
|---|---|---|---|
| `id` | UUID | Primary Key, no nulo | Identificador único del evento. |
| `user_id` | UUID | No nulo, indexado | Identificador del propietario del evento. |
| `title` | VARCHAR(150) | No nulo | Título del evento. |
| `description` | TEXT | Nullable | Descripción opcional del evento. |
| `priority` | VARCHAR(20) | No nulo, valor predeterminado `medium` | Prioridad del evento. |
| `color` | VARCHAR(20) | No nulo, valor predeterminado `blue` | Color asignado al evento. |
| `start_datetime` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha y hora de inicio. |
| `end_datetime` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha y hora de finalización. |
| `all_day` | BOOLEAN | No nulo, valor predeterminado `false` | Indica si el evento es de día completo. |
| `is_completed` | BOOLEAN | No nulo, valor predeterminado `false` | Indica si el evento está completado. |
| `completed_at` | TIMESTAMP WITH TIME ZONE | Nullable | Fecha y hora en que se completó el evento. |
| `created_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha y hora de creación. |
| `updated_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha y hora de última actualización. |

### Consideraciones del modelo

- El campo `id` utiliza `uuid4` para generar identificadores únicos.
- El campo `user_id` permite identificar al propietario de cada evento.
- El campo `title` almacena un máximo de 150 caracteres.
- El campo `description` permite almacenar una descripción opcional.
- El campo `priority` utiliza `medium` como valor predeterminado.
- El campo `color` utiliza `blue` como valor predeterminado.
- Los campos `start_datetime` y `end_datetime` utilizan tipos de fecha con soporte de zona horaria.
- El campo `all_day` utiliza un valor booleano.
- El campo `is_completed` utiliza un valor booleano y comienza en `false`.
- El campo `completed_at` almacena la fecha en que se completó el evento.
- El campo `created_at` registra la fecha y hora de creación en UTC.
- El campo `updated_at` se actualiza cuando se modifica el registro.
- El modelo implementa restricciones para controlar las prioridades, colores y rangos de fechas.
- Se crean índices para facilitar consultas por usuario, fecha de inicio y estado de completado.
- En el modelo compartido no se declara una relación ni una clave foránea hacia la tabla de usuarios.

### Índices de la tabla

El modelo declara los siguientes índices:

| Índice | Campos | Uso |
|---|---|---|
| `ix_events_user_id` | `user_id` | Facilitar las consultas por propietario. |
| `ix_events_user_start_datetime` | `user_id`, `start_datetime` | Facilitar las consultas y filtros por usuario y fecha de inicio. |
| `ix_events_user_completed` | `user_id`, `is_completed` | Facilitar las consultas por usuario y estado de completado. |

### Restricciones de la tabla

| Restricción | Condición |
|---|---|
| `ck_events_priority` | La prioridad debe ser `low`, `medium`, `high` o `urgent`. |
| `ck_events_color` | El color debe pertenecer a los siete colores permitidos. |
| `ck_events_datetime_range` | `end_datetime` debe ser mayor o igual a `start_datetime`. |

## 6.2 Estado calculado del evento

El servicio administra tres estados para los eventos:

```text
pending
completed
expired
```

Estos estados no se almacenan directamente en la tabla `events`.

El servicio calcula el estado dinámicamente mediante la función `_get_event_status()`.

La lógica utilizada es la siguiente:

1. Si `is_completed` es `true`, el evento se considera `completed`.
2. Si no está completado y su fecha de finalización ya pasó, se considera `expired`.
3. En cualquier otro caso, se considera `pending`.

### Tabla de estados

| Condición | Estado resultante |
|---|---|
| `is_completed = true` | `completed` |
| `is_completed = false` y `end_datetime` anterior a la fecha actual | `expired` |
| `is_completed = false` y `end_datetime` igual o posterior a la fecha actual | `pending` |

### Ejemplos

Un evento cuya fecha de finalización todavía no ha pasado y no está completado:

```json
{
  "is_completed": false,
  "completed_at": null,
  "status": "pending"
}
```

Un evento que fue marcado como completado:

```json
{
  "is_completed": true,
  "completed_at": "2026-12-04T00:30:00Z",
  "status": "completed"
}
```

Un evento cuya fecha de finalización ya pasó y no está completado:

```json
{
  "is_completed": false,
  "completed_at": null,
  "status": "expired"
}
```

### Consideraciones

- El estado se calcula al consultar, crear o modificar un evento.
- No existe una columna `status` en la tabla `events`.
- El estado depende de `is_completed`, `end_datetime` y la fecha y hora actuales.
- Los eventos completados conservan el estado `completed` aunque su fecha de finalización haya pasado.
- Al desmarcar un evento, su estado vuelve a calcularse.
- Un evento desmarcado cuya fecha de finalización ya pasó se considera `expired`.

## 6.3 Repositorio

El módulo `repositories/event.py` contiene las operaciones de acceso a datos.

Se encarga de interactuar directamente con SQLAlchemy para consultar y modificar los registros de eventos.

Entre sus funciones se encuentran:

| Función | Responsabilidad |
|---|---|
| `create()` | Construir y agregar un nuevo evento a la sesión de base de datos. |
| `get_all()` | Consultar los eventos de un usuario aplicando filtros y ordenamiento. |
| `get_by_id()` | Buscar un evento mediante su UUID y propietario. |
| `update()` | Modificar los campos proporcionados de un evento existente. |
| `delete()` | Eliminar un registro existente. |

### Consulta de eventos

El repositorio permite filtrar los eventos mediante las siguientes condiciones:

- Identificador del usuario.
- Estado de completado y vigencia.
- Prioridad.
- Fecha mínima de inicio.
- Fecha máxima de inicio.

Los resultados se ordenan utilizando el campo `start_datetime` de forma ascendente.

El filtro de estado se aplica de la siguiente manera:

| Estado solicitado | Condición de consulta |
|---|---|
| `completed` | `is_completed = true`. |
| `pending` | `is_completed = false` y `end_datetime >= now`. |
| `expired` | `is_completed = false` y `end_datetime < now`. |

Los filtros de prioridad y fecha se agregan cuando se proporcionan en la solicitud.

## 6.4 Servicio de negocio

El módulo `services/event.py` contiene la lógica de negocio del microservicio.

Se encarga de coordinar las operaciones entre las rutas y el repositorio.

Sus responsabilidades son:

| Función | Responsabilidad |
|---|---|
| `_get_event_status()` | Calcular el estado actual del evento. |
| `_build_event_response()` | Construir la respuesta del evento incluyendo su estado calculado. |
| `create_event()` | Crear un evento, confirmar la transacción y devolver su respuesta. |
| `get_events()` | Consultar los eventos y construir sus respuestas. |
| `get_event()` | Obtener un evento mediante su UUID y propietario. |
| `update_event()` | Validar y actualizar los datos de un evento existente. |
| `delete_event()` | Comprobar la propiedad de un evento y eliminarlo. |
| `complete_event()` | Marcar un evento como completado y registrar la fecha correspondiente. |
| `uncomplete_event()` | Desmarcar un evento y limpiar la fecha de completado. |

El servicio también incorpora:

- Manejo de transacciones mediante `commit()` y `rollback()`.
- Recuperación de registros actualizados mediante `refresh()`.
- Normalización y validación de fechas.
- Cálculo dinámico del estado de los eventos.
- Validación del rango completo de fechas durante las actualizaciones.

## 6.5 Gestión de sesiones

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
    autocommit=False
)
```

La función `get_db()` proporciona una sesión para cada solicitud mediante el sistema de dependencias de FastAPI.

La sesión se cierra al finalizar el uso del recurso, incluso cuando ocurre una excepción durante la solicitud.

## 6.6 Configuración del servicio

El archivo `core/config.py` utiliza `pydantic-settings` para administrar los parámetros de configuración.

También utiliza `Path` para determinar la ubicación del directorio base del microservicio.

Los valores se obtienen del archivo `.env` ubicado a partir de la ruta calculada en `BASE_DIR` y de las variables de entorno disponibles.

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

## 6.7 Inicialización de la aplicación

El archivo `main.py` crea la instancia principal de FastAPI.

La aplicación se configura con:

| Propiedad | Valor |
|---|---|
| `title` | Valor obtenido de `settings.app_name`. |
| `description` | Calendar Service for managing scheduled events. |
| `version` | 1.0.0 |
| `debug` | Valor obtenido de `settings.debug`. |

El router de eventos se registra mediante:

```python
app.include_router(event_router)
```

El servicio también incorpora una ruta pública de comprobación:

```text
GET /health
```

La respuesta utiliza el valor configurado en `app_name` para identificar el servicio.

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

CalendarService proporciona la funcionalidad de administración de eventos y actividades programadas dentro de la plataforma Nootra.

Su responsabilidad principal es permitir que los usuarios organicen sus actividades mediante eventos que cuentan con fechas, horarios, prioridades, colores y estados de finalización.

Las funcionalidades implementadas permiten:

- Crear eventos con información de fecha y hora.
- Asignar descripciones opcionales.
- Establecer prioridades para los eventos.
- Asignar colores a los eventos.
- Registrar actividades de día completo.
- Consultar todos los eventos del usuario autenticado.
- Filtrar eventos por estado.
- Filtrar eventos por prioridad.
- Consultar eventos mediante rangos de fechas.
- Obtener un evento específico mediante su identificador UUID.
- Actualizar la información de los eventos.
- Eliminar eventos existentes.
- Marcar eventos como completados.
- Desmarcar eventos previamente completados.
- Calcular automáticamente los estados `pending`, `completed` y `expired`.
- Normalizar las fechas y horas a UTC.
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
- **Services:** implementan la lógica de negocio, calculan los estados y administran las transacciones.
- **Repositories:** realizan las operaciones de acceso a datos.
- **Dependencies:** proporcionan la autenticación y los recursos necesarios para ejecutar las solicitudes.
- **Core:** centraliza la configuración y los mecanismos de seguridad.
- **Database:** administra las conexiones y sesiones de SQLAlchemy.

CalendarService forma parte de la arquitectura de microservicios de Nootra y proporciona un componente independiente para la organización y administración de eventos y actividades programadas de los usuarios.