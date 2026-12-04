# API - IAService

## 1. Descripción general

IAService es un microservicio de Nootra encargado de administrar las conversaciones entre los usuarios y el asistente de inteligencia artificial.

Permite crear y administrar conversaciones, consultar mensajes anteriores, enviar preguntas al proveedor de inteligencia artificial, almacenar las respuestas y registrar estadísticas de consumo y rendimiento.

El servicio está desarrollado con **FastAPI**, utiliza **SQLAlchemy** para la comunicación con PostgreSQL y emplea un proveedor externo de inteligencia artificial mediante peticiones HTTP asíncronas.

### 1.1. Funcionalidades principales

- Crear conversaciones.
- Consultar conversaciones activas.
- Consultar conversaciones archivadas.
- Consultar conversaciones favoritas.
- Consultar una conversación específica.
- Actualizar información de una conversación.
- Marcar o desmarcar conversaciones como favoritas.
- Archivar o desarchivar conversaciones.
- Eliminar conversaciones.
- Consultar todos los mensajes de una conversación.
- Consultar un mensaje específico.
- Enviar preguntas al asistente de inteligencia artificial.
- Actualizar información y valoraciones de mensajes.
- Eliminar mensajes.
- Calcular estadísticas de consumo de tokens y tiempos de respuesta.

### 1.2. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Lenguaje de programación. |
| FastAPI | Framework para desarrollar la API REST. |
| SQLAlchemy | ORM para interactuar con la base de datos. |
| PostgreSQL | Sistema de gestión de bases de datos. |
| Redis | Servicio utilizado para funcionalidades de infraestructura. |
| Pydantic | Validación y serialización de datos. |
| HTTPX | Comunicación HTTP asíncrona con el proveedor de IA. |
| SlowAPI | Limitación de solicitudes. |
| JWT | Autenticación de usuarios. |

### 1.3. Organización de recursos

La API se divide en dos recursos principales:

- **Conversations:** administración de conversaciones.
- **Messages:** administración de mensajes y comunicación con el asistente de inteligencia artificial.

---

## 2. Consideraciones generales

### 2.1. Autenticación

Los endpoints requieren autenticación mediante un token JWT de tipo Bearer.

El token debe enviarse en el encabezado HTTP `Authorization`.

**Ejemplo:**

```http
Authorization: Bearer <access_token>
```

El servicio utiliza el mecanismo `HTTPBearer` de FastAPI para obtener las credenciales.

Posteriormente, valida el token y obtiene el identificador del usuario mediante el claim `sub`.

El identificador obtenido se convierte a UUID y se utiliza para identificar al usuario que realiza la operación.

Las consultas y modificaciones de conversaciones verifican que el recurso pertenezca al usuario autenticado.

Si las credenciales no pueden validarse, se devuelve un error HTTP 401.

### 2.2. Identificadores

Los identificadores de conversaciones, mensajes y usuarios utilizan el formato UUID.

**Ejemplo:**

```text
550e8400-e29b-41d4-a716-446655440000
```

### 2.3. Formato de datos

Las solicitudes y respuestas utilizan JSON.

El encabezado recomendado para las solicitudes que contienen un cuerpo JSON es:

```http
Content-Type: application/json
```

### 2.4. Paginación

Los endpoints de consulta de conversaciones utilizan los siguientes parámetros:

| Parámetro | Tipo | Valor predeterminado | Restricciones |
|---|---|---|---|
| page | Integer | 1 | Mínimo 1. |
| page_size | Integer | 25 | Mínimo 1 y máximo 100. |

La paginación permite recuperar las conversaciones por bloques, evitando solicitar todos los registros en una sola operación.

### 2.5. Limitación de solicitudes

La API utiliza SlowAPI para limitar la cantidad de solicitudes realizadas desde una misma dirección IP.

| Operación | Límite |
|---|---|
| Crear conversación | 20 solicitudes por minuto. |
| Consultar conversaciones activas | 50 solicitudes por minuto. |
| Consultar conversaciones archivadas | 20 solicitudes por minuto. |
| Consultar conversaciones favoritas | 20 solicitudes por minuto. |
| Consultar una conversación | 50 solicitudes por minuto. |
| Actualizar conversación | 20 solicitudes por minuto. |
| Eliminar conversación | 20 solicitudes por minuto. |
| Alternar favorito | 20 solicitudes por minuto. |
| Alternar archivado | 20 solicitudes por minuto. |
| Consultar mensajes | 50 solicitudes por minuto. |
| Consultar un mensaje | 50 solicitudes por minuto. |
| Consultar a la IA | 10 solicitudes por minuto. |
| Actualizar mensaje | 20 solicitudes por minuto. |
| Eliminar mensaje | 20 solicitudes por minuto. |

Cuando se supera el límite establecido, la API devuelve HTTP 429.

La respuesta incluye el encabezado `Retry-After` con un valor de 60 segundos.

### 2.6. Identificador de seguimiento

Las solicitudes reciben un identificador único de seguimiento denominado `X-Request-ID`.

Este identificador se devuelve en los encabezados de respuesta y también se incorpora al cuerpo de las respuestas de error mediante el campo `traceId`.

Permite relacionar las solicitudes con los registros internos del servicio.

---

# 3. API de conversaciones

## 3.1. Crear una conversación

**Método:** POST

**Endpoint:**

```http
/conversations
```

**Descripción:**

Crea una nueva conversación asociada al usuario autenticado.

**Funcionamiento:**

El usuario proporciona un título para identificar la conversación. El servicio obtiene su identificador mediante el token JWT y registra la nueva conversación en la base de datos.

La operación confirma los cambios mediante una transacción y devuelve la información de la conversación creada.

**Cuerpo de la solicitud:**

| Campo | Tipo | Obligatorio | Restricciones |
|---|---|---|---|
| title | String | Sí | Mínimo 1 carácter. |

**Ejemplo de solicitud:**

```json
{
    "title": "Introducción a la programación"
}
```

**Respuesta exitosa:**

<badge>201 Created</badge>

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "a7e1b8c2-9d34-4f56-8a12-123456789abc",
    "title": "Introducción a la programación",
    "is_archived": false,
    "is_favorite": false,
    "message_count": 0,
    "total_tokens": 0,
    "total_response_time": 0,
    "average_response_time": 0.0,
    "created_at": "2026-11-29T10:00:00",
    "updated_at": "2026-11-29T10:00:00"
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 422 | Los datos enviados no cumplen las validaciones del esquema. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado durante la operación. |

---

## 3.2. Consultar conversaciones activas

**Método:** GET

**Endpoint:**

```http
/conversations
```

**Descripción:**

Obtiene las conversaciones activas pertenecientes al usuario autenticado.

**Funcionamiento:**

El usuario solicita sus conversaciones activas. El servicio consulta los registros que no se encuentran archivados y los devuelve mediante paginación.

Los resultados se ordenan primero por estado de favorito, después por fecha de actualización descendente y finalmente por identificador.

**Parámetros de consulta:**

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| page | Integer | No | 1 | Mínimo 1. |
| page_size | Integer | No | 25 | Entre 1 y 100. |

**Ejemplo de solicitud:**

```http
GET /conversations?page=1&page_size=25
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "conversations": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "user_id": "a7e1b8c2-9d34-4f56-8a12-123456789abc",
            "title": "Introducción a la programación",
            "is_archived": false,
            "is_favorite": true,
            "message_count": 4,
            "total_tokens": 1250,
            "total_response_time": 8200,
            "average_response_time": 2050.0,
            "created_at": "2026-11-29T10:00:00",
            "updated_at": "2026-11-29T11:30:00"
        }
    ],
    "page": 1,
    "page_size": 25,
    "total_items": 1,
    "total_pages": 1
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 422 | Los parámetros de consulta no cumplen las restricciones. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 3.3. Consultar conversaciones archivadas

**Método:** GET

**Endpoint:**

```http
/conversations/archived
```

**Descripción:**

Obtiene las conversaciones archivadas pertenecientes al usuario autenticado.

**Funcionamiento:**

El usuario solicita sus conversaciones archivadas. El servicio filtra los registros cuyo estado `is_archived` se encuentra activado y devuelve los resultados mediante paginación.

Los resultados se ordenan primero por estado de favorito, después por fecha de actualización descendente y finalmente por identificador.

**Parámetros de consulta:**

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| page | Integer | No | 1 | Mínimo 1. |
| page_size | Integer | No | 25 | Entre 1 y 100. |

**Ejemplo de solicitud:**

```http
GET /conversations/archived?page=1&page_size=25
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "conversations": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "user_id": "a7e1b8c2-9d34-4f56-8a12-123456789abc",
            "title": "Investigación de bases de datos",
            "is_archived": true,
            "is_favorite": false,
            "message_count": 8,
            "total_tokens": 2300,
            "total_response_time": 12000,
            "average_response_time": 1500.0,
            "created_at": "2026-11-28T09:00:00",
            "updated_at": "2026-11-29T08:30:00"
        }
    ],
    "page": 1,
    "page_size": 25,
    "total_items": 1,
    "total_pages": 1
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 422 | Los parámetros de consulta no cumplen las restricciones. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 3.4. Consultar conversaciones favoritas

**Método:** GET

**Endpoint:**

```http
/conversations/favorites
```

**Descripción:**

Obtiene las conversaciones marcadas como favoritas por el usuario autenticado.

**Funcionamiento:**

El usuario solicita sus conversaciones favoritas. El servicio filtra los registros cuyo estado `is_favorite` se encuentra activado.

Esta consulta incluye tanto conversaciones activas como archivadas.

Los resultados se devuelven mediante paginación y se ordenan por estado de favorito, fecha de actualización descendente e identificador.

**Parámetros de consulta:**

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Restricciones |
|---|---|---|---|---|
| page | Integer | No | 1 | Mínimo 1. |
| page_size | Integer | No | 25 | Entre 1 y 100. |

**Ejemplo de solicitud:**

```http
GET /conversations/favorites?page=1&page_size=25
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "conversations": [
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "user_id": "a7e1b8c2-9d34-4f56-8a12-123456789abc",
            "title": "Arquitectura de software",
            "is_archived": false,
            "is_favorite": true,
            "message_count": 5,
            "total_tokens": 1800,
            "total_response_time": 9000,
            "average_response_time": 1800.0,
            "created_at": "2026-11-28T12:00:00",
            "updated_at": "2026-11-29T09:00:00"
        }
    ],
    "page": 1,
    "page_size": 25,
    "total_items": 1,
    "total_pages": 1
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 422 | Los parámetros de consulta no cumplen las restricciones. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 3.5. Consultar una conversación específica

**Método:** GET

**Endpoint:**

```http
/conversations/{conversation_id}
```

**Descripción:**

Obtiene la información de una conversación específica.

**Funcionamiento:**

El usuario proporciona el identificador UUID de la conversación. El servicio consulta el registro y comprueba que pertenezca al usuario autenticado.

Si la conversación existe y pertenece al usuario, devuelve toda su información, incluyendo sus estadísticas.

Si no existe o pertenece a otro usuario, devuelve un error HTTP 404.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |

**Ejemplo de solicitud:**

```http
GET /conversations/550e8400-e29b-41d4-a716-446655440000
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "a7e1b8c2-9d34-4f56-8a12-123456789abc",
    "title": "Arquitectura de software",
    "is_archived": false,
    "is_favorite": true,
    "message_count": 5,
    "total_tokens": 1800,
    "total_response_time": 9000,
    "average_response_time": 1800.0,
    "created_at": "2026-11-28T12:00:00",
    "updated_at": "2026-11-29T09:00:00"
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación no existe o no pertenece al usuario. |
| 422 | El identificador no tiene un formato UUID válido. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 3.6. Actualizar una conversación

**Método:** PUT

**Endpoint:**

```http
/conversations/{conversation_id}
```

**Descripción:**

Modifica el título o los estados de una conversación existente.

**Funcionamiento:**

El usuario proporciona el identificador de la conversación y los campos que desea modificar.

El servicio verifica que la conversación pertenezca al usuario autenticado y aplica únicamente los campos enviados.

Los campos omitidos conservan sus valores actuales.

Si no se envían campos modificables, se devuelve la información actual de la conversación sin realizar cambios.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |

**Cuerpo de la solicitud:**

| Campo | Tipo | Obligatorio | Restricciones |
|---|---|---|---|
| id | UUID | Sí | Identificador de la conversación. |
| title | String o null | No | Mínimo 1 carácter cuando se proporciona como texto. |
| is_archived | Boolean o null | No | Estado de archivado. |
| is_favorite | Boolean o null | No | Estado de favorito. |

**Ejemplo de solicitud:**

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Arquitectura de software avanzada",
    "is_favorite": true
}
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "a7e1b8c2-9d34-4f56-8a12-123456789abc",
    "title": "Arquitectura de software avanzada",
    "is_archived": false,
    "is_favorite": true,
    "message_count": 5,
    "total_tokens": 1800,
    "total_response_time": 9000,
    "average_response_time": 1800.0,
    "created_at": "2026-11-28T12:00:00",
    "updated_at": "2026-11-29T09:30:00"
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación no existe o no pertenece al usuario. |
| 422 | Los datos enviados no cumplen las validaciones. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 3.7. Eliminar una conversación

**Método:** DELETE

**Endpoint:**

```http
/conversations/{conversation_id}
```

**Descripción:**

Elimina una conversación perteneciente al usuario autenticado.

**Funcionamiento:**

El usuario proporciona el identificador de la conversación que desea eliminar.

El servicio verifica que exista y que pertenezca al usuario autenticado. Posteriormente, delega la eliminación al repositorio y confirma la transacción.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |

**Ejemplo de solicitud:**

```http
DELETE /conversations/550e8400-e29b-41d4-a716-446655440000
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
true
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación no existe o no pertenece al usuario. |
| 422 | El identificador no tiene un formato UUID válido. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 3.8. Marcar o desmarcar una conversación como favorita

**Método:** POST

**Endpoint:**

```http
/conversations/{conversation_id}/favorite
```

**Descripción:**

Alterna el estado de favorito de una conversación.

**Funcionamiento:**

El usuario solicita cambiar el estado de favorito de una conversación.

El servicio verifica que la conversación pertenezca al usuario autenticado. Posteriormente, invierte el valor actual de `is_favorite`.

Si estaba marcada como favorita, deja de estarlo. Si no estaba marcada, se establece como favorita.

No requiere un cuerpo de solicitud.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |

**Ejemplo de solicitud:**

```http
POST /conversations/550e8400-e29b-41d4-a716-446655440000/favorite
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "a7e1b8c2-9d34-4f56-8a12-123456789abc",
    "title": "Arquitectura de software",
    "is_archived": false,
    "is_favorite": true,
    "message_count": 5,
    "total_tokens": 1800,
    "total_response_time": 9000,
    "average_response_time": 1800.0,
    "created_at": "2026-11-28T12:00:00",
    "updated_at": "2026-11-29T09:00:00"
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación no existe o no pertenece al usuario. |
| 422 | El identificador no tiene un formato UUID válido. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 3.9. Archivar o desarchivar una conversación

**Método:** POST

**Endpoint:**

```http
/conversations/{conversation_id}/archive
```

**Descripción:**

Alterna el estado de archivado de una conversación.

**Funcionamiento:**

El usuario solicita cambiar el estado de archivado de una conversación.

El servicio verifica que pertenezca al usuario autenticado y posteriormente invierte el valor de `is_archived`.

Si la conversación estaba archivada, vuelve a estar activa. Si estaba activa, pasa a estar archivada.

No requiere un cuerpo de solicitud.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |

**Ejemplo de solicitud:**

```http
POST /conversations/550e8400-e29b-41d4-a716-446655440000/archive
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "a7e1b8c2-9d34-4f56-8a12-123456789abc",
    "title": "Arquitectura de software",
    "is_archived": true,
    "is_favorite": false,
    "message_count": 5,
    "total_tokens": 1800,
    "total_response_time": 9000,
    "average_response_time": 1800.0,
    "created_at": "2026-11-28T12:00:00",
    "updated_at": "2026-11-29T09:00:00"
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación no existe o no pertenece al usuario. |
| 422 | El identificador no tiene un formato UUID válido. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

# 4. API de mensajes

## 4.1. Consultar mensajes de una conversación

**Método:** GET

**Endpoint:**

```http
/conversations/{conversation_id}/messages
```

**Descripción:**

Obtiene todos los mensajes registrados dentro de una conversación.

**Funcionamiento:**

El usuario proporciona el identificador de la conversación.

El servicio verifica que la conversación pertenezca al usuario autenticado. Después recupera todos sus mensajes y los ordena por número de orden ascendente y fecha de creación ascendente.

La operación devuelve una lista con las preguntas realizadas y las respuestas generadas por el asistente.

Esta consulta no utiliza paginación.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |

**Ejemplo de solicitud:**

```http
GET /conversations/550e8400-e29b-41d4-a716-446655440000/messages
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "messages": [
        {
            "id": "650e8400-e29b-41d4-a716-446655440000",
            "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
            "order": 1,
            "query_text": "¿Qué es la programación orientada a objetos?",
            "response_text": "La programación orientada a objetos es un paradigma de programación basado en objetos que contienen datos y comportamientos.",
            "query_type": "general",
            "query_tokens": 15,
            "response_time_ms": 1800,
            "response_tokens": 45,
            "rating": null,
            "is_helpful": null,
            "created_at": "2026-11-29T10:00:00",
            "updated_at": "2026-11-29T10:00:00"
        }
    ]
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación no existe o no pertenece al usuario. |
| 422 | El identificador no tiene un formato UUID válido. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 4.2. Consultar un mensaje específico

**Método:** GET

**Endpoint:**

```http
/conversations/{conversation_id}/messages/{message_id}
```

**Descripción:**

Obtiene la información de un mensaje específico dentro de una conversación.

**Funcionamiento:**

El usuario proporciona los identificadores de la conversación y del mensaje.

El servicio verifica primero que la conversación pertenezca al usuario autenticado. Después comprueba que el mensaje exista y que esté asociado a la conversación indicada.

Si ambas condiciones se cumplen, devuelve la información completa del mensaje.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |
| message_id | UUID | Sí | Identificador del mensaje. |

**Ejemplo de solicitud:**

```http
GET /conversations/550e8400-e29b-41d4-a716-446655440000/messages/650e8400-e29b-41d4-a716-446655440000
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "id": "650e8400-e29b-41d4-a716-446655440000",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
    "order": 1,
    "query_text": "¿Qué es la programación orientada a objetos?",
    "response_text": "La programación orientada a objetos es un paradigma de programación basado en objetos que contienen datos y comportamientos.",
    "query_type": "general",
    "query_tokens": 15,
    "response_time_ms": 1800,
    "response_tokens": 45,
    "rating": null,
    "is_helpful": null,
    "created_at": "2026-11-29T10:00:00",
    "updated_at": "2026-11-29T10:00:00"
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación o el mensaje no existen, o no corresponden al usuario y conversación indicados. |
| 422 | Alguno de los identificadores no tiene un formato UUID válido. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 4.3. Enviar una pregunta al asistente de inteligencia artificial

**Método:** POST

**Endpoint:**

```http
/conversations/{conversation_id}/messages
```

**Descripción:**

Envía una pregunta al asistente de inteligencia artificial y almacena tanto la consulta del usuario como la respuesta generada.

**Funcionamiento:**

El usuario proporciona el identificador de la conversación y el texto de la pregunta.

El servicio realiza las siguientes operaciones:

1. Verifica que la conversación exista y pertenezca al usuario autenticado.
2. Recupera los mensajes anteriores de la conversación.
3. Construye el historial utilizando los roles `user` y `assistant`.
4. Envía el historial y la pregunta actual al proveedor de inteligencia artificial.
5. Mide el tiempo empleado en obtener la respuesta.
6. Recupera los tokens de entrada y salida reportados por el proveedor.
7. Registra la pregunta y la respuesta como un nuevo mensaje.
8. Actualiza las estadísticas de la conversación.
9. Confirma la transacción y devuelve el mensaje almacenado.

El número de orden del nuevo mensaje se calcula utilizando el contador de mensajes de la conversación más uno.

El tipo de consulta se establece como `general` y el idioma del mensaje se registra como `es`.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |

**Cuerpo de la solicitud:**

| Campo | Tipo | Obligatorio | Restricciones |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |
| query_text | String | Sí | Mínimo 1 carácter. |

**Ejemplo de solicitud:**

```json
{
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
    "query_text": "Explícame las diferencias entre una clase y un objeto."
}
```

**Respuesta exitosa:**

<badge>201 Created</badge>

```json
{
    "id": "650e8400-e29b-41d4-a716-446655440000",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
    "order": 1,
    "query_text": "Explícame las diferencias entre una clase y un objeto.",
    "response_text": "Una clase es una plantilla que define atributos y comportamientos. Un objeto es una instancia concreta de esa clase.",
    "query_type": "general",
    "query_tokens": 12,
    "response_time_ms": 1850,
    "response_tokens": 35,
    "rating": null,
    "is_helpful": null,
    "created_at": "2026-11-29T10:00:00",
    "updated_at": "2026-11-29T10:00:00"
}
```

**Consideraciones del procesamiento de inteligencia artificial:**

El cliente de IA aplica las siguientes medidas:

- Elimina etiquetas HTML del texto recibido.
- Limita el texto de la pregunta a 1000 caracteres.
- Limita cada contenido del historial a 700 caracteres.
- Solo incorpora al historial los roles `user` y `assistant`.
- Utiliza un mensaje de sistema definido mediante configuración.
- Añade instrucciones adicionales cuando identifica determinados patrones asociados con solicitudes peligrosas.
- Envuelve la pregunta actual en un texto que indica que se trata de una consulta del usuario.
- Realiza una petición HTTP asíncrona con un tiempo máximo de espera de 60 segundos.
- Limita la respuesta generada a 5000 caracteres.

Cuando la comunicación con el proveedor falla por un error de conexión, estado HTTP o procesamiento de la respuesta JSON, el cliente devuelve el siguiente mensaje alternativo:

```text
No fue posible comunicarse con el servicio de IA.
```

En ese caso, el servicio de mensajes continúa el flujo y puede almacenar dicho texto como respuesta.

**Estadísticas registradas:**

| Campo | Descripción |
|---|---|
| query_tokens | Tokens utilizados en la pregunta, según el proveedor. |
| response_tokens | Tokens utilizados en la respuesta, según el proveedor. |
| response_time_ms | Tiempo medido por IAService para obtener la respuesta, expresado en milisegundos. |
| total_tokens | Suma de los tokens de entrada y salida de los mensajes de la conversación. |
| total_response_time | Suma de los tiempos de respuesta de los mensajes. |
| average_response_time | Promedio de tiempo de respuesta por mensaje. |

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación no existe o no pertenece al usuario. |
| 422 | Los datos enviados no cumplen las validaciones. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado durante el procesamiento. |

---

## 4.4. Actualizar un mensaje

**Método:** PUT

**Endpoint:**

```http
/conversations/{conversation_id}/messages/{message_id}
```

**Descripción:**

Permite modificar la información editable de un mensaje perteneciente a una conversación.

**Funcionamiento:**

El usuario proporciona los identificadores de la conversación y del mensaje, junto con los campos que desea modificar.

El servicio verifica que la conversación pertenezca al usuario autenticado y que el mensaje corresponda a la conversación indicada.

Posteriormente, actualiza únicamente los campos enviados.

Los campos omitidos conservan sus valores actuales.

Si no se proporciona ningún campo modificable, se devuelve la información actual del mensaje sin realizar cambios.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |
| message_id | UUID | Sí | Identificador del mensaje. |

**Cuerpo de la solicitud:**

| Campo | Tipo | Obligatorio | Restricciones |
|---|---|---|---|
| id | UUID | Sí | Identificador del mensaje. |
| conversation_id | UUID | Sí | Identificador de la conversación. |
| query_text | String o null | No | Mínimo 1 carácter cuando se proporciona como texto. |
| rating | Integer o null | No | Valor entre 1 y 5. |
| is_helpful | Boolean o null | No | Indica si el mensaje fue útil. |
| subject | String o null | No | Mínimo 1 carácter cuando se proporciona como texto. |

**Ejemplo de solicitud:**

```json
{
    "id": "650e8400-e29b-41d4-a716-446655440000",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
    "rating": 5,
    "is_helpful": true
}
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
{
    "id": "650e8400-e29b-41d4-a716-446655440000",
    "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
    "order": 1,
    "query_text": "Explícame las diferencias entre una clase y un objeto.",
    "response_text": "Una clase es una plantilla que define atributos y comportamientos. Un objeto es una instancia concreta de esa clase.",
    "query_type": "general",
    "query_tokens": 12,
    "response_time_ms": 1850,
    "response_tokens": 35,
    "rating": 5,
    "is_helpful": true,
    "created_at": "2026-11-29T10:00:00",
    "updated_at": "2026-11-29T10:15:00"
}
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación o el mensaje no existen, o no corresponden entre sí. |
| 422 | Los datos enviados no cumplen las validaciones. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

## 4.5. Eliminar un mensaje

**Método:** DELETE

**Endpoint:**

```http
/conversations/{conversation_id}/messages/{message_id}
```

**Descripción:**

Elimina un mensaje de una conversación y actualiza las estadísticas correspondientes.

**Funcionamiento:**

El usuario proporciona los identificadores de la conversación y del mensaje que desea eliminar.

El servicio realiza las siguientes operaciones:

1. Verifica que la conversación pertenezca al usuario autenticado.
2. Comprueba que el mensaje exista y corresponda a la conversación indicada.
3. Elimina el mensaje.
4. Recupera los mensajes restantes.
5. Reorganiza el número de orden de los mensajes restantes.
6. Recalcula las estadísticas de la conversación.
7. Confirma los cambios en la base de datos.

Las estadísticas se recalculan a partir de los mensajes que permanecen almacenados.

**Parámetros de ruta:**

| Parámetro | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |
| message_id | UUID | Sí | Identificador del mensaje. |

**Ejemplo de solicitud:**

```http
DELETE /conversations/550e8400-e29b-41d4-a716-446655440000/messages/650e8400-e29b-41d4-a716-446655440000
```

**Respuesta exitosa:**

<badge>200 OK</badge>

```json
true
```

**Posibles errores:**

| Código HTTP | Descripción |
|---|---|
| 401 | El token de autenticación no es válido. |
| 404 | La conversación o el mensaje no existen, o no corresponden entre sí. |
| 422 | Alguno de los identificadores no tiene un formato UUID válido. |
| 429 | Se superó el límite de solicitudes. |
| 500 | Ocurrió un error inesperado. |

---

# 5. Modelos de datos

Esta sección describe los esquemas Pydantic utilizados para validar las solicitudes y estructurar las respuestas de la API.

## 5.1. ConversationCreate

Representa la información necesaria para crear una conversación.

| Campo | Tipo | Obligatorio | Restricciones |
|---|---|---|---|
| title | String | Sí | Mínimo 1 carácter. |

## 5.2. ConversationUpdate

Representa los campos que pueden modificarse en una conversación.

| Campo | Tipo | Obligatorio | Restricciones |
|---|---|---|---|
| id | UUID | Sí | Identificador de la conversación. |
| title | String o null | No | Mínimo 1 carácter si se proporciona como texto. |
| is_archived | Boolean o null | No | Estado de archivado. |
| is_favorite | Boolean o null | No | Estado de favorito. |

## 5.3. ConversationResponse

Representa la información devuelta al consultar una conversación.

| Campo | Tipo | Descripción |
|---|---|---|
| id | UUID | Identificador de la conversación. |
| user_id | UUID | Identificador del usuario propietario. |
| title | String | Título de la conversación. |
| is_archived | Boolean | Indica si está archivada. |
| is_favorite | Boolean | Indica si está marcada como favorita. |
| message_count | Integer | Cantidad de mensajes. |
| total_tokens | Integer | Total de tokens utilizados. |
| total_response_time | Integer | Tiempo acumulado de respuesta. |
| average_response_time | Float | Tiempo promedio de respuesta. |
| created_at | Datetime | Fecha de creación. |
| updated_at | Datetime | Fecha de última actualización. |

## 5.4. ConversationListResponse

Representa la información devuelta al consultar una colección de conversaciones.

| Campo | Tipo | Descripción |
|---|---|---|
| conversations | List[ConversationResponse] | Lista de conversaciones. |

**Observación:** el servicio de conversaciones construye adicionalmente los campos `page`, `page_size`, `total_items` y `total_pages`. Estos campos no aparecen declarados en el schema proporcionado.

## 5.5. MessageCreate

Representa la información necesaria para enviar una pregunta al asistente de inteligencia artificial.

| Campo | Tipo | Obligatorio | Restricciones |
|---|---|---|---|
| conversation_id | UUID | Sí | Identificador de la conversación. |
| query_text | String | Sí | Mínimo 1 carácter. |

## 5.6. MessageUpdate

Representa los campos que pueden modificarse en un mensaje.

| Campo | Tipo | Obligatorio | Restricciones |
|---|---|---|---|
| id | UUID | Sí | Identificador del mensaje. |
| conversation_id | UUID | Sí | Identificador de la conversación. |
| query_text | String o null | No | Mínimo 1 carácter si se proporciona como texto. |
| rating | Integer o null | No | Entre 1 y 5. |
| is_helpful | Boolean o null | No | Indica si el mensaje fue útil. |
| subject | String o null | No | Mínimo 1 carácter si se proporciona como texto. |

## 5.7. MessageResponse

Representa la información devuelta al consultar un mensaje.

| Campo | Tipo | Descripción |
|---|---|---|
| id | UUID | Identificador del mensaje. |
| conversation_id | UUID | Identificador de la conversación asociada. |
| order | Integer | Posición del mensaje dentro de la conversación. |
| query_text | String | Pregunta realizada por el usuario. |
| response_text | String | Respuesta generada por el asistente. |
| query_type | String | Tipo de consulta. |
| query_tokens | Integer | Tokens utilizados en la pregunta. |
| response_time_ms | Integer | Tiempo de respuesta en milisegundos. |
| response_tokens | Integer | Tokens utilizados en la respuesta. |
| rating | Integer o null | Valoración del mensaje. |
| is_helpful | Boolean o null | Indica si el mensaje fue útil. |
| created_at | Datetime | Fecha de creación. |
| updated_at | Datetime | Fecha de última actualización. |

## 5.8. MessageListResponse

Representa la información devuelta al consultar los mensajes de una conversación.

| Campo | Tipo | Descripción |
|---|---|---|
| messages | List[MessageResponse] | Lista de mensajes. |

---

# 6. Manejo de errores

IAService utiliza un mecanismo centralizado para estructurar las respuestas de error.

La estructura general permite identificar el tipo de error, su código, descripción y el identificador de seguimiento de la solicitud.

## 6.1. Estructura general

```json
{
    "type": "https://api.nootra.com/problems/http-404",
    "title": "Not Found",
    "status": 404,
    "detail": "Conversation not found",
    "instance": "/conversations/550e8400-e29b-41d4-a716-446655440000",
    "code": "HTTP_404",
    "traceId": "8a8f12d5-19b4-4b3e-a8f1-23f9a7b3d123"
}
```

## 6.2. Campos de la respuesta

| Campo | Tipo | Descripción |
|---|---|---|
| type | String | URI que identifica el tipo de error. |
| title | String | Título descriptivo del error. |
| status | Integer | Código HTTP correspondiente. |
| detail | String | Descripción del problema. |
| instance | String | Ruta donde ocurrió el error. |
| code | String | Código interno del error. |
| traceId | String | Identificador único de seguimiento. |
| errors | Object | Detalles de validación por campo, cuando corresponda. |

## 6.3. Errores de validación

Cuando los datos enviados no cumplen las restricciones de los esquemas Pydantic, el servicio captura el error de validación y genera una respuesta estructurada.

**Código HTTP:** 400.

**Ejemplo:**

```json
{
    "type": "https://api.nootra.com/problems/validation-error",
    "title": "Validation failed",
    "status": 400,
    "detail": "One or more fields are invalid.",
    "instance": "/conversations",
    "code": "VALIDATION_ERROR",
    "traceId": "8a8f12d5-19b4-4b3e-a8f1-23f9a7b3d123",
    "errors": {
        "title": [
            "String should have at least 1 character"
        ]
    }
}
```

## 6.4. Errores HTTP

Las excepciones HTTP se convierten en respuestas estructuradas mediante un manejador centralizado.

El código HTTP original se conserva y se genera un código interno con el formato `HTTP_{status_code}`.

## 6.5. Exceso de solicitudes

Cuando un usuario supera los límites establecidos, el servicio devuelve:

**Código HTTP:** 429.

**Encabezados:**

```http
Retry-After: 60
X-Request-ID: <request_id>
```

**Ejemplo:**

```json
{
    "type": "https://api.nootra.com/problems/rate-limit-exceeded",
    "title": "Too many requests",
    "status": 429,
    "detail": "Please try again later.",
    "instance": "/conversations",
    "code": "RATE_LIMIT_EXCEEDED",
    "traceId": "8a8f12d5-19b4-4b3e-a8f1-23f9a7b3d123",
    "retryAfterSeconds": 60
}
```

## 6.6. Errores internos

Las excepciones no controladas son capturadas por el manejador general del servicio.

Se registra información técnica en los logs, pero al cliente se le devuelve un mensaje genérico.

**Código HTTP:** 500.

**Ejemplo:**

```json
{
    "type": "https://api.nootra.com/problems/internal-error",
    "title": "Internal server error",
    "status": 500,
    "detail": "An unexpected error occurred.",
    "instance": "/conversations",
    "code": "INTERNAL_ERROR",
    "traceId": "8a8f12d5-19b4-4b3e-a8f1-23f9a7b3d123"
}
```

---

# 7. Seguridad y procesamiento de información

## 7.1. Autenticación mediante JWT

El acceso a los endpoints está protegido mediante tokens JWT.

El servicio obtiene el identificador del usuario desde el claim `sub` del token y lo utiliza para validar la propiedad de las conversaciones.

Esto evita que un usuario pueda consultar o modificar conversaciones pertenecientes a otro usuario mediante el uso de identificadores ajenos.

## 7.2. Validación de entradas

El proveedor de inteligencia artificial implementa medidas de sanitización para los textos enviados:

- Eliminación de etiquetas HTML.
- Límite de longitud de preguntas.
- Límite de longitud de cada elemento del historial.
- Validación de roles admitidos en el historial.
- Clasificación básica de patrones peligrosos.
- Separación explícita entre las instrucciones del sistema y la consulta del usuario.

## 7.3. Comunicación con el proveedor de IA

Las solicitudes al proveedor se realizan mediante HTTPX.

La comunicación utiliza:

- Método HTTP POST.
- Encabezado `Authorization` con esquema Bearer.
- Encabezado `Content-Type: application/json`.
- Identificador del modelo configurado.
- Historial de mensajes.
- Tiempo máximo de espera de 60 segundos.

La clave de acceso, la URL del proveedor, el modelo y las instrucciones del sistema se obtienen mediante variables de configuración.

## 7.4. Registro de operaciones

El servicio utiliza registros para almacenar información relacionada con:

- Creación de conversaciones.
- Consulta de conversaciones.
- Actualización de conversaciones.
- Eliminación de conversaciones.
- Creación de mensajes.
- Consulta y actualización de mensajes.
- Errores durante las operaciones.
- Duración de las solicitudes HTTP.
- Identificadores de seguimiento.

---

# 8. Resumen de endpoints

La siguiente tabla concentra las operaciones disponibles en IAService.

| Núm. | Método | Endpoint | Funcionalidad |
|---|---|---|---|
| 1 | POST | `/conversations` | Crear conversación. |
| 2 | GET | `/conversations` | Consultar conversaciones activas. |
| 3 | GET | `/conversations/archived` | Consultar conversaciones archivadas. |
| 4 | GET | `/conversations/favorites` | Consultar conversaciones favoritas. |
| 5 | GET | `/conversations/{conversation_id}` | Consultar conversación específica. |
| 6 | PUT | `/conversations/{conversation_id}` | Actualizar conversación. |
| 7 | DELETE | `/conversations/{conversation_id}` | Eliminar conversación. |
| 8 | POST | `/conversations/{conversation_id}/favorite` | Alternar estado de favorito. |
| 9 | POST | `/conversations/{conversation_id}/archive` | Alternar estado de archivado. |
| 10 | GET | `/conversations/{conversation_id}/messages` | Consultar mensajes de una conversación. |
| 11 | GET | `/conversations/{conversation_id}/messages/{message_id}` | Consultar mensaje específico. |
| 12 | POST | `/conversations/{conversation_id}/messages` | Enviar pregunta al asistente de IA. |
| 13 | PUT | `/conversations/{conversation_id}/messages/{message_id}` | Actualizar mensaje. |
| 14 | DELETE | `/conversations/{conversation_id}/messages/{message_id}` | Eliminar mensaje. |

---

# 9. Consideraciones de implementación

Los siguientes puntos corresponden a observaciones técnicas derivadas de la revisión de los archivos de rutas, esquemas y servicios.

1. **Esquema de paginación:** el servicio construye `page`, `page_size`, `total_items` y `total_pages` al generar la respuesta de conversaciones, pero el esquema `ConversationListResponse` compartido solamente declara `conversations`. Es necesario mantener alineados ambos componentes para garantizar que la respuesta incluya todos los campos esperados.

2. **Identificador de conversación en los mensajes:** `MessageCreate` incluye `conversation_id`, mientras que la ruta también recibe este identificador. El servicio utiliza el identificador de la ruta para procesar la operación.

3. **Respuesta alternativa del proveedor:** cuando ocurre un error de comunicación con el proveedor, el cliente de IA devuelve un texto alternativo. El servicio de mensajes puede almacenar ese texto como respuesta, por lo que una respuesta exitosa de la API no garantiza necesariamente que el proveedor haya generado contenido.

4. **Estadísticas de consumo:** el servicio calcula el tiempo de respuesta y almacena los tokens de entrada y salida proporcionados por el proveedor. Cuando no se reciben valores válidos, los contadores correspondientes pueden utilizar cero.

5. **Paginación de mensajes:** la consulta de mensajes recupera todos los registros de la conversación y no implementa paginación.

6. **Eliminación de conversaciones:** el repositorio elimina el registro de la conversación. El comportamiento de eliminación de sus mensajes asociados depende de las relaciones y restricciones configuradas en los modelos y en la base de datos.

7. **Campos adicionales de mensajes:** el servicio registra el campo `language` al crear un mensaje y el esquema de actualización incluye `subject`, aunque estos campos no aparecen en `MessageResponse`.

Estas observaciones permiten identificar los puntos de correspondencia entre las rutas, los esquemas, la lógica de negocio y los repositorios del microservicio.

---

**Fin de la documentación de IAService.**