# MensajeService - Documentación de API

## 1. Descripción general

MensajeService es un microservicio de Nootra encargado de gestionar la comunicación entre usuarios. Proporciona funcionalidades para administrar contactos, preferencias de contactos, conversaciones directas y grupales, mensajes, archivos adjuntos, confirmaciones de entrega y lectura, reportes y bloqueos.

El servicio está desarrollado con ASP.NET Core sobre .NET 8 y utiliza PostgreSQL como sistema de persistencia mediante Entity Framework Core. También implementa SignalR para proporcionar comunicación en tiempo real.

### Tecnologías principales

| Tecnología | Uso |
|---|---|
| ASP.NET Core 8 | API HTTP |
| Entity Framework Core 8 | Acceso y persistencia de datos |
| PostgreSQL | Base de datos |
| Npgsql | Proveedor de PostgreSQL |
| JWT Bearer | Autenticación |
| SignalR | Comunicación en tiempo real |
| Swagger / Swashbuckle | Documentación interactiva |
| AES-256-GCM | Cifrado de información |
| File System | Almacenamiento de archivos adjuntos |

### Características principales

- Administración de solicitudes y relaciones de contacto.
- Configuración de preferencias de contactos.
- Creación y administración de conversaciones directas.
- Creación y administración de conversaciones grupales.
- Envío, edición y eliminación lógica de mensajes.
- Envío y descarga de archivos adjuntos.
- Confirmaciones de entrega y lectura.
- Notificaciones en tiempo real mediante SignalR.
- Reportes de usuarios.
- Bloqueo y desbloqueo de usuarios.
- Cifrado de contenido de mensajes y nombres originales de archivos.

---

## 2. Configuración general

### 2.1. Rutas principales

| Recurso | Ruta |
|---|---|
| API HTTP | `/api/...` |
| SignalR Hub | `/hubs/messages` |
| Swagger JSON | `/swagger/v1/swagger.json` |
| Swagger UI | `/swagger` |

Swagger se habilita únicamente cuando la aplicación se ejecuta en el entorno Development.

### 2.2. Autenticación

Los endpoints HTTP y el Hub de SignalR requieren autenticación mediante JWT Bearer cuando están protegidos con `[Authorize]`.

El token debe enviarse mediante el encabezado:

```http
Authorization: Bearer {access_token}
```

La validación del token contempla:

- Validación del emisor (`Issuer`).
- Validación de la audiencia (`Audience`).
- Validación de la vigencia.
- Validación de la firma.
- Tolerancia de reloj configurada en cero mediante `ClockSkew`.

La configuración obtiene los siguientes valores:

| Parámetro | Configuración |
|---|---|
| Clave JWT | `Jwt:SecretKey` |
| Emisor | `Jwt:Issuer` |
| Audiencia | `Jwt:Audience` |

La aplicación no inicia si alguno de estos valores está vacío o no está configurado.

El servicio utiliza el claim `sub` para identificar al usuario autenticado. La aplicación deshabilita el mapeo automático de claims mediante `MapInboundClaims = false`.

### 2.3. Autenticación de SignalR

Para establecer una conexión con el Hub se puede proporcionar el token mediante el parámetro `access_token` de la query string.

Ejemplo:

```text
/hubs/messages?access_token={access_token}
```

La aplicación únicamente procesa este mecanismo cuando la ruta comienza con `/hubs/messages`.

### 2.4. Formato general de identificadores y fechas

Los identificadores de entidades y usuarios utilizan `Guid`.

Las fechas se representan mediante `DateTime` y se almacenan en PostgreSQL utilizando el tipo `timestamp with time zone`.

---

## 3. DTOs

Los DTOs representan los datos que reciben y devuelven los endpoints HTTP y los métodos del Hub.

### 3.1. Contactos

#### CreateContactRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `AddresseeId` | Guid | Identificador del usuario al que se envía la solicitud. |

#### ContactResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Id` | Guid | Identificador de la relación de contacto. |
| `RequesterId` | Guid | Usuario que inició la solicitud. |
| `AddresseeId` | Guid | Usuario que recibió la solicitud. |
| `Status` | string | Estado de la relación. |
| `CreatedAt` | DateTime | Fecha de creación. |
| `UpdatedAt` | DateTime | Fecha de última actualización. |

#### UpdateContactPinRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `IsPinned` | bool | Indica si el contacto debe permanecer fijado. |

#### UpdateContactArchiveRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `IsArchived` | bool | Indica si el contacto debe permanecer archivado. |

#### ContactPreferenceResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `ContactId` | Guid | Identificador del contacto. |
| `IsPinned` | bool | Indica si está fijado. |
| `IsArchived` | bool | Indica si está archivado. |
| `CreatedAt` | DateTime | Fecha de creación de la preferencia. |
| `UpdatedAt` | DateTime | Fecha de última actualización. |

### 3.2. Reportes de usuarios

#### CreateContactReportRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `ReportedId` | Guid | Identificador del usuario reportado. |
| `Reason` | string | Motivo del reporte. |
| `Description` | string? | Descripción adicional opcional. |

#### ContactReportResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Id` | Guid | Identificador del reporte. |
| `ReportedId` | Guid | Usuario reportado. |
| `Reason` | string | Motivo del reporte. |
| `Description` | string? | Descripción adicional. |
| `Status` | string | Estado del reporte. |
| `CreatedAt` | DateTime | Fecha de creación. |

### 3.3. Conversaciones

#### CreateDirectConversationRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `OtherUserId` | Guid | Identificador del otro usuario de la conversación. |

#### CreateGroupRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Name` | string | Nombre del grupo. |
| `Description` | string? | Descripción opcional. |
| `ParticipantIds` | List<Guid> | Identificadores de los usuarios que participarán en el grupo. |

#### UpdateGroupRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Name` | string | Nuevo nombre del grupo. |
| `Description` | string? | Nueva descripción del grupo. |

#### AddGroupParticipantsRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `ParticipantIds` | List<Guid> | Identificadores de los usuarios que se agregarán. |

#### UpdateParticipantRoleRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Role` | string | Nuevo rol del participante. |

#### ConversationResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Id` | Guid | Identificador de la conversación. |
| `Type` | string | Tipo de conversación. |
| `CreatedAt` | DateTime | Fecha de creación. |
| `UpdatedAt` | DateTime | Fecha de actualización. |
| `Name` | string? | Nombre del grupo, cuando corresponde. |
| `Description` | string? | Descripción del grupo, cuando corresponde. |
| `CreatedBy` | Guid? | Identificador del creador del grupo. |
| `Participants` | List<ConversationParticipantResponseDto> | Participantes activos de la conversación. |

#### ConversationParticipantResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `UserId` | Guid | Identificador del usuario. |
| `JoinedAt` | DateTime | Fecha de incorporación. |
| `Role` | string | Rol del participante. |

### 3.4. Mensajes

#### SendMessageRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `ConversationId` | Guid | Identificador de la conversación. |
| `Content` | string | Contenido del mensaje. |

#### UpdateMessageRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Content` | string | Nuevo contenido del mensaje. |

#### MessageResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Id` | Guid | Identificador del mensaje. |
| `ConversationId` | Guid | Conversación a la que pertenece. |
| `SenderId` | Guid | Usuario que envió el mensaje. |
| `Content` | string? | Contenido del mensaje. |
| `Type` | string | Tipo de mensaje. |
| `CreatedAt` | DateTime | Fecha de creación. |
| `UpdatedAt` | DateTime | Fecha de última actualización. |
| `IsEdited` | bool | Indica si fue editado. |
| `DeletedAt` | DateTime? | Fecha de eliminación lógica. |
| `Receipts` | List<MessageReceiptResponseDto> | Confirmaciones de entrega y lectura. |
| `Attachments` | List<MessageAttachmentResponseDto> | Archivos adjuntos. |

#### MessageReceiptResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `RecipientId` | Guid | Usuario destinatario. |
| `DeliveredAt` | DateTime? | Fecha de entrega. |
| `ReadAt` | DateTime? | Fecha de lectura. |

#### MessageStatusResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `MessageId` | Guid | Identificador del mensaje. |
| `RecipientId` | Guid | Usuario destinatario. |
| `SenderId` | Guid | Usuario remitente. |
| `DeliveredAt` | DateTime? | Fecha de entrega. |
| `ReadAt` | DateTime? | Fecha de lectura. |

#### MessageAttachmentResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Id` | Guid | Identificador del archivo adjunto. |
| `OriginalFilename` | string | Nombre original del archivo. |
| `MimeType` | string | Tipo MIME del archivo. |
| `FileSizeBytes` | long | Tamaño en bytes. |
| `CreatedAt` | DateTime | Fecha de creación. |

#### MessageHistoryResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Items` | List<MessageResponseDto> | Mensajes recuperados. |
| `HasMore` | bool | Indica si existen mensajes anteriores. |
| `NextCursor` | MessageCursorDto? | Cursor para solicitar la siguiente página. |

#### MessageCursorDto

| Campo | Tipo | Descripción |
|---|---|---|
| `CreatedAt` | DateTime | Fecha de creación del mensaje utilizado como cursor. |
| `MessageId` | Guid | Identificador del mensaje utilizado como cursor. |

### 3.5. Bloqueos

#### CreateUserBlockRequestDto

| Campo | Tipo | Descripción |
|---|---|---|
| `BlockedId` | Guid | Identificador del usuario que será bloqueado. |

#### UserBlockResponseDto

| Campo | Tipo | Descripción |
|---|---|---|
| `Id` | Guid | Identificador del bloqueo. |
| `BlockedId` | Guid | Usuario bloqueado. |
| `CreatedAt` | DateTime | Fecha de creación del bloqueo. |

---

## 4. API HTTP

Todos los endpoints documentados en esta sección están protegidos mediante `[Authorize]`.

### 4.1. Contactos

Controlador: `ContactController`

Ruta base: `/api/Contact`

#### Enviar solicitud de contacto

```http
POST /api/Contact
```

**Body:**

```json
{
  "addresseeId": "00000000-0000-0000-0000-000000000000"
}
```

**Funcionamiento:**

Envía una solicitud de contacto al usuario indicado. El usuario autenticado se convierte en el solicitante.

La operación valida que ambos identificadores sean diferentes, que no exista un bloqueo entre los usuarios y que no haya una relación pendiente o aceptada que impida crear la solicitud.

Si existe una relación rechazada o cancelada, puede reactivarse.

**Respuesta exitosa:**

`200 OK`

Devuelve un `ContactResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificadores o argumentos inválidos. |
| 401 | Usuario no autenticado o identidad inválida. |
| 403 | Operación no autorizada. |
| 409 | Ya existe una relación incompatible o hay un bloqueo. |
| 500 | Error interno. |

#### Obtener solicitudes recibidas

```http
GET /api/Contact/requests/received
```

**Funcionamiento:**

Obtiene las solicitudes pendientes cuyo destinatario es el usuario autenticado.

Los resultados se ordenan por fecha de creación descendente.

**Respuesta exitosa:**

`200 OK`

Devuelve una lista de `ContactResponseDto`.

#### Obtener solicitudes enviadas

```http
GET /api/Contact/requests/sent
```

**Funcionamiento:**

Obtiene las solicitudes pendientes que fueron enviadas por el usuario autenticado.

Los resultados se ordenan por fecha de creación descendente.

**Respuesta exitosa:**

`200 OK`

Devuelve una lista de `ContactResponseDto`.

#### Aceptar solicitud de contacto

```http
PUT /api/Contact/{id}/accept
```

**Funcionamiento:**

Acepta una solicitud de contacto identificada por `id`.

Únicamente el destinatario puede aceptar la solicitud y esta debe encontrarse en estado `Pending`. Además, no debe existir un bloqueo entre los usuarios.

**Respuesta exitosa:**

`200 OK`

Devuelve el contacto actualizado.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no tiene permiso para aceptar la solicitud. |
| 404 | No se encontró la relación. |
| 409 | La solicitud no está pendiente o existe un bloqueo. |
| 500 | Error interno. |

#### Rechazar solicitud de contacto

```http
PUT /api/Contact/{id}/reject
```

**Funcionamiento:**

Rechaza una solicitud pendiente.

Únicamente el destinatario de la solicitud puede realizar esta operación.

**Respuesta exitosa:**

`200 OK`

Devuelve el contacto actualizado.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no tiene permiso para rechazar la solicitud. |
| 404 | No se encontró la relación. |
| 409 | La solicitud no se encuentra pendiente. |
| 500 | Error interno. |

#### Cancelar solicitud enviada

```http
DELETE /api/Contact/requests/{id}
```

**Funcionamiento:**

Cancela una solicitud de contacto pendiente.

Únicamente el usuario que inició la solicitud puede cancelarla.

**Respuesta exitosa:**

`204 No Content`

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no tiene permiso para cancelar la solicitud. |
| 404 | No se encontró la relación. |
| 409 | La solicitud no se encuentra pendiente. |
| 500 | Error interno. |

#### Obtener contactos aceptados

```http
GET /api/Contact
```

**Funcionamiento:**

Obtiene las relaciones de contacto aceptadas del usuario autenticado.

Los resultados se ordenan por fecha de actualización descendente.

**Respuesta exitosa:**

`200 OK`

Devuelve una lista de `ContactResponseDto`.

#### Eliminar contacto

```http
DELETE /api/Contact/{id}
```

**Funcionamiento:**

Elimina una relación de contacto aceptada.

Cualquiera de los dos participantes puede realizar la operación, siempre que la relación se encuentre en estado `Accepted`.

La operación elimina físicamente el registro de la relación.

**Respuesta exitosa:**

`204 No Content`

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no pertenece a la relación. |
| 404 | No se encontró la relación. |
| 409 | La relación no se encuentra aceptada. |
| 500 | Error interno. |

---

### 4.2. Preferencias de contactos

Controlador: `ContactPreferencesController`

Ruta base: `/api/ContactPreferences`

#### Obtener contactos activos

```http
GET /api/ContactPreferences
```

**Funcionamiento:**

Obtiene las preferencias de los contactos aceptados que no se encuentran archivados.

Los resultados se ordenan primero por contactos fijados y después por fecha de actualización descendente.

**Respuesta exitosa:**

`200 OK`

Devuelve una lista de `ContactPreferenceResponseDto`.

#### Obtener contactos archivados

```http
GET /api/ContactPreferences/archived
```

**Funcionamiento:**

Obtiene las preferencias de contactos que se encuentran archivados.

Los resultados se ordenan por fecha de actualización descendente.

**Respuesta exitosa:**

`200 OK`

Devuelve una lista de `ContactPreferenceResponseDto`.

#### Obtener preferencia de un contacto

```http
GET /api/ContactPreferences/{contactId}
```

**Funcionamiento:**

Obtiene las preferencias del contacto indicado.

El contacto debe pertenecer a una relación aceptada con el usuario autenticado.

Si todavía no existe un registro de preferencias, se devuelve una respuesta con los valores predeterminados:

- `IsPinned`: false.
- `IsArchived`: false.

Estos valores predeterminados no se guardan automáticamente en la base de datos.

**Respuesta exitosa:**

`200 OK`

Devuelve un `ContactPreferenceResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador o argumento inválido. |
| 404 | No se encontró un contacto aceptado. |
| 500 | Error inesperado. |

#### Actualizar estado de fijado

```http
PUT /api/ContactPreferences/{contactId}/pin
```

**Body:**

```json
{
  "isPinned": true
}
```

**Funcionamiento:**

Actualiza el estado de fijado del contacto indicado.

El usuario debe tener una relación aceptada con el contacto.

Si no existe un registro de preferencias, se crea uno.

**Respuesta exitosa:**

`200 OK`

Devuelve un `ContactPreferenceResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador o argumento inválido. |
| 404 | No se encontró un contacto aceptado. |
| 500 | Error inesperado. |

#### Actualizar estado de archivado

```http
PUT /api/ContactPreferences/{contactId}/archive
```

**Body:**

```json
{
  "isArchived": true
}
```

**Funcionamiento:**

Actualiza el estado de archivado del contacto indicado.

El usuario debe tener una relación aceptada con el contacto.

Si no existe un registro de preferencias, se crea uno.

**Respuesta exitosa:**

`200 OK`

Devuelve un `ContactPreferenceResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador o argumento inválido. |
| 404 | No se encontró un contacto aceptado. |
| 500 | Error inesperado. |

---

### 4.3. Reportes de usuarios

Controlador: `ContactReportController`

Ruta base: `/api/ContactReport`

#### Crear reporte

```http
POST /api/ContactReport
```

**Body:**

```json
{
  "reportedId": "00000000-0000-0000-0000-000000000000",
  "reason": "Comportamiento inapropiado",
  "description": "Descripción adicional del reporte"
}
```

**Funcionamiento:**

Registra un reporte contra otro usuario.

El usuario autenticado se establece como reportante.

La operación valida que:

- El identificador del reportante sea válido.
- El identificador del usuario reportado sea válido.
- El reportante y el reportado sean usuarios diferentes.
- El motivo no esté vacío.
- El motivo no exceda los 100 caracteres.

El motivo y la descripción se recortan para eliminar espacios al inicio y al final. Si la descripción está vacía, se almacena como `null`.

El reporte se crea con estado `Pending`.

**Respuesta exitosa:**

`201 Created`

Devuelve un `ContactReportResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Datos inválidos. |
| 401 | Identidad del usuario inválida. |
| 500 | Error inesperado. |

#### Obtener mis reportes

```http
GET /api/ContactReport
```

**Funcionamiento:**

Obtiene los reportes creados por el usuario autenticado.

Los resultados se ordenan por fecha de creación descendente.

**Respuesta exitosa:**

`200 OK`

Devuelve una lista de `ContactReportResponseDto`.

#### Obtener reporte por identificador

```http
GET /api/ContactReport/{id}
```

**Funcionamiento:**

Obtiene un reporte específico creado por el usuario autenticado.

El identificador del reporte y el identificador del reportante se utilizan conjuntamente para recuperar el registro.

Un usuario no puede consultar reportes pertenecientes a otro usuario mediante este endpoint.

**Respuesta exitosa:**

`200 OK`

Devuelve un `ContactReportResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Identidad del usuario inválida. |
| 404 | Reporte no encontrado. |
| 500 | Error inesperado. |

---

### 4.4. Conversaciones

Controlador: `ConversationController`

Ruta base: `/api/Conversation`

#### Crear o recuperar conversación directa

```http
POST /api/Conversation/direct
```

**Body:**

```json
{
  "otherUserId": "00000000-0000-0000-0000-000000000000"
}
```

**Funcionamiento:**

Crea una conversación directa entre el usuario autenticado y el usuario indicado.

Para realizar la operación:

- Ambos identificadores deben ser válidos.
- Los usuarios deben ser diferentes.
- Debe existir una relación de contacto aceptada.
- No debe existir un bloqueo entre ambos usuarios.

La conversación utiliza una clave directa estable basada en los identificadores ordenados de los usuarios.

Si ya existe una conversación directa entre ambos usuarios, se recupera en lugar de crear otra. Si alguno de los participantes había abandonado la conversación, su participación se reactiva.

La creación y recuperación se realizan mediante una transacción y un bloqueo advisory de PostgreSQL para coordinar operaciones concurrentes.

**Respuesta exitosa:**

`200 OK`

Devuelve un `ConversationResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificadores inválidos. |
| 401 | Usuario no autenticado. |
| 403 | Operación no autorizada. |
| 404 | No se encontró una relación de contacto aceptada. |
| 409 | Existe una condición que impide crear la conversación. |
| 500 | Error interno. |

#### Crear conversación grupal

```http
POST /api/Conversation/groups
```

**Body:**

```json
{
  "name": "Grupo de estudio",
  "description": "Grupo para organizar actividades académicas",
  "participantIds": [
    "00000000-0000-0000-0000-000000000001",
    "00000000-0000-0000-0000-000000000002"
  ]
}
```

**Funcionamiento:**

Crea una conversación grupal con el usuario autenticado como creador y administrador.

La operación valida:

- El nombre no debe estar vacío y no puede exceder los 100 caracteres.
- La descripción puede ser nula y no puede exceder los 500 caracteres.
- La lista de participantes debe existir.
- Debe incluir al menos un participante además del creador.
- No puede contener identificadores duplicados.
- No puede contener identificadores vacíos.
- El creador no puede aparecer en la lista de participantes.
- Cada participante debe tener una relación de contacto aceptada con el creador.
- No debe existir un bloqueo entre el creador y los participantes.

El creador recibe el rol `Admin` y los demás participantes reciben el rol `Member`.

Después de crear el grupo, se notifica el evento `GroupCreated` a los participantes.

**Respuesta exitosa:**

`201 Created`

Devuelve un `ConversationResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Datos inválidos. |
| 401 | Usuario no autenticado. |
| 403 | Operación no autorizada. |
| 404 | No se encontró una relación de contacto requerida. |
| 409 | Existe una condición que impide crear el grupo. |
| 500 | Error interno. |

#### Obtener mis conversaciones

```http
GET /api/Conversation
```

**Funcionamiento:**

Obtiene las conversaciones en las que el usuario autenticado participa activamente.

Los participantes que abandonaron la conversación no se incluyen en la lista de participantes devuelta.

Las conversaciones se ordenan por fecha de actualización descendente.

**Respuesta exitosa:**

`200 OK`

Devuelve una lista de `ConversationResponseDto`.

#### Obtener conversación por identificador

```http
GET /api/Conversation/{id}
```

**Funcionamiento:**

Obtiene una conversación específica.

El usuario autenticado debe ser un participante activo de la conversación.

**Respuesta exitosa:**

`200 OK`

Devuelve un `ConversationResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 404 | Conversación no encontrada o usuario no participante activo. |
| 500 | Error interno. |

#### Obtener participantes de una conversación

```http
GET /api/Conversation/{id}/participants
```

**Funcionamiento:**

Obtiene los participantes activos de una conversación.

El usuario autenticado debe pertenecer activamente a la conversación.

**Respuesta exitosa:**

`200 OK`

Devuelve una lista de `ConversationParticipantResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 404 | Conversación no encontrada o usuario no participante activo. |
| 500 | Error interno. |

#### Actualizar información del grupo

```http
PUT /api/Conversation/{id}/group
```

**Body:**

```json
{
  "name": "Nuevo nombre",
  "description": "Nueva descripción"
}
```

**Funcionamiento:**

Actualiza el nombre y la descripción de un grupo.

El usuario debe ser participante activo y tener el rol `Admin`.

El nombre es obligatorio y no puede exceder los 100 caracteres. La descripción puede ser nula y no puede exceder los 500 caracteres.

Después de actualizar el grupo, se envía el evento `GroupUpdated` a sus participantes.

**Respuesta exitosa:**

`200 OK`

Devuelve la conversación actualizada.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Datos inválidos. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no tiene permisos de administrador. |
| 404 | Grupo no encontrado o usuario no participante activo. |
| 409 | Existe una condición que impide la actualización. |
| 500 | Error interno. |

#### Agregar participantes al grupo

```http
POST /api/Conversation/{id}/participants
```

**Body:**

```json
{
  "participantIds": [
    "00000000-0000-0000-0000-000000000001",
    "00000000-0000-0000-0000-000000000002"
  ]
}
```

**Funcionamiento:**

Agrega nuevos participantes a un grupo.

El usuario que realiza la operación debe ser administrador activo.

La operación valida que:

- La lista no sea nula ni esté vacía.
- No existan identificadores duplicados.
- No existan identificadores vacíos.
- El administrador no aparezca en la lista.
- Cada usuario tenga una relación de contacto aceptada con el administrador.
- No existan bloqueos entre el administrador y los usuarios agregados.

Si un usuario ya pertenecía al grupo, pero lo había abandonado, su participación se reactiva con el rol `Member`.

No se permite agregar a un participante que ya se encuentre activo.

Después de agregar los participantes, se envía el evento `ParticipantAdded`.

**Respuesta exitosa:**

`200 OK`

Devuelve la conversación actualizada.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Datos inválidos. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no tiene permisos de administrador. |
| 404 | Grupo o relación de contacto no encontrada. |
| 409 | Participante duplicado o condición incompatible. |
| 500 | Error interno. |

#### Eliminar participante del grupo

```http
DELETE /api/Conversation/{id}/participants/{userId}
```

**Funcionamiento:**

Retira a un participante activo de un grupo.

El usuario que realiza la operación debe ser administrador.

No se permite que un administrador utilice esta operación para retirarse a sí mismo; para ello debe utilizar el endpoint de abandono del grupo.

Si el participante que será retirado tiene el rol `Admin`, debe existir otro administrador activo que permanezca en el grupo.

La operación registra la fecha de salida mediante `LeftAt`.

Después de retirar al participante, se envía el evento `ParticipantRemoved`.

**Respuesta exitosa:**

`204 No Content`

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificadores inválidos o intento de retirarse a sí mismo. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no tiene permisos de administrador. |
| 404 | Grupo o participante no encontrado. |
| 409 | No puede retirarse al último administrador activo. |
| 500 | Error interno. |

#### Actualizar rol de participante

```http
PUT /api/Conversation/{id}/participants/{userId}/role
```

**Body:**

```json
{
  "role": "Admin"
}
```

**Funcionamiento:**

Actualiza el rol de un participante activo.

El usuario autenticado debe ser administrador del grupo.

Los roles permitidos son:

- `Admin`
- `Member`

Si se intenta cambiar el rol de un administrador a miembro, debe existir otro administrador activo que permanezca en el grupo.

Si el rol solicitado es igual al actual, no se realiza una modificación.

Después de actualizar el rol, se envía el evento `ParticipantRoleUpdated`.

**Respuesta exitosa:**

`204 No Content`

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Rol o identificadores inválidos. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no tiene permisos de administrador. |
| 404 | Grupo o participante no encontrado. |
| 409 | No puede retirarse el último administrador activo. |
| 500 | Error interno. |

#### Abandonar grupo

```http
POST /api/Conversation/{id}/leave
```

**Funcionamiento:**

Permite que el usuario autenticado abandone un grupo.

El usuario debe ser participante activo.

Si el usuario tiene el rol `Admin`, debe existir otro administrador activo antes de abandonar el grupo.

La salida se registra mediante `LeftAt`.

Después de abandonar el grupo, se envía el evento `ParticipantLeft`.

**Respuesta exitosa:**

`204 No Content`

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 403 | Operación no autorizada. |
| 404 | Grupo o participación no encontrada. |
| 409 | No puede abandonar el grupo si es el último administrador activo. |
| 500 | Error interno. |

#### Eliminar conversación para el usuario

```http
DELETE /api/Conversation/{id}
```

**Funcionamiento:**

Elimina la participación del usuario autenticado en una conversación.

El comportamiento depende del tipo de conversación:

- En una conversación grupal, utiliza la misma lógica que abandonar el grupo.
- En una conversación directa, registra la salida del usuario mediante `LeftAt`.

La operación no elimina físicamente la conversación ni los mensajes.

Después de realizar la operación, se envía el evento `ParticipantLeft`.

**Respuesta exitosa:**

`204 No Content`

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 403 | Operación no autorizada. |
| 404 | Conversación o participación no encontrada. |
| 409 | No puede abandonar un grupo si es el último administrador activo. |
| 500 | Error interno. |

---

### 4.5. Mensajes

Controlador: `MessageController`

Ruta base: `/api/Message`

#### Obtener historial de mensajes

```http
GET /api/Message/conversation/{conversationId}?limit=50&beforeCreatedAt={date}&beforeMessageId={guid}
```

**Parámetros de consulta:**

| Parámetro | Tipo | Predeterminado | Descripción |
|---|---|---|---|
| `limit` | int | 50 | Cantidad máxima de mensajes solicitados. |
| `beforeCreatedAt` | DateTime? | null | Fecha del mensaje utilizado como cursor. |
| `beforeMessageId` | Guid? | null | Identificador del mensaje utilizado como cursor. |

**Funcionamiento:**

Obtiene el historial de mensajes de una conversación.

El usuario autenticado debe ser participante activo.

El límite debe encontrarse entre 1 y 100.

Los parámetros `beforeCreatedAt` y `beforeMessageId` deben enviarse juntos o dejarse ambos sin valor.

La consulta utiliza ambos campos para recuperar los mensajes anteriores al cursor, evitando problemas cuando varios mensajes comparten la misma fecha.

Los mensajes se devuelven en orden cronológico ascendente dentro de cada página.

El repositorio consulta un registro adicional para determinar si existen más resultados.

**Respuesta exitosa:**

`200 OK`

Devuelve un `MessageHistoryResponseDto`.

Ejemplo de respuesta:

```json
{
  "items": [
    {
      "id": "00000000-0000-0000-0000-000000000001",
      "conversationId": "00000000-0000-0000-0000-000000000002",
      "senderId": "00000000-0000-0000-0000-000000000003",
      "content": "Hola",
      "type": "Text",
      "createdAt": "2026-01-01T10:00:00Z",
      "updatedAt": "2026-01-01T10:00:00Z",
      "isEdited": false,
      "deletedAt": null,
      "receipts": [],
      "attachments": []
    }
  ],
  "hasMore": false,
  "nextCursor": null
}
```

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Parámetros inválidos. |
| 401 | Usuario no autenticado. |
| 404 | Conversación no encontrada o usuario no participante activo. |

#### Editar mensaje

```http
PUT /api/Message/{messageId}
```

**Body:**

```json
{
  "content": "Contenido actualizado"
}
```

**Funcionamiento:**

Actualiza el contenido de un mensaje existente.

La operación requiere que:

- El mensaje exista.
- El usuario autenticado sea participante activo de la conversación.
- El usuario sea el remitente del mensaje.
- El mensaje sea de tipo `Text`.
- El mensaje no haya sido eliminado.
- El contenido no esté vacío.
- El contenido no exceda los 5000 caracteres.

El contenido se recorta para eliminar espacios al inicio y al final.

La modificación actualiza `UpdatedAt` y establece `IsEdited` en `true`.

Después de actualizar el mensaje, se envía el evento `MessageUpdated` a los participantes de la conversación.

**Respuesta exitosa:**

`200 OK`

Devuelve un `MessageResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Contenido o identificador inválido. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no puede editar el mensaje. |
| 404 | Mensaje no encontrado. |
| 409 | Existe una condición que impide editar el mensaje. |

#### Eliminar mensaje

```http
DELETE /api/Message/{messageId}
```

**Funcionamiento:**

Realiza una eliminación lógica de un mensaje.

El usuario autenticado debe:

- Ser participante activo de la conversación.
- Ser el remitente del mensaje.
- No haber eliminado previamente el mensaje.

La operación establece:

- `Content = null`.
- `DeletedAt` con la fecha actual.
- `UpdatedAt` con la fecha actual.

El registro permanece en la base de datos, junto con sus recibos y archivos adjuntos.

Después de eliminar el mensaje, se envía el evento `MessageDeleted`.

**Respuesta exitosa:**

`204 No Content`

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no puede eliminar el mensaje. |
| 404 | Mensaje no encontrado. |
| 409 | El mensaje ya fue eliminado o existe una condición incompatible. |

#### Enviar archivo adjunto

```http
POST /api/Message/conversation/{conversationId}/attachments
```

**Content-Type:**

```http
multipart/form-data
```

**Campo del formulario:**

| Campo | Tipo | Descripción |
|---|---|---|
| `file` | IFormFile | Archivo que se enviará. |

**Funcionamiento:**

Permite enviar una imagen o archivo a una conversación.

El usuario autenticado debe ser participante activo.

El archivo debe existir, no estar vacío y cumplir las validaciones de extensión, tipo MIME y tamaño.

**Extensiones y tipos MIME permitidos:**

| Extensión | Tipo MIME |
|---|---|
| `.jpg` | `image/jpeg` |
| `.jpeg` | `image/jpeg` |
| `.png` | `image/png` |
| `.gif` | `image/gif` |
| `.webp` | `image/webp` |
| `.pdf` | `application/pdf` |
| `.txt` | `text/plain` |
| `.csv` | `text/csv` |
| `.docx` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` |
| `.xlsx` | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` |
| `.pptx` | `application/vnd.openxmlformats-officedocument.presentationml.presentation` |

**Límites de tamaño:**

| Tipo de archivo | Tamaño máximo |
|---|---|
| Imágenes | 10 MiB |
| Otros archivos | 25 MiB |

El controlador también establece un límite de solicitud y de contenido multipart de `28,311,552` bytes.

La validación del servicio aplica límites más estrictos según el tipo de archivo.

El mensaje se registra con tipo `Image` cuando se trata de una imagen permitida y `File` para los demás archivos.

El contenido del mensaje es `null`; los metadatos del archivo se almacenan en `MessageAttachment`.

El archivo se almacena físicamente en el sistema de archivos y se registra su ruta relativa.

Si falla el guardado en la base de datos después de almacenar el archivo, el servicio intenta eliminar el archivo para evitar dejarlo sin referencia.

Después de enviar el archivo, se notifica el evento `MessageReceived`.

**Respuesta exitosa:**

`200 OK`

Devuelve un `MessageResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Archivo vacío, extensión, MIME o tamaño inválido. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no es participante activo. |
| 404 | Conversación no encontrada. |

#### Descargar archivo adjunto

```http
GET /api/Message/attachments/{attachmentId}/download
```

**Funcionamiento:**

Permite descargar un archivo adjunto perteneciente a un mensaje.

El usuario autenticado debe ser participante activo de la conversación a la que pertenece el mensaje.

La operación verifica que el mensaje no haya sido eliminado.

El archivo se recupera desde el almacenamiento físico utilizando su ruta relativa y se devuelve con el nombre original y el tipo MIME registrado.

La respuesta establece el encabezado:

```http
X-Content-Type-Options: nosniff
```

**Respuesta exitosa:**

`200 OK`

Devuelve el contenido del archivo mediante una respuesta de tipo archivo.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Usuario no autenticado. |
| 403 | El usuario no puede descargar el archivo. |
| 404 | Archivo adjunto, mensaje o archivo físico no encontrado. |

---

### 4.6. Bloqueos de usuarios

Controlador: `UserBlockController`

Ruta base: `/api/UserBlock`

#### Bloquear usuario

```http
POST /api/UserBlock
```

**Body:**

```json
{
  "blockedId": "00000000-0000-0000-0000-000000000000"
}
```

**Funcionamiento:**

Registra un bloqueo entre el usuario autenticado y el usuario indicado.

La operación valida que ambos identificadores sean diferentes y que no exista un bloqueo previo en la misma dirección.

El bloqueo se almacena con la fecha de creación actual.

**Respuesta exitosa:**

`201 Created`

Devuelve un `UserBlockResponseDto`.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificadores inválidos. |
| 401 | Identidad del usuario inválida. |
| 409 | El usuario ya se encuentra bloqueado. |
| 500 | Error inesperado. |

#### Obtener usuarios bloqueados

```http
GET /api/UserBlock
```

**Funcionamiento:**

Obtiene los usuarios que fueron bloqueados por el usuario autenticado.

Los resultados se ordenan por fecha de creación descendente.

**Respuesta exitosa:**

`200 OK`

Devuelve una lista de `UserBlockResponseDto`.

#### Consultar estado de bloqueo

```http
GET /api/UserBlock/{blockedId}
```

**Funcionamiento:**

Consulta si el usuario autenticado tiene bloqueado al usuario indicado.

**Respuesta exitosa:**

`200 OK`

Devuelve el resultado de la consulta.

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Identidad del usuario inválida. |
| 500 | Error inesperado. |

#### Desbloquear usuario

```http
DELETE /api/UserBlock/{blockedId}
```

**Funcionamiento:**

Elimina el bloqueo existente entre el usuario autenticado y el usuario indicado.

El bloqueo debe pertenecer al usuario autenticado en calidad de bloqueador.

**Respuesta exitosa:**

`204 No Content`

**Errores:**

| Código | Descripción |
|---|---|
| 400 | Identificador inválido. |
| 401 | Identidad del usuario inválida. |
| 404 | Bloqueo no encontrado. |
| 500 | Error inesperado. |

---

## 5. Comunicación en tiempo real mediante SignalR

MensajeService utiliza SignalR para notificar eventos relacionados con mensajes y conversaciones.

### 5.1. Endpoint del Hub

```text
/hubs/messages
```

El Hub se encuentra protegido mediante `[Authorize]`.

### 5.2. Identificación y grupos de conexión

Cuando un usuario establece una conexión, el Hub obtiene su identificador desde el claim `sub`.

La conexión se agrega automáticamente al grupo:

```text
user:{userId}
```

Este grupo permite enviar notificaciones a todas las conexiones activas de un usuario.

### 5.3. Métodos disponibles en el Hub

Los siguientes métodos pueden ser invocados por los clientes conectados.

#### SendText

```csharp
SendText(SendMessageRequestDto request)
```

**Funcionamiento:**

Envía un mensaje de texto mediante SignalR.

El Hub utiliza `MessageService.SendTextAsync` para validar y guardar el mensaje.

Después de persistirlo, obtiene los participantes activos de la conversación y envía el evento `MessageReceived` a cada uno de sus grupos de usuario.

**Parámetro:**

`SendMessageRequestDto`

**Retorno:**

`MessageResponseDto`

**Errores:**

- `ArgumentException`: datos inválidos.
- `KeyNotFoundException`: conversación no encontrada.
- `UnauthorizedAccessException`: el usuario no es participante activo.

#### MarkDelivered

```csharp
MarkDelivered(Guid messageId)
```

**Funcionamiento:**

Registra la entrega de un mensaje para el usuario autenticado.

El Hub utiliza el servicio de mensajes para actualizar el recibo correspondiente.

Cuando se registra la entrega, se notifica al remitente mediante el evento `MessageDelivered`.

#### MarkRead

```csharp
MarkRead(Guid messageId)
```

**Funcionamiento:**

Registra que el usuario autenticado ha leído un mensaje.

Si todavía no existe una fecha de entrega, el servicio también establece `DeliveredAt`.

Después de actualizar el recibo, se notifica al remitente mediante el evento `MessageRead`.

#### StartTyping

```csharp
StartTyping(Guid conversationId)
```

**Funcionamiento:**

Notifica a los demás participantes activos que el usuario autenticado está escribiendo en una conversación.

El identificador de la conversación debe ser válido y el usuario debe ser participante activo.

El evento se envía a los demás participantes, excluyendo al usuario que inició la escritura.

#### StopTyping

```csharp
StopTyping(Guid conversationId)
```

**Funcionamiento:**

Notifica a los demás participantes activos que el usuario autenticado dejó de escribir.

Se aplican las mismas validaciones de participación que en `StartTyping`.

### 5.4. Eventos enviados por el servidor

| Evento | Datos principales | Descripción |
|---|---|---|
| `MessageReceived` | `MessageResponseDto` | Notifica la recepción de un mensaje nuevo. |
| `MessageDelivered` | Información del recibo | Notifica que un mensaje fue entregado. |
| `MessageRead` | Información del recibo | Notifica que un mensaje fue leído. |
| `MessageUpdated` | `MessageResponseDto` | Notifica la modificación de un mensaje. |
| `MessageDeleted` | Identificador del mensaje | Notifica la eliminación lógica de un mensaje. |
| `UserTyping` | `ConversationId`, `UserId` | Notifica que un usuario está escribiendo. |
| `UserStoppedTyping` | `ConversationId`, `UserId` | Notifica que un usuario dejó de escribir. |
| `GroupCreated` | Información de la conversación | Notifica la creación de un grupo. |
| `GroupUpdated` | Información de la conversación | Notifica la actualización de un grupo. |
| `ParticipantAdded` | Información del participante | Notifica la incorporación de un participante. |
| `ParticipantRemoved` | Información del participante | Notifica la eliminación de un participante. |
| `ParticipantRoleUpdated` | Información del participante | Notifica el cambio de rol. |
| `ParticipantLeft` | Información del participante | Notifica que un participante abandonó una conversación. |

Los eventos se envían a los grupos de usuario correspondientes a los participantes activos.

### 5.5. Consideraciones sobre las notificaciones

- Los mensajes de texto enviados mediante el Hub generan `MessageReceived`.
- Los archivos adjuntos enviados mediante HTTP también generan `MessageReceived`.
- Las modificaciones y eliminaciones de mensajes generan `MessageUpdated` y `MessageDeleted`, respectivamente.
- Las confirmaciones de entrega y lectura generan `MessageDelivered` y `MessageRead`.
- Las operaciones de grupos generan notificaciones específicas sobre su creación, modificación y administración.
- Los eventos de escritura se envían a los demás participantes, excluyendo al usuario que escribe.

---

## 6. Reglas de negocio principales

### 6.1. Contactos

- No se permiten relaciones de contacto entre un usuario y sí mismo.
- Una pareja de usuarios solo puede tener una relación registrada.
- Las solicitudes pueden encontrarse en los estados `Pending`, `Accepted`, `Rejected` o `Cancelled`.
- Únicamente el destinatario puede aceptar o rechazar una solicitud.
- Únicamente el solicitante puede cancelar una solicitud pendiente.
- Las solicitudes rechazadas o canceladas pueden reactivarse.
- Solo pueden eliminarse relaciones aceptadas.
- Las conversaciones requieren una relación de contacto aceptada.
- Los bloqueos impiden establecer nuevas relaciones o conversaciones según las validaciones del servicio.

### 6.2. Preferencias de contactos

- Las preferencias pertenecen a un propietario y a una relación de contacto.
- Solo se permiten preferencias para contactos aceptados.
- Los contactos pueden fijarse y archivarse.
- Si no existe una preferencia, se pueden devolver valores predeterminados sin persistirlos.
- Los contactos archivados y activos se consultan por separado.

### 6.3. Conversaciones directas

- Se requiere una relación de contacto aceptada.
- No se permiten conversaciones entre el mismo usuario.
- No se permiten conversaciones entre usuarios que tengan un bloqueo entre sí.
- La clave directa se genera a partir de los identificadores ordenados de los participantes.
- La creación utiliza una transacción y un bloqueo advisory de PostgreSQL.
- Si una conversación ya existe, se reutiliza.
- Los participantes que habían abandonado la conversación pueden reactivarse.

### 6.4. Conversaciones grupales

- El creador recibe el rol `Admin`.
- Los demás participantes reciben el rol `Member`.
- El nombre es obligatorio y admite hasta 100 caracteres.
- La descripción admite hasta 500 caracteres.
- Los participantes deben tener una relación de contacto aceptada con quien realiza la operación.
- No se permiten participantes duplicados.
- Solo los administradores pueden modificar el grupo y administrar sus participantes.
- No puede retirarse o degradarse al último administrador activo.
- Los participantes pueden abandonar el grupo mediante la operación correspondiente.
- La salida de un participante se registra mediante `LeftAt`.

### 6.5. Mensajes

- El contenido de un mensaje de texto es obligatorio.
- El contenido no puede exceder los 5000 caracteres.
- Solo los participantes activos pueden consultar y enviar mensajes.
- Solo el remitente puede editar o eliminar sus mensajes.
- Solo se pueden editar mensajes de tipo `Text`.
- Los mensajes eliminados se conservan mediante eliminación lógica.
- Los mensajes eliminados no conservan su contenido textual.
- Las confirmaciones de entrega y lectura se registran individualmente por destinatario.
- Una confirmación de lectura implica que el mensaje fue entregado.

### 6.6. Archivos adjuntos

- No se permiten archivos vacíos.
- Solo se aceptan las extensiones y tipos MIME definidos por el servicio.
- Las imágenes tienen un límite de 10 MiB.
- Los demás archivos tienen un límite de 25 MiB.
- El nombre original se conserva como metadato.
- El nombre físico almacenado se genera mediante un identificador GUID.
- Los archivos se almacenan en el sistema de archivos.
- Los usuarios deben ser participantes activos de la conversación para descargar archivos.
- Los archivos de mensajes eliminados no pueden descargarse.

### 6.7. Bloqueos

- No se permite bloquearse a uno mismo.
- Un usuario no puede registrar dos veces el mismo bloqueo en la misma dirección.
- La consulta de bloqueos entre usuarios contempla ambas direcciones.
- La operación de desbloqueo elimina el registro del usuario que realizó el bloqueo.

### 6.8. Reportes

- Un usuario no puede reportarse a sí mismo.
- El motivo es obligatorio.
- El motivo tiene un máximo de 100 caracteres.
- La descripción es opcional.
- Los reportes se crean con estado `Pending`.
- Los usuarios únicamente pueden consultar sus propios reportes mediante los endpoints disponibles.

---

## 7. Persistencia y estructura de datos

MensajeService utiliza PostgreSQL mediante Entity Framework Core.

La base de datos contiene las siguientes entidades:

| Tabla | Entidad | Descripción |
|---|---|---|
| `contacts` | Contact | Relaciones entre usuarios. |
| `contact_preferences` | ContactPreference | Preferencias de contactos. |
| `contact_reports` | ContactReport | Reportes de usuarios. |
| `conversations` | Conversation | Conversaciones directas y grupales. |
| `conversation_participants` | ConversationParticipant | Participantes de conversaciones. |
| `messages` | Message | Mensajes enviados. |
| `message_receipts` | MessageReceipt | Confirmaciones de entrega y lectura. |
| `message_attachments` | MessageAttachment | Archivos adjuntos. |
| `user_blocks` | UserBlock | Bloqueos entre usuarios. |

### 7.1. Relaciones principales

- Una conversación puede tener varios participantes.
- Una conversación puede tener varios mensajes.
- Un mensaje puede tener varios recibos.
- Un mensaje puede tener varios archivos adjuntos.
- Una preferencia está asociada a una relación de contacto.

Las relaciones entre conversaciones y participantes, conversaciones y mensajes, mensajes y recibos, y mensajes y archivos adjuntos utilizan eliminación en cascada.

Las preferencias también utilizan eliminación en cascada al eliminar la relación de contacto correspondiente.

### 7.2. Índices y restricciones

La base de datos incluye restricciones para mantener la integridad de los registros.

Entre las principales se encuentran:

| Restricción | Tabla | Función |
|---|---|---|
| `uq_contacts_user_pair` | contacts | Evita relaciones duplicadas entre dos usuarios. |
| `ck_contacts_different_users` | contacts | Impide relaciones de un usuario consigo mismo. |
| `ck_contacts_valid_pair` | contacts | Garantiza que los identificadores de la pareja estén ordenados correctamente. |
| `ck_contacts_valid_status` | contacts | Limita los estados permitidos de contacto. |
| `uq_contact_preferences_owner_contact` | contact_preferences | Evita preferencias duplicadas por propietario y contacto. |
| `uq_conversations_direct_key` | conversations | Evita conversaciones directas duplicadas. |
| `ck_conversations_valid_type` | conversations | Limita los tipos de conversación. |
| `ck_conversations_direct_key` | conversations | Valida la relación entre el tipo de conversación y su clave directa. |
| `ck_conversations_group_metadata` | conversations | Valida los metadatos de conversaciones directas y grupales. |
| `uq_conversation_participants_pair` | conversation_participants | Evita registros duplicados por conversación y usuario. |
| `ck_conversation_participants_valid_dates` | conversation_participants | Valida las fechas de participación. |
| `ck_conversation_participants_valid_role` | conversation_participants | Limita los roles permitidos. |
| `ck_message_attachments_positive_size` | message_attachments | Impide archivos con tamaño cero o negativo. |
| `ck_messages_valid_type` | messages | Limita los tipos de mensaje. |
| `uq_message_receipts_pair` | message_receipts | Evita recibos duplicados por mensaje y destinatario. |
| `ck_message_receipts_read_requires_delivery` | message_receipts | Exige entrega antes de registrar lectura. |
| `uq_user_blocks_pair` | user_blocks | Evita bloqueos duplicados en la misma dirección. |
| `ck_user_blocks_different_users` | user_blocks | Impide que un usuario se bloquee a sí mismo. |

---

## 8. Cifrado de información

El servicio implementa cifrado mediante AES-256-GCM utilizando conversiones de valores de Entity Framework Core.

Los campos cifrados son:

| Tabla | Campo | Propósito |
|---|---|---|
| messages | content | `messages.content` |
| message_attachments | original_filename | `message_attachments.original_filename` |

### 8.1. Características del cifrado

- Algoritmo: AES-GCM.
- Tamaño de clave: 256 bits.
- Nonce: 12 bytes.
- Tag de autenticación: 16 bytes.
- Formato de almacenamiento: prefijo `enc:v1:` seguido de Base64.
- Associated Data: identificador del propósito del campo.

La clave se obtiene de `Encryption:Key` y debe estar codificada en Base64, con un resultado de exactamente 32 bytes.

La inicialización de la aplicación falla si la clave no está configurada o no cumple con el formato requerido.

Los valores que no contienen el prefijo `enc:v1:` se devuelven sin descifrar.

---

## 9. Almacenamiento de archivos

El servicio utiliza `FileStorageService` para guardar y recuperar archivos adjuntos.

La ruta raíz se obtiene de:

```json
{
  "FileStorage": {
    "RootPath": "App_Data/Uploads"
  }
}
```

Si la ruta configurada es relativa, se resuelve dentro del directorio raíz de la aplicación.

Los archivos se organizan siguiendo una estructura por año y mes:

```text
App_Data/
└── Uploads/
    └── messages/
        └── yyyy/
            └── MM/
                └── archivo
```

El nombre físico del archivo se genera mediante un GUID y conserva la extensión correspondiente.

La ruta almacenada en la base de datos es relativa y utiliza separadores `/`.

Al recuperar un archivo, el servicio normaliza la ruta y comprueba que permanezca dentro del directorio raíz configurado.

---

## 10. Enumeraciones

El servicio utiliza las siguientes enumeraciones para representar estados y tipos.

### ContactStatus

Representa el estado de una relación de contacto.

| Valor | Descripción |
|---|---|
| `Pending` | Solicitud pendiente. |
| `Accepted` | Solicitud aceptada. |
| `Rejected` | Solicitud rechazada. |
| `Cancelled` | Solicitud cancelada. |

### ContactReportStatus

Representa el estado de un reporte.

| Valor | Descripción |
|---|---|
| `Pending` | Reporte pendiente. |
| `Reviewed` | Reporte revisado. |
| `Resolved` | Reporte resuelto. |
| `Dismissed` | Reporte descartado. |

### ConversationType

Representa el tipo de conversación.

| Valor | Descripción |
|---|---|
| `Direct` | Conversación entre dos usuarios. |
| `Group` | Conversación grupal. |

### ConversationParticipantRole

Representa el rol de un participante.

| Valor | Descripción |
|---|---|
| `Member` | Miembro del grupo. |
| `Admin` | Administrador del grupo. |

### MessageType

Representa el tipo de mensaje.

| Valor | Descripción |
|---|---|
| `Text` | Mensaje de texto. |
| `Image` | Mensaje con imagen. |
| `File` | Mensaje con archivo adjunto. |

---

## 11. Manejo de errores HTTP

Los controladores utilizan diferentes excepciones para traducir errores de los servicios a respuestas HTTP.

La correspondencia depende del controlador y de la operación.

### 11.1. Respuestas utilizadas

| Código HTTP | Significado |
|---|---|
| 200 OK | Operación completada correctamente. |
| 201 Created | Recurso creado correctamente. |
| 204 No Content | Operación completada sin contenido de respuesta. |
| 400 Bad Request | Argumentos o datos inválidos. |
| 401 Unauthorized | Usuario no autenticado o identidad inválida. |
| 403 Forbidden | Usuario autenticado sin permisos para realizar la operación. |
| 404 Not Found | Recurso no encontrado. |
| 409 Conflict | Operación incompatible con el estado actual del recurso. |
| 500 Internal Server Error | Error interno inesperado. |

### 11.2. Diferencias entre controladores

No todos los controladores manejan las mismas excepciones.

| Controlador | Excepciones manejadas |
|---|---|
| ContactController | KeyNotFoundException, UnauthorizedAccessException, InvalidOperationException, ArgumentException y excepciones generales. |
| ContactPreferencesController | KeyNotFoundException, ArgumentException y excepciones generales. |
| ContactReportController | UnauthorizedAccessException, KeyNotFoundException, ArgumentException y excepciones generales. |
| ConversationController | KeyNotFoundException, UnauthorizedAccessException, InvalidOperationException, ArgumentException y excepciones generales. |
| MessageController | Manejo específico según operación para ArgumentException, KeyNotFoundException, UnauthorizedAccessException, InvalidOperationException y FileNotFoundException. |
| UserBlockController | ArgumentException, InvalidOperationException, KeyNotFoundException y excepciones generales. |

**Consideraciones:**

- `ContactController` y `ConversationController` convierten `UnauthorizedAccessException` en `403 Forbidden`.
- `ContactReportController` convierte `UnauthorizedAccessException` en `401 Unauthorized`.
- `ContactPreferencesController` no tiene un manejo específico para `UnauthorizedAccessException`; sus excepciones generales pueden convertirla en `500`.
- Algunos métodos de `MessageController` no incluyen un bloque general para capturar excepciones inesperadas.
- Los métodos del Hub manejan excepciones específicas y no utilizan el mismo esquema de respuestas HTTP que los controladores.

Por lo tanto, no debe asumirse que todos los endpoints devuelven una estructura de error uniforme.

---

## 12. Configuración y dependencias

### 12.1. Configuración de aplicación

Las principales configuraciones utilizadas por el servicio son:

| Configuración | Propósito |
|---|---|
| `ConnectionStrings:DefaultConnection` | Conexión a PostgreSQL. |
| `Jwt:SecretKey` | Clave para validar la firma JWT. |
| `Jwt:Issuer` | Emisor esperado del token. |
| `Jwt:Audience` | Audiencia esperada del token. |
| `Encryption:Key` | Clave AES-256 para cifrado. |
| `FileStorage:RootPath` | Directorio raíz de archivos adjuntos. |

La configuración `ConnectionStrings:Redis` puede aparecer en el archivo de configuración, pero no se registra ni utiliza en el `Program.cs` revisado.

### 12.2. Dependencias NuGet

| Paquete | Versión |
|---|---|
| Microsoft.AspNetCore.Authentication.JwtBearer | 8.0.0 |
| Microsoft.EntityFrameworkCore | 8.0.0 |
| Microsoft.EntityFrameworkCore.Design | 8.0.0 |
| Npgsql.EntityFrameworkCore.PostgreSQL | 8.0.0 |
| Swashbuckle.AspNetCore | 6.6.2 |

### 12.3. Servicios registrados

El contenedor de dependencias registra los siguientes componentes:

- `FileStorageService`
- `MessageRepository`
- `MessageReceiptRepository`
- `MessageService`
- `ConversationRepository`
- `ConversationParticipantRepository`
- `ConversationService`
- `ContactReportRepository`
- `ContactReportService`
- `UserBlockRepository`
- `UserBlockService`
- `ContactPreferencesRepository`
- `ContactPreferencesService`
- `ContactRepository`
- `ContactServices`

Los componentes se registran con ciclo de vida `Scoped`.

---

## 13. Resumen de endpoints

La siguiente tabla concentra las rutas HTTP disponibles.

### Contactos

| Método | Endpoint | Operación |
|---|---|---|
| POST | `/api/Contact` | Enviar solicitud de contacto. |
| GET | `/api/Contact/requests/received` | Obtener solicitudes recibidas. |
| GET | `/api/Contact/requests/sent` | Obtener solicitudes enviadas. |
| PUT | `/api/Contact/{id}/accept` | Aceptar solicitud. |
| PUT | `/api/Contact/{id}/reject` | Rechazar solicitud. |
| DELETE | `/api/Contact/requests/{id}` | Cancelar solicitud. |
| GET | `/api/Contact` | Obtener contactos aceptados. |
| DELETE | `/api/Contact/{id}` | Eliminar contacto. |

### Preferencias de contactos

| Método | Endpoint | Operación |
|---|---|---|
| GET | `/api/ContactPreferences` | Obtener contactos activos. |
| GET | `/api/ContactPreferences/archived` | Obtener contactos archivados. |
| GET | `/api/ContactPreferences/{contactId}` | Obtener preferencia de contacto. |
| PUT | `/api/ContactPreferences/{contactId}/pin` | Actualizar estado de fijado. |
| PUT | `/api/ContactPreferences/{contactId}/archive` | Actualizar estado de archivado. |

### Reportes

| Método | Endpoint | Operación |
|---|---|---|
| POST | `/api/ContactReport` | Crear reporte. |
| GET | `/api/ContactReport` | Obtener mis reportes. |
| GET | `/api/ContactReport/{id}` | Obtener reporte por identificador. |

### Conversaciones

| Método | Endpoint | Operación |
|---|---|---|
| POST | `/api/Conversation/direct` | Crear o recuperar conversación directa. |
| POST | `/api/Conversation/groups` | Crear grupo. |
| GET | `/api/Conversation` | Obtener conversaciones. |
| GET | `/api/Conversation/{id}` | Obtener conversación. |
| GET | `/api/Conversation/{id}/participants` | Obtener participantes. |
| PUT | `/api/Conversation/{id}/group` | Actualizar grupo. |
| POST | `/api/Conversation/{id}/participants` | Agregar participantes. |
| DELETE | `/api/Conversation/{id}/participants/{userId}` | Retirar participante. |
| PUT | `/api/Conversation/{id}/participants/{userId}/role` | Actualizar rol. |
| POST | `/api/Conversation/{id}/leave` | Abandonar grupo. |
| DELETE | `/api/Conversation/{id}` | Eliminar participación del usuario. |

### Mensajes

| Método | Endpoint | Operación |
|---|---|---|
| GET | `/api/Message/conversation/{conversationId}` | Obtener historial de mensajes. |
| PUT | `/api/Message/{messageId}` | Editar mensaje. |
| DELETE | `/api/Message/{messageId}` | Eliminar mensaje. |
| POST | `/api/Message/conversation/{conversationId}/attachments` | Enviar archivo adjunto. |
| GET | `/api/Message/attachments/{attachmentId}/download` | Descargar archivo adjunto. |

### Bloqueos

| Método | Endpoint | Operación |
|---|---|---|
| POST | `/api/UserBlock` | Bloquear usuario. |
| GET | `/api/UserBlock` | Obtener usuarios bloqueados. |
| GET | `/api/UserBlock/{blockedId}` | Consultar estado de bloqueo. |
| DELETE | `/api/UserBlock/{blockedId}` | Desbloquear usuario. |

---

## 14. Consideraciones finales

MensajeService centraliza la comunicación entre usuarios de Nootra mediante una API HTTP y un Hub de SignalR.

Su arquitectura separa responsabilidades entre controladores, servicios, repositorios y entidades, utilizando Entity Framework Core para la persistencia y PostgreSQL como base de datos.

Las operaciones de mensajería contemplan validaciones de participación, edición y eliminación lógica, archivos adjuntos y confirmaciones de entrega y lectura.

La comunicación en tiempo real permite notificar cambios en mensajes, conversaciones y participantes sin depender exclusivamente de solicitudes HTTP.

El servicio también incorpora mecanismos de protección mediante autenticación JWT, autorización por usuario, validaciones de relaciones y bloqueos, restricciones de integridad en PostgreSQL y cifrado AES-256-GCM para campos seleccionados.

La documentación describe las operaciones y comportamientos identificados en la implementación del servicio.