# SubscriptionService – Documentación de API

## 1. Descripción general

SubscriptionService es el microservicio encargado de gestionar los planes, suscripciones, métodos de pago e historial de transacciones de los usuarios dentro de Nootra.

Permite consultar los planes disponibles, contratar una suscripción, cambiar de plan, cancelar o pausar una suscripción y administrar los métodos de pago asociados a cada cuenta.

También permite consultar el historial de pagos, tanto de manera general como por suscripción específica.

El servicio administra diferentes planes que determinan los límites y recursos disponibles para los usuarios, incluyendo el nivel del modelo de inteligencia artificial, la cantidad de consultas mensuales, los libros permitidos, las notas por libro y los archivos adjuntos por nota.

Para las operaciones relacionadas con pagos, el servicio utiliza actualmente un proveedor simulado denominado `MockPaymentProvider`, que permite representar el procesamiento de transacciones sin depender directamente de una pasarela de pagos real.

Cada suscripción, método de pago y transacción está asociado al identificador único del usuario autenticado, manteniendo separada la información de cada cuenta.

El servicio utiliza SQLAlchemy para interactuar con la base de datos, Pydantic para validar los datos recibidos y JSON Web Tokens (JWT) para autenticar las solicitudes protegidas.

### 1.1 Tecnologías utilizadas

- Python
- FastAPI
- SQLAlchemy ORM
- Pydantic
- PostgreSQL
- PyJWT
- JSON Web Tokens (JWT)
- Uvicorn (servidor ASGI utilizado para ejecutar la aplicación)
- MockPaymentProvider (proveedor simulado de pagos)

### 1.2 URL base

```text
/
```

El servicio agrupa sus endpoints en cuatro módulos principales:

**Planes**

```text
/plans
```

**Suscripciones**

```text
/subscriptions
```

**Métodos de pago**

```text
/payment-methods
```

**Transacciones**

```text
/payment-transactions
```

También dispone de un endpoint para comprobar el estado del servicio:

```text
/health
```

**Nota:** El archivo `main.py` registra directamente los cuatro routers, sin agregar un prefijo global `/api`.

Las rutas de colección utilizan una barra diagonal final (`/`).

### 1.3 Información de la aplicación

| Propiedad | Valor |
|---|---|
| Nombre | Valor configurado mediante `app_name`. |
| Versión | 1.0.0 |
| Descripción | Service for managing subscriptions, plans and payments. |
| Framework | FastAPI |
| Etiquetas | Plans, Subscriptions, Payment Methods y Payment Transactions |

El nombre de la aplicación se obtiene mediante la configuración del servicio.

### 1.4 Autenticación

Los endpoints relacionados con la administración de suscripciones, métodos de pago e historial de transacciones requieren un token JWT válido.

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
- Que el identificador sea una cadena válida y pueda convertirse en un UUID.

El identificador obtenido del JWT se utiliza para asociar las operaciones con el usuario autenticado.

Los endpoints de consulta de planes no requieren autenticación.

### 1.5 Tipos de contenido

| Tipo | Uso |
|---|---|
| `application/json` | Envío y recepción de información de planes, suscripciones, métodos de pago y transacciones. |

### 1.6 Consideraciones sobre los ejemplos

Los identificadores UUID, fechas, importes, correos, nombres y tokens incluidos en los ejemplos son ilustrativos.

Representan la estructura de los datos y no valores reales generados durante una ejecución del servicio.

Los importes utilizados como ejemplo no representan necesariamente los precios actuales de los planes almacenados en la base de datos.

---

# 2. Endpoints

# 2.1 Módulo de planes (Plans)

El módulo Plans permite consultar los planes disponibles dentro de Nootra.

Los planes contienen información sobre su precio, moneda, categoría, nivel de inteligencia artificial y límites de uso de las funcionalidades de la plataforma.

Las consultas únicamente devuelven planes activos.

## 2.1.1 Obtener planes disponibles

**Método:** `GET`

**Ruta:** `/plans/`

**Autenticación:** No requerida.

### Descripción

Permite consultar los planes disponibles dentro de Nootra.

El usuario puede especificar una categoría para filtrar los planes.

El parámetro `category` tiene como valor predeterminado `individual`.

El sistema consulta los planes activos que pertenecen a la categoría solicitada y los ordena por precio de forma ascendente.

Los resultados contienen información sobre los precios, niveles de inteligencia artificial y límites de recursos asociados a cada plan.

### Request

No requiere cuerpo de solicitud.

### Parámetros de consulta

| Parámetro | Tipo | Obligatorio | Valor predeterminado | Descripción |
|---|---|---|---|---|
| `category` | String | No | `individual` | Categoría de los planes que se desean consultar. |

### Categorías disponibles

```text
individual
```

Actualmente, el esquema `PlanCategory` solamente permite la categoría `individual`.

### Ejemplo de solicitud

Consultar los planes individuales:

```http
GET /plans/?category=individual
```

También es posible utilizar el valor predeterminado:

```http
GET /plans/
```

### Response – 200 OK

```json
[
  {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "code": "free",
    "name": "Free",
    "category": "individual",
    "description": "Plan gratuito de Nootra.",
    "price": "0.00",
    "currency": "MXN",
    "ai_model_tier": "basic",
    "monthly_ai_queries": 100,
    "max_books": 3,
    "max_notes_per_book": 50,
    "max_attachments_per_note": 2,
    "is_active": true,
    "created_at": "2026-12-01T10:00:00Z",
    "updated_at": "2026-12-01T10:00:00Z"
  },
  {
    "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "code": "pro",
    "name": "Pro",
    "category": "individual",
    "description": "Plan individual con funcionalidades ampliadas.",
    "price": "199.00",
    "currency": "MXN",
    "ai_model_tier": "advanced",
    "monthly_ai_queries": 1000,
    "max_books": 20,
    "max_notes_per_book": 200,
    "max_attachments_per_note": 5,
    "is_active": true,
    "created_at": "2026-12-01T10:00:00Z",
    "updated_at": "2026-12-01T10:00:00Z"
  }
]
```

**Nota:** Los precios y límites del ejemplo son ilustrativos. Los valores reales dependen de los registros existentes en la tabla `plans`.

Cuando no existen planes activos que coincidan con la categoría:

```json
[]
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Planes obtenidos correctamente. |
| `422 Unprocessable Entity` | La categoría enviada no cumple las validaciones. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- No requiere autenticación.
- Solamente devuelve planes activos.
- Los resultados se filtran por categoría.
- Los planes se ordenan por precio ascendente.
- La categoría predeterminada es `individual`.
- Si no existen resultados, se devuelve una lista vacía.
- No se implementa paginación en este endpoint.
- Los precios y límites se obtienen directamente de la base de datos.

---

## 2.1.2 Obtener plan por código

**Método:** `GET`

**Ruta:** `/plans/{plan_code}`

**Autenticación:** No requerida.

### Descripción

Permite consultar un plan específico mediante su código.

El usuario debe proporcionar el código del plan como parámetro de ruta.

El sistema busca un registro que coincida con el código y la categoría solicitada.

Solamente se devuelven planes que se encuentren activos.

Si el plan existe, se devuelve toda su información.

Cuando el plan no existe o no está activo, el servicio devuelve un error `404 Not Found`.

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `plan_code` | String | Código único del plan que se desea consultar. |

### Códigos permitidos

```text
free
pro
mega
```

El parámetro está definido mediante el tipo `PlanCode`, que restringe los valores permitidos.

### Parámetros de consulta

| Parámetro | Tipo | Obligatorio | Valor predeterminado |
|---|---|---|---|
| `category` | String | No | `individual` |

### Ejemplo de solicitud

Consultar el plan Pro:

```http
GET /plans/pro?category=individual
```

Consultar el plan Free:

```http
GET /plans/free
```

### Response – 200 OK

```json
{
  "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "code": "pro",
  "name": "Pro",
  "category": "individual",
  "description": "Plan individual con funcionalidades ampliadas.",
  "price": "199.00",
  "currency": "MXN",
  "ai_model_tier": "advanced",
  "monthly_ai_queries": 1000,
  "max_books": 20,
  "max_notes_per_book": 200,
  "max_attachments_per_note": 5,
  "is_active": true,
  "created_at": "2026-12-01T10:00:00Z",
  "updated_at": "2026-12-01T10:00:00Z"
}
```

### Response – 404 Not Found

Cuando el plan no existe o no está activo:

```json
{
  "detail": "Plan not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Plan obtenido correctamente. |
| `404 Not Found` | El plan no existe o no se encuentra activo. |
| `422 Unprocessable Entity` | El código o la categoría enviados no cumplen las validaciones. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- No requiere autenticación.
- La búsqueda utiliza el código y la categoría.
- Solamente devuelve planes activos.
- Los códigos permitidos son `free`, `pro` y `mega`.
- La categoría predeterminada es `individual`.
- No se permite consultar directamente un plan inactivo.

---

# 2.2 Módulo de suscripciones (Subscriptions)

El módulo Subscriptions permite administrar las suscripciones de los usuarios dentro de Nootra.

Incluye operaciones para consultar la suscripción actual, contratar un plan, cambiar de plan, cancelar una suscripción y pausar temporalmente su funcionamiento.

Las operaciones se relacionan con los planes almacenados en el mismo microservicio.

## 2.2.1 Obtener suscripción actual

**Método:** `GET`

**Ruta:** `/subscriptions/current`

**Autenticación:** Requerida.

### Descripción

Permite consultar la suscripción actual del usuario autenticado.

El sistema obtiene el identificador del usuario a partir del token JWT y busca la suscripción más reciente que tenga alguno de los siguientes estados:

- `active`
- `paused`
- `past_due`

Las suscripciones canceladas no se consideran suscripciones actuales.

Si existe una suscripción que cumple estas condiciones, el servicio devuelve sus datos.

Cuando el usuario no tiene una suscripción vigente dentro de los estados consultados, el endpoint devuelve `null`.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

No requiere cuerpo de solicitud.

### Response – 200 OK

Cuando el usuario tiene una suscripción:

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "plan_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "status": "active",
  "billing_cycle": "monthly",
  "current_period_start": "2026-12-03T16:00:00Z",
  "current_period_end": "2027-01-03T16:00:00Z",
  "auto_renew": true,
  "cancel_at_period_end": false,
  "cancellation_requested_at": null,
  "paused_at": null,
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-03T16:00:00Z"
}
```

Cuando no existe una suscripción actual:

```json
null
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Consulta procesada correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- Requiere autenticación JWT.
- La búsqueda se realiza mediante el identificador del usuario autenticado.
- Se consideran los estados `active`, `paused` y `past_due`.
- Las suscripciones con estado `canceled` no se incluyen.
- Se devuelve la suscripción más reciente según `created_at`.
- Si no existe una suscripción que coincida con los criterios, se devuelve `null`.

---

## 2.2.2 Contratar un plan

**Método:** `POST`

**Ruta:** `/subscriptions/`

**Autenticación:** Requerida.

### Descripción

Permite contratar un plan disponible dentro de Nootra.

El usuario debe proporcionar el código del plan y puede indicar si desea activar la renovación automática.

El sistema comprueba que el plan exista y se encuentre activo.

También verifica que el usuario no tenga actualmente otra suscripción con estado `active`, `paused` o `past_due`.

La fecha de inicio del periodo de facturación se establece utilizando la fecha y hora actuales en UTC.

La fecha de finalización se calcula agregando un mes al periodo de inicio.

Si el plan tiene un precio mayor que cero, el sistema requiere que el usuario tenga un método de pago predeterminado.

Posteriormente, utiliza `MockPaymentProvider` para simular el procesamiento del pago.

Si el pago es exitoso, se registra una transacción inicial y se conserva el estado activo de la suscripción.

Si el pago falla, se registra la transacción como fallida y la suscripción se actualiza al estado `past_due`, desactivando la renovación automática.

Los planes gratuitos no requieren un método de pago y se contratan sin generar una transacción de pago.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Request

```json
{
  "plan_code": "pro",
  "auto_renew": true
}
```

También es posible contratar un plan utilizando el valor predeterminado para la renovación automática:

```json
{
  "plan_code": "pro"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `plan_code` | Obligatorio. Debe ser `free`, `pro` o `mega`. |
| `auto_renew` | Opcional. Valor predeterminado: `true`. |

### Condiciones de negocio

El sistema realiza las siguientes comprobaciones:

- El plan solicitado debe existir.
- El plan debe encontrarse activo.
- El usuario no debe tener otra suscripción actual.
- Los planes con precio mayor que cero requieren un método de pago predeterminado.
- Los planes gratuitos no requieren método de pago.
- La duración inicial del periodo se establece en un mes.

### Response – 201 Created

Ejemplo de una suscripción contratada correctamente:

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "plan_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "status": "active",
  "billing_cycle": "monthly",
  "current_period_start": "2026-12-03T16:00:00Z",
  "current_period_end": "2027-01-03T16:00:00Z",
  "auto_renew": true,
  "cancel_at_period_end": false,
  "cancellation_requested_at": null,
  "paused_at": null,
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-03T16:00:00Z"
}
```

### Response – 400 Bad Request

Cuando el plan no existe:

```json
{
  "detail": "Plan not found"
}
```

Cuando el usuario ya tiene una suscripción:

```json
{
  "detail": "You already have a subscription. Use the change plan option."
}
```

Cuando se intenta contratar un plan de pago sin un método predeterminado:

```json
{
  "detail": "A default payment method is required for this plan"
}
```

Cuando el pago falla:

```json
{
  "detail": "Payment failed: Payment failed"
}
```

El mensaje real depende de la respuesta proporcionada por el proveedor de pagos simulado.

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `201 Created` | Suscripción creada correctamente. |
| `400 Bad Request` | Plan inexistente, suscripción previa, falta de método de pago o pago fallido. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | Los datos enviados no cumplen las validaciones. |
| `500 Internal Server Error` | Error interno durante la contratación. |

### Consideraciones

- La suscripción se asocia al usuario autenticado.
- El ciclo de facturación es mensual.
- La fecha inicial se establece utilizando UTC.
- El periodo de facturación se calcula agregando un mes a la fecha inicial.
- Si el día no existe en el siguiente mes, se utiliza el último día disponible de ese mes.
- Los planes gratuitos no requieren método de pago.
- En los planes gratuitos, `auto_renew` se establece en `false`, independientemente del valor enviado.
- Los planes de pago requieren un método predeterminado.
- Se utiliza `MockPaymentProvider` para procesar los cobros.
- Cuando se realiza un cobro, se crea una transacción de tipo `initial`.
- Las transacciones registran el resultado del procesamiento del pago.
- Si el pago falla, la transacción fallida y la suscripción con estado `past_due` se guardan antes de devolver el error HTTP `400`.
- Por lo tanto, una respuesta de pago fallido no significa que el registro de la suscripción haya sido revertido.

---

## 2.2.3 Cambiar plan de suscripción

**Método:** `PATCH`

**Ruta:** `/subscriptions/plan`

**Autenticación:** Requerida.

### Descripción

Permite cambiar el plan asociado a la suscripción actual del usuario.

El usuario debe proporcionar el código del nuevo plan.

El sistema busca la suscripción actual y comprueba que se encuentre en estado `active`.

También verifica que el nuevo plan exista, se encuentre activo y sea diferente al plan actual.

No se permite cambiar directamente al plan `free` mediante esta operación. Para regresar al plan gratuito, el usuario debe cancelar su suscripción actual.

El cambio de plan requiere un método de pago predeterminado.

Una vez realizadas las validaciones, el sistema utiliza `MockPaymentProvider` para procesar el cobro correspondiente al nuevo plan.

Cuando el pago es exitoso, se actualiza la suscripción con el nuevo plan y se inicia un nuevo periodo mensual de facturación.

También se restablecen los campos relacionados con la cancelación y pausa de la suscripción.

Si el pago falla, se registra la transacción como fallida, pero la suscripción conserva su configuración anterior.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Request

```json
{
  "plan_code": "mega"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `plan_code` | Obligatorio. Debe ser `free`, `pro` o `mega`. |

### Condiciones de negocio

El sistema comprueba:

- Que exista una suscripción actual.
- Que la suscripción esté en estado `active`.
- Que el nuevo plan exista.
- Que el nuevo plan esté activo.
- Que el nuevo plan no sea `free`.
- Que el nuevo plan sea diferente del plan actual.
- Que exista un método de pago predeterminado.
- Que el procesamiento del pago sea exitoso para aplicar el cambio.

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "plan_id": "d4e5f6a7-b8c9-0123-def0-234567890123",
  "status": "active",
  "billing_cycle": "monthly",
  "current_period_start": "2026-12-04T16:00:00Z",
  "current_period_end": "2027-01-04T16:00:00Z",
  "auto_renew": true,
  "cancel_at_period_end": false,
  "cancellation_requested_at": null,
  "paused_at": null,
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-04T16:00:00Z"
}
```

### Response – 400 Bad Request

Cuando no existe una suscripción actual:

```json
{
  "detail": "No active subscription found"
}
```

Cuando la suscripción no está activa:

```json
{
  "detail": "Only active subscriptions can change plans"
}
```

Cuando el plan no existe:

```json
{
  "detail": "Plan not found"
}
```

Cuando se intenta cambiar directamente al plan gratuito:

```json
{
  "detail": "To return to the Free plan, cancel your current subscription"
}
```

Cuando el usuario ya tiene el plan solicitado:

```json
{
  "detail": "You are already subscribed to this plan"
}
```

Cuando no existe un método de pago predeterminado:

```json
{
  "detail": "A default payment method is required to change plans"
}
```

Cuando el pago falla:

```json
{
  "detail": "Payment failed: Payment failed"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Plan cambiado correctamente. |
| `400 Bad Request` | Suscripción no disponible, plan inválido, ausencia de método de pago o pago fallido. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | El código del plan no cumple las validaciones. |
| `500 Internal Server Error` | Error interno durante el cambio de plan. |

### Consideraciones

- Solamente pueden cambiar de plan las suscripciones activas.
- No se permite cambiar directamente al plan gratuito.
- Se requiere un método de pago predeterminado.
- Se utiliza `MockPaymentProvider` para procesar el cobro.
- Se registra una transacción de tipo `plan_change`.
- Si el pago es exitoso, se actualiza el campo `plan_id`.
- El periodo de facturación se reinicia desde la fecha del cambio.
- El nuevo periodo tiene una duración de un mes.
- Se restablece el estado de la suscripción a `active`.
- Se establece `auto_renew` en `true`.
- Se establece `cancel_at_period_end` en `false`.
- Se limpia `cancellation_requested_at`.
- Se limpia `paused_at`.
- Si el pago falla, se registra una transacción fallida y no se aplica el cambio de plan.
- El error de pago se devuelve después de guardar la transacción fallida.

---

## 2.2.4 Cancelar suscripción

**Método:** `POST`

**Ruta:** `/subscriptions/cancel`

**Autenticación:** Requerida.

### Descripción

Permite solicitar la cancelación de la suscripción actual del usuario.

El sistema busca la suscripción actual y comprueba que exista.

También verifica que no se haya solicitado previamente su cancelación.

Cuando las validaciones son satisfactorias, la suscripción se actualiza para desactivar la renovación automática y programar la cancelación al finalizar el periodo de facturación actual.

Se registran la fecha y hora de la solicitud de cancelación mediante `cancellation_requested_at`.

La operación no cambia inmediatamente el estado de la suscripción a `canceled`.

La suscripción conserva su estado actual y se marca mediante `cancel_at_period_end` para indicar que su cancelación está programada.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

No requiere cuerpo de solicitud.

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "plan_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "status": "active",
  "billing_cycle": "monthly",
  "current_period_start": "2026-12-03T16:00:00Z",
  "current_period_end": "2027-01-03T16:00:00Z",
  "auto_renew": false,
  "cancel_at_period_end": true,
  "cancellation_requested_at": "2026-12-04T10:00:00Z",
  "paused_at": null,
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-04T10:00:00Z"
}
```

### Response – 400 Bad Request

Cuando el usuario no tiene una suscripción:

```json
{
  "detail": "No subscription found"
}
```

Cuando la cancelación ya fue solicitada:

```json
{
  "detail": "Subscription is already scheduled for cancellation"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Solicitud de cancelación registrada correctamente. |
| `400 Bad Request` | No existe una suscripción o la cancelación ya fue solicitada. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `500 Internal Server Error` | Error interno durante la cancelación. |

### Consideraciones

- No requiere cuerpo de solicitud.
- Se obtiene la suscripción actual del usuario.
- Se desactiva la renovación automática.
- Se establece `cancel_at_period_end` en `true`.
- Se registra la fecha de solicitud de cancelación.
- No se modifica inmediatamente el estado de la suscripción a `canceled`.
- La fecha de finalización del periodo actual se conserva.
- La suscripción permanece dentro de los estados considerados actuales mientras no cambie a `canceled`.
- No se observa en los archivos compartidos un proceso automático que ejecute la cancelación al alcanzar la fecha de finalización.

---

## 2.2.5 Pausar suscripción

**Método:** `POST`

**Ruta:** `/subscriptions/pause`

**Autenticación:** Requerida.

### Descripción

Permite pausar temporalmente la suscripción actual del usuario.

El sistema busca la suscripción y comprueba que exista.

Para realizar la operación, la suscripción debe encontrarse en estado `active`.

Cuando se cumplen las condiciones, se actualizan los siguientes campos:

- `status`: se establece en `paused`.
- `paused_at`: registra la fecha y hora actuales en UTC.
- `auto_renew`: se establece en `false`.

Posteriormente, se guardan los cambios en la base de datos y se devuelve la información actualizada de la suscripción.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

No requiere cuerpo de solicitud.

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "plan_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "status": "paused",
  "billing_cycle": "monthly",
  "current_period_start": "2026-12-03T16:00:00Z",
  "current_period_end": "2027-01-03T16:00:00Z",
  "auto_renew": false,
  "cancel_at_period_end": false,
  "cancellation_requested_at": null,
  "paused_at": "2026-12-04T11:00:00Z",
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-04T11:00:00Z"
}
```

### Response – 400 Bad Request

Cuando no existe una suscripción:

```json
{
  "detail": "No subscription found"
}
```

Cuando la suscripción no se encuentra activa:

```json
{
  "detail": "Only active subscriptions can be paused"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Suscripción pausada correctamente. |
| `400 Bad Request` | No existe una suscripción o su estado no permite pausarla. |
| `401 Unauthorized` | Token inválido, expirado o con identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `500 Internal Server Error` | Error interno durante la pausa de la suscripción. |

### Consideraciones

- No requiere cuerpo de solicitud.
- Solamente se pueden pausar suscripciones activas.
- El estado se establece en `paused`.
- Se registra la fecha y hora de la pausa en UTC.
- Se desactiva la renovación automática.
- El periodo de facturación actual no se modifica.
- La suscripción pausada sigue apareciendo como suscripción actual.
- No se observa un endpoint para reanudar una suscripción pausada.

---

# 2.3 Módulo de métodos de pago (Payment Methods)

El módulo Payment Methods permite administrar los métodos de pago asociados al usuario.

Permite registrar información básica de una tarjeta, consultar los métodos disponibles, actualizar ciertos datos, seleccionar un método predeterminado y desactivar métodos de pago.

El sistema utiliza actualmente el proveedor `mock` para representar los métodos de pago registrados.

No se solicita ni almacena el número completo de la tarjeta ni el código de seguridad.

La información almacenada incluye el nombre del titular, la marca de la tarjeta, los últimos cuatro dígitos y su fecha de expiración.

## 2.3.1 Obtener métodos de pago

**Método:** `GET`

**Ruta:** `/payment-methods/`

**Autenticación:** Requerida.

### Descripción

Permite consultar los métodos de pago activos asociados al usuario autenticado.

El sistema filtra los registros mediante el identificador del usuario y excluye aquellos métodos que hayan sido desactivados.

Los resultados se ordenan mostrando primero el método predeterminado y después los métodos más recientes.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

No requiere cuerpo de solicitud.

### Response – 200 OK

```json
[
  {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "provider": "mock",
    "cardholder_name": "Miguel Hernandez",
    "card_brand": "Visa",
    "last_four": "4242",
    "expiration_month": 12,
    "expiration_year": 2028,
    "is_default": true,
    "is_active": true,
    "created_at": "2026-12-03T16:00:00Z",
    "updated_at": "2026-12-03T16:00:00Z"
  }
]
```

Cuando el usuario no tiene métodos de pago activos:

```json
[]
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Métodos de pago obtenidos correctamente. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- Solamente se consultan métodos de pago activos.
- Los métodos predeterminados aparecen primero.
- Los resultados se ordenan por fecha de creación descendente.
- Si no existen métodos activos, se devuelve una lista vacía.
- La consulta se limita al usuario autenticado.

---

## 2.3.2 Obtener método de pago por identificador

**Método:** `GET`

**Ruta:** `/payment-methods/{payment_method_id}`

**Autenticación:** Requerida.

### Descripción

Permite consultar un método de pago específico mediante su identificador UUID.

El sistema comprueba que el método exista, pertenezca al usuario autenticado y se encuentre activo.

Si el método cumple estas condiciones, se devuelve su información.

Si no existe, está desactivado o pertenece a otro usuario, se devuelve un error `404 Not Found`.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `payment_method_id` | UUID | Identificador único del método de pago. |

### Request

No requiere cuerpo de solicitud.

Ejemplo:

```http
GET /payment-methods/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "provider": "mock",
  "cardholder_name": "Miguel Hernandez",
  "card_brand": "Visa",
  "last_four": "4242",
  "expiration_month": 12,
  "expiration_year": 2028,
  "is_default": true,
  "is_active": true,
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-03T16:00:00Z"
}
```

### Response – 404 Not Found

```json
{
  "detail": "Payment method not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Método de pago obtenido correctamente. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | El método de pago no existe, pertenece a otra cuenta o está desactivado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- La búsqueda utiliza el UUID y el identificador del usuario.
- Solamente se consultan métodos activos.
- No se permite consultar métodos de otras cuentas.
- Los métodos desactivados no se devuelven.

---

## 2.3.3 Registrar método de pago

**Método:** `POST`

**Ruta:** `/payment-methods/`

**Autenticación:** Requerida.

### Descripción

Permite registrar un nuevo método de pago para el usuario autenticado.

El usuario debe proporcionar el nombre del titular, la marca de la tarjeta, los últimos cuatro dígitos y su fecha de expiración.

También puede indicar si desea que el nuevo método sea el predeterminado.

El sistema comprueba si el usuario ya tiene otros métodos de pago activos.

Si el usuario todavía no tiene métodos registrados, el método nuevo se establece automáticamente como predeterminado.

Si el usuario solicita que sea el predeterminado, los métodos anteriores dejan de tener esa condición.

El sistema genera internamente un identificador para el proveedor simulado y registra el método como activo.

No se recibe ni se almacena el número completo de la tarjeta.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Request

```json
{
  "cardholder_name": "Miguel Hernandez",
  "card_brand": "Visa",
  "last_four": "4242",
  "expiration_month": 12,
  "expiration_year": 2028,
  "is_default": true
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `cardholder_name` | Obligatorio. Mínimo 1 y máximo 100 caracteres. |
| `cardholder_name` | No puede estar vacío ni contener únicamente espacios en blanco. |
| `card_brand` | Obligatorio. Mínimo 1 y máximo 30 caracteres. |
| `card_brand` | No puede estar vacío ni contener únicamente espacios en blanco. |
| `last_four` | Obligatorio. Debe contener exactamente cuatro dígitos numéricos. |
| `expiration_month` | Obligatorio. Debe estar entre 1 y 12. |
| `expiration_year` | Obligatorio. Debe ser mayor o igual a 2000. |
| `is_default` | Opcional. Valor predeterminado: `false`. |

Los campos `cardholder_name` y `card_brand` eliminan los espacios en blanco al principio y al final.

### Response – 201 Created

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "provider": "mock",
  "cardholder_name": "Miguel Hernandez",
  "card_brand": "Visa",
  "last_four": "4242",
  "expiration_month": 12,
  "expiration_year": 2028,
  "is_default": true,
  "is_active": true,
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-03T16:00:00Z"
}
```

### Response – 400 Bad Request

Cuando se produce un error de negocio durante el registro:

```json
{
  "detail": "Error registering payment method"
}
```

El mensaje concreto depende del error recibido durante el procesamiento de la operación.

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `201 Created` | Método de pago registrado correctamente. |
| `400 Bad Request` | Error de negocio durante el registro. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | Los datos enviados no cumplen las validaciones. |
| `500 Internal Server Error` | Error interno durante el registro. |

### Consideraciones

- El método queda asociado al usuario autenticado.
- El proveedor se establece automáticamente como `mock`.
- El identificador del proveedor se genera internamente con el prefijo `mock_pm_`.
- El método se registra como activo.
- Si es el primer método de pago del usuario, se convierte automáticamente en predeterminado.
- Si se registra como predeterminado, los métodos anteriores pierden esa condición.
- No se almacena el número completo de la tarjeta.
- No se solicita ni almacena el CVV.
- Solamente se almacena `last_four`, que representa los últimos cuatro dígitos.
- La creación se confirma mediante `commit()`.

---

## 2.3.4 Actualizar método de pago

**Método:** `PUT`

**Ruta:** `/payment-methods/{payment_method_id}`

**Autenticación:** Requerida.

### Descripción

Permite actualizar determinados datos de un método de pago existente.

El usuario puede modificar el nombre del titular, el mes de expiración, el año de expiración y el estado de método predeterminado.

El sistema comprueba que el método exista, pertenezca al usuario autenticado y esté activo.

Los campos omitidos conservan sus valores actuales.

El número de los últimos cuatro dígitos, la marca de la tarjeta y el proveedor no pueden modificarse mediante este endpoint.

También se aplican reglas para mantener un método predeterminado cuando existen métodos de pago activos.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: application/json
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `payment_method_id` | UUID | Identificador único del método de pago que se desea modificar. |

### Request

Ejemplo para actualizar el nombre del titular y la fecha de expiración:

```json
{
  "cardholder_name": "Miguel Angel Hernandez",
  "expiration_month": 10,
  "expiration_year": 2029
}
```

Ejemplo para establecer el método como predeterminado:

```json
{
  "is_default": true
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `cardholder_name` | Opcional. Mínimo 1 y máximo 100 caracteres. |
| `cardholder_name` | No puede estar vacío ni contener únicamente espacios en blanco. |
| `expiration_month` | Opcional. Debe estar entre 1 y 12. |
| `expiration_year` | Opcional. Debe ser mayor o igual a 2000. |
| `is_default` | Opcional. Debe ser booleano. |

El esquema requiere que se proporcione al menos un campo.

### Comportamiento de los campos

| Situación | Comportamiento |
|---|---|
| Campo omitido | Conserva el valor actual. |
| `cardholder_name` con texto | Actualiza el nombre del titular. |
| `cardholder_name` con valor `null` | Se ignora al construir los datos de actualización. |
| `expiration_month` con valor válido | Actualiza el mes de expiración. |
| `expiration_year` con valor válido | Actualiza el año de expiración. |
| `is_default = true` | Establece el método como predeterminado y desmarca los demás. |
| `is_default = false` | Permite quitar la condición de predeterminado si existe otro método activo. |

Si el usuario intenta quitar la condición de predeterminado del único método de pago activo, el sistema rechaza la operación.

Cuando se establece otro método como predeterminado, el sistema selecciona automáticamente otro método activo como predeterminado antes de actualizar el método original.

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "provider": "mock",
  "cardholder_name": "Miguel Angel Hernandez",
  "card_brand": "Visa",
  "last_four": "4242",
  "expiration_month": 10,
  "expiration_year": 2029,
  "is_default": true,
  "is_active": true,
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-04T10:00:00Z"
}
```

### Response – 400 Bad Request

Cuando el método de pago no existe:

```json
{
  "detail": "Payment method not found"
}
```

Cuando no se proporcionan campos válidos para actualizar:

```json
{
  "detail": "No valid fields were provided"
}
```

Cuando se intenta quitar la condición de predeterminado del único método activo:

```json
{
  "detail": "The only active payment method must remain the default"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Método de pago actualizado correctamente. |
| `400 Bad Request` | Método inexistente, campos no válidos o error de negocio. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | Los datos enviados no cumplen las validaciones del esquema. |
| `500 Internal Server Error` | Error interno durante la actualización. |

### Consideraciones

- El método debe pertenecer al usuario autenticado.
- Solamente se actualizan los campos permitidos.
- Los valores `null` se excluyen de los datos enviados al repositorio.
- No se modifica el proveedor.
- No se modifica la marca de la tarjeta.
- No se modifican los últimos cuatro dígitos.
- Si se selecciona como predeterminado, los demás métodos activos pierden esa condición.
- Si se intenta quitar la condición de predeterminado del único método activo, la operación se rechaza.
- La actualización se confirma mediante `commit()`.

---

## 2.3.5 Establecer método de pago predeterminado

**Método:** `PATCH`

**Ruta:** `/payment-methods/{payment_method_id}/default`

**Autenticación:** Requerida.

### Descripción

Permite establecer un método de pago como predeterminado para el usuario autenticado.

El sistema recibe el identificador UUID del método y comprueba que exista, pertenezca al usuario y se encuentre activo.

Posteriormente, desmarca los métodos predeterminados anteriores y establece el método solicitado como el nuevo predeterminado.

La operación garantiza que los métodos anteriores pierdan la condición de predeterminado antes de asignarla al seleccionado.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `payment_method_id` | UUID | Identificador del método de pago que se desea establecer como predeterminado. |

### Request

No requiere cuerpo de solicitud.

Ejemplo:

```http
PATCH /payment-methods/a1b2c3d4-e5f6-7890-abcd-ef1234567890/default
```

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "provider": "mock",
  "cardholder_name": "Miguel Hernandez",
  "card_brand": "Visa",
  "last_four": "4242",
  "expiration_month": 12,
  "expiration_year": 2028,
  "is_default": true,
  "is_active": true,
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-04T11:00:00Z"
}
```

### Response – 400 Bad Request

Cuando el método de pago no existe o no pertenece al usuario:

```json
{
  "detail": "Payment method not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Método establecido como predeterminado correctamente. |
| `400 Bad Request` | Método inexistente o error de negocio. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la actualización. |

### Consideraciones

- No requiere cuerpo de solicitud.
- El método debe pertenecer al usuario autenticado.
- Solamente pueden seleccionarse métodos activos.
- Los métodos predeterminados anteriores se desmarcan.
- El método seleccionado recibe `is_default = true`.
- La operación se confirma mediante `commit()`.

---

## 2.3.6 Eliminar método de pago

**Método:** `DELETE`

**Ruta:** `/payment-methods/{payment_method_id}`

**Autenticación:** Requerida.

### Descripción

Permite eliminar la disponibilidad de un método de pago para el usuario autenticado.

El sistema busca el método mediante su identificador UUID y comprueba que pertenezca al usuario y se encuentre activo.

La operación no elimina físicamente el registro de la base de datos.

En su lugar, realiza una desactivación lógica estableciendo:

- `is_active`: `false`.
- `is_default`: `false`.

Si el método eliminado era el predeterminado y existen otros métodos activos, el sistema selecciona uno de ellos como nuevo método predeterminado.

El método desactivado se devuelve en la respuesta para informar sobre su estado final.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `payment_method_id` | UUID | Identificador único del método de pago que se desea desactivar. |

### Request

No requiere cuerpo de solicitud.

Ejemplo:

```http
DELETE /payment-methods/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "provider": "mock",
  "cardholder_name": "Miguel Hernandez",
  "card_brand": "Visa",
  "last_four": "4242",
  "expiration_month": 12,
  "expiration_year": 2028,
  "is_default": false,
  "is_active": false,
  "created_at": "2026-12-03T16:00:00Z",
  "updated_at": "2026-12-04T12:00:00Z"
}
```

### Response – 400 Bad Request

Cuando el método no existe o no se encuentra activo:

```json
{
  "detail": "Payment method not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Método de pago desactivado correctamente. |
| `400 Bad Request` | Método inexistente o error de negocio. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la desactivación. |

### Consideraciones

- El registro no se elimina físicamente.
- Se establece `is_active = false`.
- Se establece `is_default = false`.
- El método deja de aparecer en las consultas de métodos activos.
- Si era el método predeterminado y existen otros métodos activos, se selecciona otro automáticamente.
- Si no existen otros métodos activos, el usuario puede quedarse temporalmente sin un método predeterminado.
- La operación se confirma mediante `commit()`.
- Las transacciones históricas conservan su referencia al método mientras este registro siga existiendo.

---

# 2.4 Módulo de transacciones (Payment Transactions)

El módulo Payment Transactions permite consultar el historial de pagos asociados al usuario autenticado.

Las transacciones registran información sobre los cobros realizados durante la contratación inicial de una suscripción y los cambios de plan.

Cada transacción contiene información sobre el importe, moneda, proveedor, tipo de operación, estado, periodo de facturación y resultado del procesamiento.

El módulo es de consulta: en las rutas compartidas no se implementan endpoints públicos para crear, modificar, reembolsar o procesar directamente transacciones.

## 2.4.1 Obtener historial de pagos

**Método:** `GET`

**Ruta:** `/payment-transactions/`

**Autenticación:** Requerida.

### Descripción

Permite consultar todas las transacciones registradas para el usuario autenticado.

El sistema filtra los registros mediante `user_id` y los ordena por fecha de creación de forma descendente.

Esto permite consultar primero los movimientos más recientes.

El endpoint incluye transacciones relacionadas con las diferentes suscripciones del usuario.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

No requiere cuerpo de solicitud.

### Response – 200 OK

```json
[
  {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "subscription_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
    "payment_method_id": "d4e5f6a7-b8c9-0123-def0-234567890123",
    "provider": "mock",
    "provider_transaction_id": "mock_tx_example",
    "transaction_type": "initial",
    "amount": "199.00",
    "currency": "MXN",
    "status": "succeeded",
    "description": "Payment processed successfully",
    "failure_reason": null,
    "billing_period_start": "2026-12-03T16:00:00Z",
    "billing_period_end": "2027-01-03T16:00:00Z",
    "processed_at": "2026-12-03T16:00:05Z",
    "created_at": "2026-12-03T16:00:00Z"
  }
]
```

Cuando el usuario no tiene transacciones registradas:

```json
[]
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Historial de transacciones obtenido correctamente. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- Solamente se consultan las transacciones del usuario autenticado.
- Los resultados se ordenan por fecha de creación descendente.
- Se incluyen transacciones de diferentes suscripciones.
- Si no existen registros, se devuelve una lista vacía.
- No se implementa paginación en este endpoint.
- La consulta no modifica las transacciones.

---

## 2.4.2 Obtener historial de pagos por suscripción

**Método:** `GET`

**Ruta:** `/payment-transactions/subscription/{subscription_id}`

**Autenticación:** Requerida.

### Descripción

Permite consultar las transacciones relacionadas con una suscripción específica.

El usuario debe proporcionar el identificador UUID de la suscripción.

Antes de consultar las transacciones, el sistema comprueba que la suscripción exista y pertenezca al usuario autenticado.

Si la suscripción es válida, se recuperan las transacciones asociadas a ella.

Los resultados se ordenan por fecha de creación descendente.

Si la suscripción no existe o no pertenece al usuario, se devuelve un error `404 Not Found`.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `subscription_id` | UUID | Identificador único de la suscripción cuyo historial se desea consultar. |

### Request

No requiere cuerpo de solicitud.

Ejemplo:

```http
GET /payment-transactions/subscription/c3d4e5f6-a7b8-9012-cdef-123456789012
```

### Response – 200 OK

```json
[
  {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
    "subscription_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
    "payment_method_id": "d4e5f6a7-b8c9-0123-def0-234567890123",
    "provider": "mock",
    "provider_transaction_id": "mock_tx_example",
    "transaction_type": "initial",
    "amount": "199.00",
    "currency": "MXN",
    "status": "succeeded",
    "description": "Payment processed successfully",
    "failure_reason": null,
    "billing_period_start": "2026-12-03T16:00:00Z",
    "billing_period_end": "2027-01-03T16:00:00Z",
    "processed_at": "2026-12-03T16:00:05Z",
    "created_at": "2026-12-03T16:00:00Z"
  }
]
```

Cuando la suscripción existe pero no tiene transacciones:

```json
[]
```

### Response – 404 Not Found

Cuando la suscripción no existe o no pertenece al usuario:

```json
{
  "detail": "Subscription not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Historial de pagos de la suscripción obtenido correctamente. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | La suscripción no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- La suscripción debe pertenecer al usuario autenticado.
- Solamente se consultan las transacciones asociadas al identificador solicitado.
- Los resultados se ordenan por fecha de creación descendente.
- Si no hay transacciones, se devuelve una lista vacía.
- La consulta no modifica los registros.

---

## 2.4.3 Obtener transacción por identificador

**Método:** `GET`

**Ruta:** `/payment-transactions/{transaction_id}`

**Autenticación:** Requerida.

### Descripción

Permite consultar una transacción específica mediante su identificador UUID.

El sistema busca la transacción utilizando su identificador y el identificador del usuario autenticado.

Si la transacción existe y pertenece al usuario, devuelve su información completa.

Cuando no se encuentra un registro que cumpla ambas condiciones, se devuelve un error `404 Not Found`.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Parámetros de ruta

| Parámetro | Tipo | Descripción |
|---|---|---|
| `transaction_id` | UUID | Identificador único de la transacción que se desea consultar. |

### Request

No requiere cuerpo de solicitud.

Ejemplo:

```http
GET /payment-transactions/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Response – 200 OK

```json
{
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "subscription_id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
  "payment_method_id": "d4e5f6a7-b8c9-0123-def0-234567890123",
  "provider": "mock",
  "provider_transaction_id": "mock_tx_example",
  "transaction_type": "initial",
  "amount": "199.00",
  "currency": "MXN",
  "status": "succeeded",
  "description": "Payment processed successfully",
  "failure_reason": null,
  "billing_period_start": "2026-12-03T16:00:00Z",
  "billing_period_end": "2027-01-03T16:00:00Z",
  "processed_at": "2026-12-03T16:00:05Z",
  "created_at": "2026-12-03T16:00:00Z"
}
```

### Response – 404 Not Found

Cuando la transacción no existe o no pertenece al usuario:

```json
{
  "detail": "Payment transaction not found"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Transacción obtenida correctamente. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `403 Forbidden` | No se proporcionaron credenciales o no se utilizó el esquema Bearer requerido. |
| `404 Not Found` | La transacción no existe o no pertenece al usuario autenticado. |
| `422 Unprocessable Entity` | El identificador enviado no tiene un formato UUID válido. |
| `500 Internal Server Error` | Error interno durante la consulta. |

### Consideraciones

- La búsqueda se realiza mediante el UUID de la transacción.
- Se comprueba que la transacción pertenezca al usuario autenticado.
- No se permite consultar transacciones pertenecientes a otras cuentas.
- La consulta no modifica los registros almacenados.

---

## 2.5 Comprobar estado del servicio

**Método:** `GET`

**Ruta:** `/health`

**Autenticación:** No requerida.

### Descripción

Permite comprobar que la aplicación SubscriptionService responde correctamente a las solicitudes HTTP.

Este endpoint devuelve información básica sobre el estado de la aplicación y el nombre del servicio configurado.

No requiere autenticación, parámetros ni cuerpo de solicitud.

### Request

No requiere headers de autenticación ni cuerpo de solicitud.

### Response – 200 OK

```json
{
  "status": "ok",
  "service": "Subscription Service"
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
- No representa una comprobación integral del estado de PostgreSQL ni del proveedor de pagos.

---

# 3. Resumen de endpoints

| # | Método | Endpoint | Descripción | Autenticación |
|---|---|---|---|---|
| 1 | `GET` | `/plans/` | Consultar planes disponibles. | No |
| 2 | `GET` | `/plans/{plan_code}` | Consultar un plan por código. | No |
| 3 | `GET` | `/subscriptions/current` | Consultar suscripción actual. | Sí |
| 4 | `POST` | `/subscriptions/` | Contratar un plan. | Sí |
| 5 | `PATCH` | `/subscriptions/plan` | Cambiar plan de suscripción. | Sí |
| 6 | `POST` | `/subscriptions/cancel` | Solicitar cancelación de suscripción. | Sí |
| 7 | `POST` | `/subscriptions/pause` | Pausar suscripción. | Sí |
| 8 | `GET` | `/payment-methods/` | Consultar métodos de pago. | Sí |
| 9 | `GET` | `/payment-methods/{payment_method_id}` | Consultar método de pago. | Sí |
| 10 | `POST` | `/payment-methods/` | Registrar método de pago. | Sí |
| 11 | `PUT` | `/payment-methods/{payment_method_id}` | Actualizar método de pago. | Sí |
| 12 | `PATCH` | `/payment-methods/{payment_method_id}/default` | Establecer método predeterminado. | Sí |
| 13 | `DELETE` | `/payment-methods/{payment_method_id}` | Desactivar método de pago. | Sí |
| 14 | `GET` | `/payment-transactions/` | Consultar historial de pagos. | Sí |
| 15 | `GET` | `/payment-transactions/subscription/{subscription_id}` | Consultar pagos por suscripción. | Sí |
| 16 | `GET` | `/payment-transactions/{transaction_id}` | Consultar una transacción. | Sí |
| 17 | `GET` | `/health` | Comprobar el estado del servicio. | No |

---

# 4. Validaciones de entrada

SubscriptionService utiliza Pydantic para validar los datos recibidos en las solicitudes.

Las validaciones se encuentran distribuidas en los esquemas:

- `PaymentMethodCreate`
- `PaymentMethodUpdate`
- `SubscriptionCreate`
- `SubscriptionChangePlan`

Los esquemas de planes y transacciones también utilizan tipos restringidos para definir los valores permitidos en sus respuestas.

## 4.1 Validación de métodos de pago

### Registro de métodos de pago

El esquema `PaymentMethodCreate` contiene los siguientes campos:

| Campo | Tipo | Obligatorio | Validaciones |
|---|---|---|---|
| `cardholder_name` | String | Sí | Mínimo 1 y máximo 100 caracteres. |
| `card_brand` | String | Sí | Mínimo 1 y máximo 30 caracteres. |
| `last_four` | String | Sí | Debe contener exactamente cuatro dígitos. |
| `expiration_month` | Integer | Sí | Entre 1 y 12. |
| `expiration_year` | Integer | Sí | Mayor o igual a 2000. |
| `is_default` | Boolean | No | Valor predeterminado `false`. |

Los campos `cardholder_name` y `card_brand` eliminan espacios al principio y al final.

### Actualización de métodos de pago

El esquema `PaymentMethodUpdate` permite modificar:

| Campo | Tipo | Obligatorio | Validaciones |
|---|---|---|---|
| `cardholder_name` | String o null | No | Mínimo 1 y máximo 100 caracteres cuando contiene texto. |
| `expiration_month` | Integer o null | No | Entre 1 y 12 cuando contiene un valor. |
| `expiration_year` | Integer o null | No | Mayor o igual a 2000 cuando contiene un valor. |
| `is_default` | Boolean o null | No | Valor booleano. |

El esquema comprueba que se proporcione al menos un campo.

Los valores `null` se excluyen posteriormente al construir los datos de actualización.

Cuando no queda ningún campo válido, el servicio devuelve:

```json
{
  "detail": "No valid fields were provided"
}
```

### Consideraciones

- No se recibe el número completo de tarjeta.
- No se recibe el código de seguridad CVV.
- Solamente se solicita el último conjunto de cuatro dígitos.
- El esquema no restringe la marca a una lista específica de proveedores de tarjetas.
- El año de expiración únicamente se valida para que sea mayor o igual a 2000.
- No se observa una validación adicional que compruebe si la tarjeta ya expiró.

## 4.2 Validación de planes

El esquema `PlanCode` restringe los códigos permitidos:

```text
free
pro
mega
```

El esquema `PlanCategory` restringe las categorías permitidas:

```text
individual
```

El esquema `AIModelTier` restringe los niveles de inteligencia artificial:

```text
basic
advanced
```

Los planes también contienen límites numéricos para las consultas de inteligencia artificial y los recursos de la plataforma.

## 4.3 Validación de suscripciones

El esquema `SubscriptionCreate` contiene:

| Campo | Tipo | Obligatorio | Valor predeterminado |
|---|---|---|---|
| `plan_code` | PlanCode | Sí | Ninguno |
| `auto_renew` | Boolean | No | `true` |

El esquema `SubscriptionChangePlan` contiene:

| Campo | Tipo | Obligatorio |
|---|---|---|
| `plan_code` | PlanCode | Sí |

### Estados permitidos

El tipo `SubscriptionStatus` restringe los estados de las suscripciones:

```text
active
paused
past_due
canceled
```

### Ciclo de facturación

El tipo `BillingCycle` permite:

```text
monthly
```

Actualmente, el servicio implementa un ciclo de facturación mensual.

## 4.4 Validación de transacciones

El tipo `TransactionType` establece los siguientes tipos de transacción:

```text
initial
renewal
plan_change
```

El tipo `TransactionStatus` establece los siguientes estados:

```text
pending
succeeded
failed
refunded
```

Estos tipos restringen los valores utilizados por el esquema de respuesta.

El modelo de base de datos también establece restricciones para impedir estados y tipos diferentes a los permitidos.

## 4.5 Validaciones de respuesta

Los esquemas de respuesta establecen la estructura de los datos devueltos por cada módulo.

### PlanResponse

| Campo | Tipo |
|---|---|
| `id` | UUID |
| `code` | PlanCode |
| `name` | String |
| `category` | PlanCategory |
| `description` | String o null |
| `price` | Decimal |
| `currency` | String |
| `ai_model_tier` | AIModelTier |
| `monthly_ai_queries` | Integer |
| `max_books` | Integer |
| `max_notes_per_book` | Integer |
| `max_attachments_per_note` | Integer |
| `is_active` | Boolean |
| `created_at` | DateTime |
| `updated_at` | DateTime |

### SubscriptionResponse

| Campo | Tipo |
|---|---|
| `id` | UUID |
| `user_id` | UUID |
| `plan_id` | UUID |
| `status` | SubscriptionStatus |
| `billing_cycle` | BillingCycle |
| `current_period_start` | DateTime |
| `current_period_end` | DateTime |
| `auto_renew` | Boolean |
| `cancel_at_period_end` | Boolean |
| `cancellation_requested_at` | DateTime o null |
| `paused_at` | DateTime o null |
| `created_at` | DateTime |
| `updated_at` | DateTime |

### PaymentMethodResponse

| Campo | Tipo |
|---|---|
| `id` | UUID |
| `user_id` | UUID |
| `provider` | String |
| `cardholder_name` | String |
| `card_brand` | String |
| `last_four` | String |
| `expiration_month` | Integer |
| `expiration_year` | Integer |
| `is_default` | Boolean |
| `is_active` | Boolean |
| `created_at` | DateTime |
| `updated_at` | DateTime |

### PaymentTransactionResponse

| Campo | Tipo |
|---|---|
| `id` | UUID |
| `user_id` | UUID |
| `subscription_id` | UUID |
| `payment_method_id` | UUID o null |
| `provider` | String |
| `provider_transaction_id` | String |
| `transaction_type` | TransactionType |
| `amount` | Decimal |
| `currency` | String |
| `status` | TransactionStatus |
| `description` | String o null |
| `failure_reason` | String o null |
| `billing_period_start` | DateTime o null |
| `billing_period_end` | DateTime o null |
| `processed_at` | DateTime o null |
| `created_at` | DateTime |

Los esquemas de respuesta utilizan `ConfigDict(from_attributes=True)` para permitir su construcción a partir de los modelos SQLAlchemy.

## 4.6 Consideraciones generales

- Los datos de entrada se validan mediante Pydantic.
- Los códigos de plan están restringidos a tres valores.
- La categoría disponible actualmente es `individual`.
- Los importes utilizan el tipo `Decimal`.
- Los identificadores utilizan UUID.
- Los estados de suscripción y transacción se encuentran restringidos.
- Las reglas de negocio se verifican adicionalmente en los servicios.
- Las restricciones de la base de datos complementan las validaciones de entrada.
- FastAPI utiliza respuestas `422 Unprocessable Entity` para errores de validación de solicitudes.

---

# 5. Seguridad

SubscriptionService implementa mecanismos de autenticación y control de acceso para proteger las suscripciones, métodos de pago e historial de transacciones de los usuarios.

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

El valor debe ser una cadena que pueda convertirse a UUID.

Si el claim no existe o contiene un valor inválido, la solicitud es rechazada.

Esto permite que las operaciones utilicen directamente la identidad del usuario autenticado.

## 5.4 Protección de información por usuario

El servicio utiliza el identificador `user_id` para separar la información de cada cuenta.

Este control se aplica en las consultas de:

- Métodos de pago.
- Suscripciones.
- Transacciones.
- Historial de pagos.

Las operaciones individuales verifican que los registros pertenezcan al usuario autenticado.

Esto evita consultar o modificar recursos de otras cuentas mediante el conocimiento de sus identificadores UUID.

## 5.5 Protección de métodos de pago

El servicio no almacena el número completo de las tarjetas.

La información registrada incluye:

- Nombre del titular.
- Marca de tarjeta.
- Últimos cuatro dígitos.
- Mes de expiración.
- Año de expiración.

El identificador del proveedor se genera internamente utilizando un prefijo y un UUID aleatorio.

El proveedor utilizado actualmente es `mock`.

No se observa almacenamiento de CVV ni de credenciales bancarias en los modelos compartidos.

## 5.6 Manejo de métodos predeterminados

El servicio administra el estado `is_default` para identificar el método de pago preferido de cada usuario.

Cuando se establece un método como predeterminado, se desmarcan los demás métodos activos.

Al desactivar un método predeterminado, se intenta seleccionar otro método activo como reemplazo.

Esta lógica permite mantener un método de pago seleccionado cuando existen otras opciones disponibles.

## 5.7 Manejo de transacciones

El servicio utiliza transacciones de base de datos para mantener la integridad de las operaciones relacionadas con suscripciones y pagos.

Las operaciones de escritura utilizan `commit()` para confirmar los cambios y `rollback()` en caso de excepciones dentro de los bloques transaccionales correspondientes.

También se registran las transacciones de pago con información del proveedor y resultado del procesamiento.

## 5.8 Consideraciones de seguridad

- Los endpoints de suscripciones, métodos de pago y transacciones requieren autenticación JWT.
- Los planes disponibles pueden consultarse sin autenticación.
- Las operaciones protegidas utilizan el identificador obtenido del token.
- Las consultas individuales comprueban la propiedad de los registros.
- La clave secreta se obtiene de la configuración externa.
- No se almacena el número completo de la tarjeta.
- No se solicita ni almacena el CVV.
- Los métodos desactivados dejan de aparecer en las consultas de métodos activos.
- No se observa una implementación propia de emisión o renovación de tokens.
- El proveedor actual de pagos es simulado y no representa una pasarela bancaria real.

---

# 6. Base de datos y configuración

SubscriptionService utiliza SQLAlchemy ORM para interactuar con PostgreSQL.

El servicio administra cuatro tablas principales:

```text
plans
subscriptions
payment_methods
payment_transactions
```

## 6.1 Modelo Plan

El modelo `Plan` representa los planes disponibles dentro de Nootra.

Nombre de la tabla:

```text
plans
```

### Estructura de la tabla

| Campo | Tipo de dato | Restricciones | Descripción |
|---|---|---|---|
| `id` | UUID | Primary Key, no nulo | Identificador único del plan. |
| `code` | VARCHAR(20) | Único, no nulo, indexado | Código del plan. |
| `name` | VARCHAR(50) | No nulo | Nombre del plan. |
| `category` | VARCHAR(30) | No nulo, predeterminado `individual` | Categoría del plan. |
| `description` | TEXT | Nullable | Descripción del plan. |
| `price` | NUMERIC(10,2) | No nulo, predeterminado `0.00` | Precio del plan. |
| `currency` | VARCHAR(3) | No nulo, predeterminado `MXN` | Moneda del precio. |
| `ai_model_tier` | VARCHAR(20) | No nulo | Nivel del modelo de inteligencia artificial. |
| `monthly_ai_queries` | INTEGER | No nulo | Cantidad de consultas de IA permitidas al mes. |
| `max_books` | INTEGER | No nulo | Cantidad máxima de libros permitidos. |
| `max_notes_per_book` | INTEGER | No nulo | Cantidad máxima de notas por libro. |
| `max_attachments_per_note` | INTEGER | No nulo | Cantidad máxima de archivos adjuntos por nota. |
| `is_active` | BOOLEAN | No nulo, predeterminado `true` | Indica si el plan está disponible. |
| `created_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha de creación. |
| `updated_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha de última actualización. |

### Consideraciones del modelo

- Cada plan recibe un UUID como identificador.
- El campo `code` es único.
- Los planes pertenecen a una categoría.
- El precio utiliza el tipo `Numeric(10,2)`.
- La moneda predeterminada es `MXN`.
- Los planes pueden utilizar el nivel de IA `basic` o `advanced`.
- Se almacenan límites relacionados con las funcionalidades de Nootra.
- Los planes activos se identifican mediante `is_active = true`.
- El modelo incorpora restricciones para impedir precios negativos.
- El modelo también comprueba que los límites numéricos no sean negativos.

### Restricciones

| Restricción | Descripción |
|---|---|
| `ck_plans_ai_model_tier` | Solamente permite `basic` o `advanced`. |
| `ck_plans_price_nonnegative` | Impide precios negativos. |
| `ck_plans_ai_queries_nonnegative` | Impide cantidades negativas de consultas de IA. |
| `ck_plans_limits_nonnegative` | Impide límites negativos de libros, notas y archivos adjuntos. |

## 6.2 Modelo Subscription

El modelo `Subscription` representa la suscripción contratada por un usuario.

Nombre de la tabla:

```text
subscriptions
```

### Estructura de la tabla

| Campo | Tipo de dato | Restricciones | Descripción |
|---|---|---|---|
| `id` | UUID | Primary Key, no nulo | Identificador único de la suscripción. |
| `user_id` | UUID | No nulo, indexado | Identificador del usuario propietario. |
| `plan_id` | UUID | Foreign Key, no nulo | Identificador del plan contratado. |
| `status` | VARCHAR(20) | No nulo, predeterminado `active` | Estado de la suscripción. |
| `billing_cycle` | VARCHAR(20) | No nulo, predeterminado `monthly` | Ciclo de facturación. |
| `current_period_start` | TIMESTAMP WITH TIME ZONE | No nulo | Inicio del periodo actual. |
| `current_period_end` | TIMESTAMP WITH TIME ZONE | No nulo | Finalización del periodo actual. |
| `auto_renew` | BOOLEAN | No nulo, predeterminado `true` | Indica si la suscripción tiene renovación automática. |
| `cancel_at_period_end` | BOOLEAN | No nulo, predeterminado `false` | Indica si la cancelación está programada para el final del periodo. |
| `cancellation_requested_at` | TIMESTAMP WITH TIME ZONE | Nullable | Fecha de solicitud de cancelación. |
| `paused_at` | TIMESTAMP WITH TIME ZONE | Nullable | Fecha de pausa de la suscripción. |
| `created_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha de creación. |
| `updated_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha de última actualización. |

### Consideraciones del modelo

- Cada suscripción recibe un UUID como identificador.
- El campo `user_id` identifica al propietario.
- El campo `plan_id` referencia un plan existente.
- El ciclo de facturación implementado es mensual.
- Los periodos deben mantener una fecha de finalización posterior a la fecha de inicio.
- El estado predeterminado es `active`.
- La renovación automática se encuentra habilitada inicialmente.
- La cancelación al finalizar el periodo está desactivada inicialmente.
- Se registran las fechas relacionadas con la cancelación y pausa.
- El modelo utiliza un índice compuesto para facilitar consultas por usuario y estado.

La columna `user_id` utiliza el mismo UUID empleado por AuthService, pero no se declara una clave foránea hacia la base de datos de autenticación.

La columna `plan_id` sí establece una relación mediante una clave foránea con la tabla `plans`.

### Estados permitidos

```text
active
paused
past_due
canceled
```

### Restricciones

| Restricción | Descripción |
|---|---|
| `ck_subscriptions_status` | Limita los estados a los valores permitidos. |
| `ck_subscriptions_billing_cycle` | Actualmente permite únicamente `monthly`. |
| `ck_subscriptions_period` | Exige que el periodo termine después de su fecha de inicio. |

## 6.3 Modelo PaymentMethod

El modelo `PaymentMethod` representa un método de pago registrado por un usuario.

Nombre de la tabla:

```text
payment_methods
```

### Estructura de la tabla

| Campo | Tipo de dato | Restricciones | Descripción |
|---|---|---|---|
| `id` | UUID | Primary Key, no nulo | Identificador del método de pago. |
| `user_id` | UUID | No nulo, indexado | Identificador del propietario. |
| `provider` | VARCHAR(30) | No nulo, predeterminado `mock` | Proveedor de pagos. |
| `provider_payment_method_id` | VARCHAR(100) | Único, no nulo | Identificador generado por el proveedor. |
| `cardholder_name` | VARCHAR(100) | No nulo | Nombre del titular. |
| `card_brand` | VARCHAR(30) | No nulo | Marca de la tarjeta. |
| `last_four` | VARCHAR(4) | No nulo | Últimos cuatro dígitos. |
| `expiration_month` | INTEGER | No nulo | Mes de expiración. |
| `expiration_year` | INTEGER | No nulo | Año de expiración. |
| `is_default` | BOOLEAN | No nulo, predeterminado `false` | Indica si es el método predeterminado. |
| `is_active` | BOOLEAN | No nulo, predeterminado `true` | Indica si el método está activo. |
| `created_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha de creación. |
| `updated_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha de última actualización. |

### Consideraciones del modelo

- Cada método de pago recibe un UUID.
- El proveedor predeterminado es `mock`.
- El identificador del proveedor debe ser único.
- El sistema almacena únicamente los últimos cuatro dígitos.
- El método se registra como activo por defecto.
- El campo `is_default` permite identificar el método preferido.
- Los métodos desactivados permanecen almacenados en la base de datos.

### Restricciones

| Restricción | Descripción |
|---|---|
| `ck_payment_methods_last_four` | Comprueba que el campo tenga cuatro caracteres. |
| `ck_payment_methods_expiration_month` | Limita el mes de expiración entre 1 y 12. |
| `ck_payment_methods_expiration_year` | Impide años de expiración menores a 2000. |

## 6.4 Modelo PaymentTransaction

El modelo `PaymentTransaction` representa una transacción relacionada con una suscripción.

Nombre de la tabla:

```text
payment_transactions
```

### Estructura de la tabla

| Campo | Tipo de dato | Restricciones | Descripción |
|---|---|---|---|
| `id` | UUID | Primary Key, no nulo | Identificador de la transacción. |
| `user_id` | UUID | No nulo, indexado | Identificador del usuario. |
| `subscription_id` | UUID | Foreign Key, no nulo, indexado | Suscripción relacionada. |
| `payment_method_id` | UUID | Foreign Key, nullable | Método de pago utilizado. |
| `provider` | VARCHAR(30) | No nulo, predeterminado `mock` | Proveedor del pago. |
| `provider_transaction_id` | VARCHAR(100) | Único, no nulo | Identificador de la transacción en el proveedor. |
| `transaction_type` | VARCHAR(20) | No nulo | Tipo de transacción. |
| `amount` | NUMERIC(10,2) | No nulo | Importe de la operación. |
| `currency` | VARCHAR(3) | No nulo, predeterminado `MXN` | Moneda utilizada. |
| `status` | VARCHAR(20) | No nulo, predeterminado `pending` | Estado de la transacción. |
| `description` | TEXT | Nullable | Descripción del resultado. |
| `failure_reason` | TEXT | Nullable | Motivo del fallo, cuando existe. |
| `billing_period_start` | TIMESTAMP WITH TIME ZONE | Nullable | Inicio del periodo de facturación. |
| `billing_period_end` | TIMESTAMP WITH TIME ZONE | Nullable | Finalización del periodo de facturación. |
| `processed_at` | TIMESTAMP WITH TIME ZONE | Nullable | Fecha de procesamiento. |
| `created_at` | TIMESTAMP WITH TIME ZONE | No nulo | Fecha de creación. |

### Consideraciones del modelo

- Cada transacción recibe un UUID.
- Cada transacción está asociada a un usuario.
- La transacción debe estar relacionada con una suscripción.
- El método de pago puede ser nulo.
- El proveedor predeterminado es `mock`.
- El identificador de transacción del proveedor es único.
- Los importes utilizan `Numeric(10,2)`.
- La moneda predeterminada es `MXN`.
- Se almacenan los periodos de facturación relacionados con la operación.
- Se registra la fecha de procesamiento cuando corresponde.
- Se utiliza un índice para facilitar las consultas por usuario y fecha de creación.

### Relaciones entre tablas

La tabla `payment_transactions` utiliza las siguientes claves foráneas:

| Campo | Tabla relacionada | Comportamiento |
|---|---|---|
| `subscription_id` | `subscriptions.id` | `ON DELETE RESTRICT` |
| `payment_method_id` | `payment_methods.id` | `ON DELETE SET NULL` |

Esto significa que una suscripción relacionada con transacciones no puede eliminarse físicamente mientras existan referencias que lo impidan.

Cuando se elimina físicamente un método de pago relacionado con transacciones, la referencia correspondiente puede establecerse en `null`.

En la implementación actual, los métodos de pago se desactivan lógicamente en lugar de eliminarse físicamente.

### Tipos de transacción

```text
initial
renewal
plan_change
```

### Estados permitidos

```text
pending
succeeded
failed
refunded
```

### Restricciones

| Restricción | Descripción |
|---|---|
| `ck_payment_transactions_status` | Limita los estados a los valores permitidos. |
| `ck_payment_transactions_type` | Limita los tipos de transacción a los valores permitidos. |
| `ck_payment_transactions_amount` | Impide importes negativos. |
| `ck_payment_transactions_billing_period` | Cuando ambas fechas existen, la fecha final debe ser posterior a la inicial. |

## 6.5 Relaciones entre los modelos

SubscriptionService administra las relaciones internas entre planes, suscripciones, métodos de pago y transacciones.

Las relaciones principales son:

| Relación | Descripción |
|---|---|
| Usuario - Subscription | Una suscripción almacena el UUID del usuario propietario. |
| Plan - Subscription | Cada suscripción referencia un plan mediante `plan_id`. |
| Usuario - PaymentMethod | Cada método de pago almacena el UUID del propietario. |
| Usuario - PaymentTransaction | Cada transacción almacena el UUID del usuario. |
| Subscription - PaymentTransaction | Una transacción referencia la suscripción relacionada. |
| PaymentMethod - PaymentTransaction | Una transacción puede referenciar el método de pago utilizado. |

El identificador del usuario se comparte entre los microservicios mediante UUID.

La tabla `subscriptions` no establece una clave foránea externa hacia la base de datos de AuthService.

## 6.6 Repositorios

SubscriptionService mantiene separados los componentes encargados del acceso a datos.

### PlanRepository

El módulo `repositories/plan.py` se encarga de consultar los planes.

| Función | Responsabilidad |
|---|---|
| `get_active_plans()` | Obtener los planes activos de una categoría. |
| `get_by_code()` | Buscar un plan activo mediante su código y categoría. |
| `get_by_id()` | Buscar un plan activo mediante su UUID. |

Los planes se ordenan por precio ascendente cuando se consultan en conjunto.

### SubscriptionRepository

El módulo `repositories/subscription.py` administra los registros de suscripción.

| Función | Responsabilidad |
|---|---|
| `get_current_by_user()` | Obtener la suscripción actual del usuario. |
| `get_by_id()` | Buscar una suscripción mediante UUID y propietario. |
| `get_all_by_user()` | Obtener las suscripciones del usuario. |
| `create()` | Crear una nueva suscripción. |
| `update()` | Modificar los datos de una suscripción. |

La consulta de suscripción actual considera los estados `active`, `paused` y `past_due`.

### PaymentMethodRepository

El módulo `repositories/payment_method.py` administra los métodos de pago.

| Función | Responsabilidad |
|---|---|
| `get_all_by_user()` | Consultar los métodos activos de un usuario. |
| `get_by_id()` | Buscar un método activo mediante UUID y propietario. |
| `get_default_by_user()` | Obtener el método de pago predeterminado. |
| `clear_default()` | Quitar la condición de predeterminado de los métodos activos. |
| `create()` | Registrar un nuevo método de pago. |
| `update()` | Modificar los datos de un método de pago. |
| `deactivate()` | Desactivar un método de pago sin eliminar físicamente el registro. |

### PaymentTransactionRepository

El módulo `repositories/payment_transaction.py` administra las operaciones de consulta y persistencia de transacciones.

| Función | Responsabilidad |
|---|---|
| `get_all_by_user()` | Consultar todas las transacciones de un usuario. |
| `get_by_id()` | Obtener una transacción mediante UUID y propietario. |
| `get_by_subscription()` | Consultar transacciones asociadas a una suscripción. |
| `create()` | Registrar una nueva transacción. |
| `update()` | Modificar los datos de una transacción. |

## 6.7 Servicios de negocio

La lógica de negocio se distribuye en cuatro módulos principales.

### PlanService

El módulo `services/plan.py` contiene las operaciones de consulta de planes.

Sus funciones son:

- `get_plans()`: obtener planes activos por categoría.
- `get_plan_by_code()`: obtener un plan mediante su código y categoría.

### SubscriptionService

El módulo `services/subscription.py` contiene la lógica relacionada con la administración de suscripciones.

Sus funciones son:

| Función | Responsabilidad |
|---|---|
| `_add_one_month()` | Calcular la fecha correspondiente al siguiente periodo mensual. |
| `get_current_subscription()` | Consultar la suscripción actual del usuario. |
| `subscribe_to_plan()` | Contratar un plan y procesar el pago inicial cuando corresponde. |
| `change_plan()` | Cambiar el plan asociado a una suscripción. |
| `cancel_subscription()` | Programar la cancelación al finalizar el periodo actual. |
| `pause_subscription()` | Pausar una suscripción activa. |

La función `_add_one_month()` tiene en cuenta la cantidad de días del siguiente mes.

Si el día original no existe en el siguiente mes, utiliza el último día disponible.

Por ejemplo, una fecha situada al final de enero puede ajustarse al último día de febrero.

### PaymentMethodService

El módulo `services/payment_method.py` contiene la lógica de administración de métodos de pago.

Sus funciones son:

- `get_payment_methods()`: obtener los métodos activos.
- `get_payment_method()`: consultar un método específico.
- `create_payment_method()`: registrar un método y asignar su identificador simulado.
- `update_payment_method()`: actualizar datos permitidos.
- `set_default_payment_method()`: seleccionar el método predeterminado.
- `delete_payment_method()`: desactivar el método y seleccionar un reemplazo cuando corresponde.

### PaymentTransactionService

El módulo `services/payment_transaction.py` contiene las operaciones de consulta de transacciones.

Sus funciones son:

- `get_payment_transactions()`: consultar el historial general.
- `get_payment_transaction()`: consultar una transacción específica.
- `get_subscription_transactions()`: consultar transacciones de una suscripción.

## 6.8 Proveedor de pagos

El servicio utiliza `MockPaymentProvider` para simular operaciones de cobro.

Este componente se utiliza durante:

- La contratación inicial de planes de pago.
- Los cambios de plan.

El proveedor recibe información del método de pago y el importe que se desea procesar.

El resultado se utiliza para registrar una transacción con estado `succeeded` o `failed`.

El proveedor identificado en los registros es:

```text
mock
```

### Consideraciones

- Se trata de un proveedor simulado.
- No representa una conexión bancaria real.
- No se observa una integración con Stripe, PayPal u otra pasarela real en los archivos compartidos.
- El servicio registra los resultados de las operaciones de cobro mediante `PaymentTransaction`.
- La lógica específica de generación de identificadores y simulación de fallos depende de la implementación de `MockPaymentProvider`.

## 6.9 Gestión de sesiones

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

La sesión se cierra al finalizar el uso del recurso.

## 6.10 Configuración del servicio

El archivo `core/config.py` utiliza `pydantic-settings` para administrar los parámetros de configuración.

También utiliza `Path` para determinar la ubicación del directorio del microservicio.

El archivo `.env` se busca a partir de la ruta calculada mediante `BASE_DIR`.

### Parámetros de configuración

| Parámetro | Uso |
|---|---|
| `app_name` | Nombre de la aplicación. |
| `debug` | Activa o desactiva el modo de depuración. |
| `port` | Puerto configurado para el servicio. |
| `database_url` | Cadena de conexión con la base de datos. |
| `secret_key` | Clave secreta utilizada para validar JWT. |
| `jwt_algorithm` | Algoritmo autorizado para validar los tokens. |
| `jwt_issuer` | Emisor esperado de los tokens. |
| `jwt_audience` | Audiencia esperada de los tokens. |

Los valores sensibles deben mantenerse fuera del código fuente.

No se deben compartir ni publicar las credenciales de base de datos o las claves secretas utilizadas para validar los tokens.

## 6.11 Inicialización de la aplicación

El archivo `main.py` crea la instancia principal de FastAPI.

La aplicación se configura con:

| Propiedad | Valor |
|---|---|
| `title` | Valor obtenido de `settings.app_name`. |
| `description` | Service for managing subscriptions, plans and payments. |
| `version` | 1.0.0 |
| `debug` | Valor obtenido de `settings.debug`. |

Los cuatro routers se registran mediante:

```python
app.include_router(plan_router)
app.include_router(subscription_router)
app.include_router(payment_method_router)
app.include_router(payment_transaction_router)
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

SubscriptionService proporciona la funcionalidad de administración de planes, suscripciones y pagos dentro de la plataforma Nootra.

Su responsabilidad principal es controlar los planes disponibles para los usuarios, administrar las suscripciones contratadas y mantener un registro de los métodos de pago y transacciones realizadas.

Las funcionalidades implementadas permiten:

- Consultar los planes disponibles.
- Consultar un plan mediante su código.
- Consultar la suscripción actual.
- Contratar planes.
- Cambiar el plan de una suscripción.
- Solicitar la cancelación de una suscripción.
- Pausar suscripciones activas.
- Registrar métodos de pago.
- Consultar métodos de pago.
- Actualizar información de métodos de pago.
- Establecer un método de pago predeterminado.
- Desactivar métodos de pago.
- Consultar el historial general de pagos.
- Consultar transacciones por suscripción.
- Obtener transacciones mediante su identificador.
- Registrar los resultados de operaciones de pago.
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
- **Services:** implementan la lógica de negocio de planes, suscripciones, métodos de pago y transacciones.
- **Repositories:** realizan las operaciones de acceso a datos.
- **Providers:** contienen la integración con el proveedor de pagos utilizado por el servicio.
- **Dependencies:** proporcionan la autenticación y los recursos necesarios para ejecutar las solicitudes.
- **Core:** centraliza la configuración y los mecanismos de seguridad.
- **Database:** administra las conexiones y sesiones de SQLAlchemy.

SubscriptionService forma parte de la arquitectura de microservicios de Nootra y proporciona un componente independiente para administrar los planes, las suscripciones y los procesos de pago de los usuarios.