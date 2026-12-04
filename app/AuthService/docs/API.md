# AuthService – Documentación de API

## 1. Descripción general

AuthService es el microservicio encargado de gestionar la autenticación, autorización y administración de cuentas de usuario dentro de Nootra.

Permite registrar usuarios, iniciar sesión, renovar tokens de acceso, consultar y modificar información de las cuentas, administrar contraseñas, gestionar fotografías de perfil y recuperar el acceso mediante correo electrónico.

El servicio implementa mecanismos de seguridad como cifrado de información personal, hash de contraseñas, revocación de tokens y validación de solicitudes.

### 1.1 Tecnologías utilizadas

- ASP.NET Core 8
- C#
- Entity Framework Core
- PostgreSQL
- Redis
- JWT (JSON Web Tokens)
- BCrypt
- AES-GCM
- FluentValidation
- MailKit
- SkiaSharp
- Swagger / OpenAPI

### 1.2 URL base

```text
/api/User
```

Todos los endpoints están agrupados bajo el controlador `UserController`.

### 1.3 Autenticación

Los endpoints protegidos requieren un token JWT válido en la cabecera HTTP `Authorization`.

Formato:

```http
Authorization: Bearer {accessToken}
```

Los endpoints de registro, inicio de sesión, renovación de tokens y recuperación de contraseña no requieren un access token previo.

### 1.4 Tipos de contenido

| Tipo | Uso |
|---|---|
| `application/json` | Solicitudes y respuestas JSON. |
| `multipart/form-data` | Carga de fotografías de perfil. |

### 1.5 Consideraciones sobre los ejemplos

Los identificadores, tokens, fechas, correos electrónicos y demás valores incluidos en los ejemplos son ilustrativos. Representan la estructura de los datos y no valores reales generados por una ejecución del servicio.

---

# 2. Endpoints

## 2.1 Registrar usuario

**Método:** `POST`

**Ruta:** `/api/User/register`

**Autenticación:** No requerida.

### Descripción

Permite crear una nueva cuenta de usuario dentro de Nootra.

El usuario debe proporcionar un nombre de usuario, correo electrónico, contraseña, confirmación de contraseña y nombre completo.

El sistema valida los datos recibidos, comprueba que el correo electrónico y el nombre de usuario no estén registrados previamente y crea la cuenta.

Después del registro, se generan los tokens necesarios para autenticar al usuario.

### Request

```json
{
  "username": "miguel_dev",
  "email": "miguel@example.com",
  "password": "Password@123",
  "confirmPassword": "Password@123",
  "fullName": "Miguel Hernandez"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `username` | Obligatorio. Mínimo 5 y máximo 80 caracteres. |
| `email` | Obligatorio. Debe tener formato de correo electrónico y máximo 100 caracteres. |
| `password` | Obligatorio. Mínimo 6 y máximo 255 caracteres. |
| `password` | Debe contener al menos una mayúscula, una minúscula, un número y un carácter especial permitido. |
| `confirmPassword` | Obligatorio. Debe coincidir con `password`. |
| `fullName` | Obligatorio. Mínimo 2 y máximo 100 caracteres. |

Los caracteres especiales permitidos para la contraseña son:

```text
@ $ ! % . * ? &
```

### Response – 200 OK

Devuelve los datos básicos de la cuenta y los tokens de autenticación.

```json
{
  "user": {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "username": "miguel_dev",
    "email": "miguel@example.com",
    "fullName": "Miguel Hernandez"
  },
  "accessToken": "eyJhbGciOiJIUzI1NiIs...",
  "refreshToken": "refresh_token_example",
  "expiresAt": "2026-11-29T12:00:00Z"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Usuario registrado correctamente. |
| `400 Bad Request` | Los datos enviados no cumplen las validaciones. |
| `409 Conflict` | El correo electrónico o nombre de usuario ya está registrado. |
| `500 Internal Server Error` | Error interno durante el registro. |

---

## 2.2 Iniciar sesión

**Método:** `POST`

**Ruta:** `/api/User/login`

**Autenticación:** No requerida.

### Descripción

Permite autenticar a un usuario mediante su correo electrónico y contraseña.

El sistema comprueba que las credenciales sean correctas y que la cuenta se encuentre activa.

Si la autenticación es exitosa, genera un access token JWT y un refresh token para mantener la sesión del usuario.

### Request

```json
{
  "email": "miguel@example.com",
  "password": "Password@123"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `email` | Obligatorio. Debe tener formato de correo electrónico. |
| `password` | Obligatorio. Mínimo 6 caracteres. |

### Response – 200 OK

```json
{
  "user": {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "username": "miguel_dev",
    "email": "miguel@example.com",
    "fullName": "Miguel Hernandez"
  },
  "accessToken": "eyJhbGciOiJIUzI1NiIs...",
  "refreshToken": "refresh_token_example",
  "expiresAt": "2026-11-29T12:00:00Z"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Inicio de sesión exitoso. |
| `400 Bad Request` | Los datos enviados no cumplen las validaciones. |
| `401 Unauthorized` | Credenciales incorrectas o cuenta inactiva. |
| `500 Internal Server Error` | Error interno durante la autenticación. |

---

## 2.3 Renovar token de acceso

**Método:** `POST`

**Ruta:** `/api/User/refresh`

**Autenticación:** No requiere access token. Requiere un refresh token válido.

### Descripción

Permite obtener un nuevo access token cuando el token de acceso actual ha expirado.

El usuario debe proporcionar su refresh token. El sistema verifica que sea válido, que no haya expirado y que corresponda a una sesión vigente.

Cuando la operación es exitosa, se genera un nuevo access token y se realiza la rotación del refresh token.

### Request

```json
{
  "refreshToken": "refresh_token_example"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `refreshToken` | Obligatorio. No puede estar vacío. |

### Response – 200 OK

```json
{
  "user": {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "username": "miguel_dev",
    "email": "miguel@example.com",
    "fullName": "Miguel Hernandez"
  },
  "accessToken": "new_access_token_example",
  "refreshToken": "new_refresh_token_example",
  "expiresAt": "2026-11-29T13:00:00Z"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Tokens renovados correctamente. |
| `400 Bad Request` | El refresh token no cumple las validaciones. |
| `401 Unauthorized` | Refresh token inválido, expirado o utilizado previamente. |
| `500 Internal Server Error` | Error interno durante la renovación. |

### Consideraciones

- El refresh token tiene una vigencia de 7 días.
- Se utiliza rotación de refresh tokens.
- Un refresh token anterior deja de ser válido después de una renovación exitosa.

---

## 2.4 Obtener información de la cuenta

**Método:** `GET`

**Ruta:** `/api/User/account`

**Autenticación:** Requerida.

### Descripción

Permite consultar la información del usuario autenticado.

El sistema obtiene el identificador del usuario a partir de los claims del JWT y recupera los datos correspondientes a su cuenta.

La información personal almacenada mediante cifrado se descifra para poder devolverla en la respuesta.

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
  "username": "miguel_dev",
  "email": "miguel@example.com",
  "fullName": "Miguel Hernandez",
  "biography": "Estudiante de ingeniería de software.",
  "profilePictureUrl": "/images/default.png",
  "phoneNumber": "5512345678",
  "country": "Mexico",
  "city": "Ciudad de Mexico",
  "institution": "Universidad",
  "career": "Ingenieria en Software",
  "studentId": "20260001",
  "isActive": true,
  "isVerified": false,
  "isEmailVerified": false,
  "createdAt": "2026-10-01T10:00:00Z",
  "updatedAt": "2026-11-20T15:30:00Z",
  "lastLogin": "2026-11-29T09:00:00Z"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Información de la cuenta obtenida correctamente. |
| `401 Unauthorized` | Token inválido o identificador de usuario incorrecto. |
| `404 Not Found` | No se encontró la cuenta del usuario. |
| `500 Internal Server Error` | Error interno al consultar la cuenta. |

---

## 2.5 Cerrar sesión

**Método:** `POST`

**Ruta:** `/api/User/logout`

**Autenticación:** Requerida.

### Descripción

Permite cerrar la sesión del usuario autenticado.

El sistema obtiene el identificador único del token JWT y lo agrega a una lista de tokens revocados almacenada en Redis.

También elimina el refresh token almacenado para impedir que se pueda renovar la sesión.

El tiempo de permanencia del token en la lista de revocación corresponde al tiempo restante de vigencia del access token.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

No requiere cuerpo de solicitud.

### Response – 200 OK

```json
{
  "message": "Logged out successfully."
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Sesión cerrada correctamente. |
| `401 Unauthorized` | Token inválido, expirado o con claims requeridos ausentes. |
| `500 Internal Server Error` | Error interno durante el cierre de sesión. |

### Consideraciones

- El access token se agrega a la lista de revocación de Redis.
- El refresh token almacenado se elimina.
- El access token revocado ya no puede utilizarse para acceder a endpoints protegidos.

---

## 2.6 Cambiar contraseña

**Método:** `PUT`

**Ruta:** `/api/User/password`

**Autenticación:** Requerida.

### Descripción

Permite modificar la contraseña de la cuenta autenticada.

El usuario debe proporcionar su contraseña actual, la nueva contraseña y su confirmación.

El sistema verifica la contraseña actual, valida los requisitos de la nueva contraseña y comprueba que sea diferente de la anterior.

Cuando la operación finaliza correctamente, se actualiza el hash de la contraseña y se invalida la sesión anterior mediante el mecanismo de revocación de tokens.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

```json
{
  "currentPassword": "Password@123",
  "newPassword": "NewPassword@456",
  "confirmPassword": "NewPassword@456"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `currentPassword` | Obligatorio. |
| `newPassword` | Obligatorio. Mínimo 6 y máximo 255 caracteres. |
| `newPassword` | Debe contener al menos una mayúscula, una minúscula, un número y un carácter especial. |
| `newPassword` | Debe ser diferente de la contraseña actual. |
| `confirmPassword` | Obligatorio. Debe coincidir con `newPassword`. |

### Response – 200 OK

```json
{
  "message": "Password changed successfully."
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Contraseña modificada correctamente. |
| `400 Bad Request` | Los datos no cumplen las validaciones o la nueva contraseña es igual a la actual. |
| `401 Unauthorized` | Token inválido o contraseña actual incorrecta. |
| `404 Not Found` | Usuario inexistente o cuenta inactiva. |
| `500 Internal Server Error` | Error interno durante el cambio de contraseña. |

### Consideraciones

- La contraseña se almacena mediante hash BCrypt.
- La sesión anterior se invalida.
- El refresh token almacenado se elimina.

---

## 2.7 Eliminar cuenta

**Método:** `DELETE`

**Ruta:** `/api/User/account`

**Autenticación:** Requerida.

### Descripción

Permite eliminar la cuenta del usuario autenticado.

Para realizar la operación, el usuario debe proporcionar su contraseña actual.

El sistema verifica la identidad del usuario, valida sus credenciales y revoca el token de acceso antes de eliminar la cuenta.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

```json
{
  "password": "Password@123"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `password` | Obligatorio. |

### Response – 200 OK

```json
{
  "message": "Account deleted successfully."
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Cuenta eliminada correctamente. |
| `400 Bad Request` | La contraseña no cumple las validaciones. |
| `401 Unauthorized` | Token inválido o contraseña incorrecta. |
| `404 Not Found` | Usuario inexistente. |
| `500 Internal Server Error` | Error interno durante la eliminación. |

### Consideraciones

- Se verifica la contraseña antes de eliminar la cuenta.
- El token de acceso se revoca.
- El refresh token se invalida durante el proceso de eliminación.

---

## 2.8 Actualizar información de la cuenta

**Método:** `PATCH`

**Ruta:** `/api/User/account`

**Autenticación:** Requerida.

### Descripción

Permite modificar los datos personales y académicos del usuario autenticado.

El usuario puede enviar uno o varios campos para actualizar su información sin necesidad de proporcionar todos los datos de la cuenta.

El sistema valida los campos recibidos, verifica que el nombre de usuario y el correo electrónico no estén registrados por otra cuenta y actualiza la información correspondiente.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

Todos los campos son opcionales.

```json
{
  "username": "miguel_dev",
  "email": "miguel@example.com",
  "fullName": "Miguel Hernandez",
  "biography": "Estudiante de ingeniería de software y desarrollador.",
  "phoneNumber": "5512345678",
  "country": "Mexico",
  "city": "Ciudad de Mexico",
  "institution": "Universidad",
  "career": "Ingenieria en Software",
  "studentId": "20260001"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `username` | Si se proporciona, no puede estar vacío. Mínimo 5 y máximo 80 caracteres. |
| `email` | Si se proporciona, no puede estar vacío. Debe tener formato de correo electrónico y máximo 100 caracteres. |
| `fullName` | Si se proporciona, no puede estar vacío. Mínimo 2 y máximo 100 caracteres. |
| `biography` | Máximo 2000 caracteres. |
| `phoneNumber` | Máximo 30 caracteres. |
| `country` | Máximo 100 caracteres. |
| `city` | Máximo 100 caracteres. |
| `institution` | Máximo 200 caracteres. |
| `career` | Máximo 150 caracteres. |
| `studentId` | Máximo 100 caracteres. |

Los campos no enviados o cuyo valor sea `null` no se someten a validación.

Los campos `username`, `email` y `fullName` no pueden enviarse como cadenas vacías.

### Response – 200 OK

```json
{
  "message": "Account updated successfully.",
  "account": {
    "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "username": "miguel_dev",
    "email": "miguel@example.com",
    "fullName": "Miguel Hernandez",
    "biography": "Estudiante de ingeniería de software y desarrollador.",
    "profilePictureUrl": "/images/default.png",
    "phoneNumber": "5512345678",
    "country": "Mexico",
    "city": "Ciudad de Mexico",
    "institution": "Universidad",
    "career": "Ingenieria en Software",
    "studentId": "20260001",
    "isActive": true,
    "isVerified": false,
    "isEmailVerified": false,
    "createdAt": "2026-10-01T10:00:00Z",
    "updatedAt": "2026-11-29T10:00:00Z",
    "lastLogin": "2026-11-29T09:00:00Z"
  }
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Información de la cuenta actualizada correctamente. |
| `400 Bad Request` | Los datos enviados no cumplen las validaciones. |
| `401 Unauthorized` | Identificador de usuario inválido o token no autorizado. |
| `404 Not Found` | Cuenta inexistente o inactiva. |
| `409 Conflict` | El correo electrónico o nombre de usuario ya pertenece a otra cuenta. |
| `500 Internal Server Error` | Error interno durante la actualización. |

### Consideraciones

- Los campos son opcionales.
- Los datos personales correspondientes se almacenan cifrados.
- El sistema comprueba los conflictos de correo electrónico y nombre de usuario.

---

## 2.9 Subir fotografía de perfil

**Método:** `POST`

**Ruta:** `/api/User/account/profile-picture`

**Autenticación:** Requerida.

### Descripción

Permite cargar o reemplazar la fotografía de perfil del usuario autenticado.

El usuario debe enviar un archivo de imagen utilizando `multipart/form-data`.

El sistema comprueba que el archivo sea válido, verifica su tamaño y procesa la imagen para almacenarla en formato PNG.

La fotografía se almacena asociada al identificador del usuario y se devuelve la ruta de acceso correspondiente.

### Headers

```http
Authorization: Bearer {accessToken}
Content-Type: multipart/form-data
```

### Request

El cuerpo de la solicitud debe contener el campo:

| Campo | Tipo | Descripción |
|---|---|---|
| `file` | File | Archivo de imagen que se desea utilizar como fotografía de perfil. |

Ejemplo de configuración en Postman:

```text
Body -> form-data

Key: file
Type: File
Value: fotografia.jpg
```

### Validaciones y restricciones

- El archivo debe ser una imagen válida.
- El archivo debe poder decodificarse correctamente.
- Se comprueban las dimensiones de la imagen.
- El tamaño máximo permitido por el servicio es de 5 MiB.
- La imagen se convierte a formato PNG antes de almacenarse.

### Response – 200 OK

```json
{
  "message": "Profile picture uploaded successfully.",
  "profilePictureUrl": "/uploads/profile-pictures/a1b2c3d4-e5f6-7890-abcd-ef1234567890.png"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Fotografía de perfil cargada correctamente. |
| `400 Bad Request` | Archivo inválido, imagen incorrecta o tamaño superior al permitido. |
| `401 Unauthorized` | Token inválido o usuario no autorizado. |
| `404 Not Found` | Usuario inexistente. |
| `500 Internal Server Error` | Error interno durante el procesamiento o almacenamiento de la imagen. |

### Consideraciones

- El límite efectivo establecido por el servicio es de 5 MiB.
- El controlador establece un límite de solicitud de 6 MB.
- Las imágenes se convierten a PNG.
- El archivo se almacena en la ruta `/uploads/profile-pictures/`.

---

## 2.10 Obtener fotografía de perfil

**Método:** `GET`

**Ruta:** `/api/User/account/profile-picture`

**Autenticación:** Requerida.

### Descripción

Permite obtener la URL de la fotografía de perfil del usuario autenticado.

Si el usuario todavía no ha cargado una fotografía, el sistema devuelve la ruta de la imagen predeterminada.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

No requiere cuerpo de solicitud.

### Response – 200 OK

Cuando el usuario tiene una fotografía personalizada:

```json
{
  "profilePictureUrl": "/uploads/profile-pictures/a1b2c3d4-e5f6-7890-abcd-ef1234567890.png"
}
```

Cuando el usuario no tiene una fotografía personalizada:

```json
{
  "profilePictureUrl": "/images/default.png"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | URL de fotografía obtenida correctamente. |
| `401 Unauthorized` | Token inválido o usuario no autorizado. |
| `404 Not Found` | Usuario inexistente. |
| `500 Internal Server Error` | Error interno al consultar la fotografía. |

---

## 2.11 Eliminar fotografía de perfil

**Método:** `DELETE`

**Ruta:** `/api/User/account/profile-picture`

**Autenticación:** Requerida.

### Descripción

Permite eliminar la fotografía de perfil personalizada del usuario autenticado.

El sistema elimina el archivo asociado a la cuenta y establece la imagen predeterminada como fotografía de perfil.

Si el usuario no tiene una fotografía personalizada, la operación también puede finalizar correctamente.

### Headers

```http
Authorization: Bearer {accessToken}
```

### Request

No requiere cuerpo de solicitud.

### Response – 200 OK

```json
{
  "message": "Profile picture deleted successfully.",
  "profilePictureUrl": "/images/default.png"
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Fotografía eliminada correctamente y se establece la imagen predeterminada. |
| `401 Unauthorized` | Token inválido o usuario no autorizado. |
| `404 Not Found` | Usuario inexistente. |
| `500 Internal Server Error` | Error interno durante la eliminación. |

---

## 2.12 Solicitar recuperación de contraseña

**Método:** `POST`

**Ruta:** `/api/User/forgot-password`

**Autenticación:** No requerida.

### Descripción

Permite solicitar un proceso de recuperación de contraseña mediante correo electrónico.

El usuario debe proporcionar la dirección de correo asociada a su cuenta.

El sistema genera un token aleatorio de recuperación, almacena su hash y establece un tiempo de expiración.

Posteriormente, intenta enviar un correo electrónico con las instrucciones para restablecer la contraseña.

Por motivos de seguridad, la respuesta no revela si la dirección de correo electrónico proporcionada está registrada en el sistema.

### Request

```json
{
  "email": "miguel@example.com"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `email` | Obligatorio. |
| `email` | Debe tener formato de correo electrónico. |
| `email` | Máximo 254 caracteres. |

### Response – 200 OK

```json
{
  "message": "If the account exists, a password reset email has been sent."
}
```

La respuesta es genérica, independientemente de que exista o no una cuenta asociada al correo proporcionado.

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Solicitud procesada. La respuesta no revela si la cuenta existe. |
| `400 Bad Request` | El correo electrónico no cumple las validaciones. |
| `500 Internal Server Error` | Error interno durante el procesamiento de la solicitud. |

### Consideraciones

- El token de recuperación se genera utilizando 32 bytes aleatorios.
- El token se codifica en Base64 URL-safe.
- Se almacena el hash SHA-256 del token, no el token original.
- La duración predeterminada del token es de 15 minutos, configurable mediante `PasswordReset:TokenExpirationMinutes`.
- El envío de correo se realiza mediante MailKit y SMTP.
- Si el envío del correo falla, el sistema registra el error y limpia el token almacenado.
- La respuesta HTTP continúa siendo genérica para no revelar la existencia de cuentas.

---

## 2.13 Restablecer contraseña

**Método:** `POST`

**Ruta:** `/api/User/reset-password`

**Autenticación:** No requerida.

### Descripción

Permite establecer una nueva contraseña utilizando el token de recuperación enviado al correo electrónico del usuario.

El usuario debe proporcionar su correo electrónico, el token recibido y la nueva contraseña.

El sistema verifica que el token corresponda al correo proporcionado, que sea válido y que no haya expirado.

Si la verificación es exitosa, actualiza la contraseña, invalida el token de recuperación y elimina el refresh token almacenado para impedir que se mantengan sesiones anteriores.

### Request

```json
{
  "email": "miguel@example.com",
  "token": "password_reset_token_example",
  "newPassword": "NewPassword123"
}
```

### Validaciones

| Campo | Regla |
|---|---|
| `email` | Obligatorio. Debe tener formato de correo electrónico y máximo 254 caracteres. |
| `token` | Obligatorio. No puede estar vacío. |
| `newPassword` | Obligatorio. Mínimo 8 caracteres. |
| `newPassword` | Debe contener al menos una letra mayúscula. |
| `newPassword` | Debe contener al menos una letra minúscula. |
| `newPassword` | Debe contener al menos un número. |

**Nota:** La validación de este endpoint no exige un carácter especial ni establece una longitud máxima explícita para `newPassword`.

### Response – 200 OK

```json
{
  "message": "Password reset successfully."
}
```

### Códigos de respuesta

| Código | Descripción |
|---|---|
| `200 OK` | Contraseña restablecida correctamente. |
| `400 Bad Request` | Los datos no cumplen las validaciones o el token es inválido o expiró. |
| `500 Internal Server Error` | Error interno durante el restablecimiento. |

### Consideraciones

- El token debe corresponder al correo electrónico proporcionado.
- El token tiene un tiempo de expiración configurable.
- El token de recuperación se invalida después de utilizarse.
- La nueva contraseña se almacena mediante hash BCrypt.
- El refresh token almacenado se elimina después de restablecer la contraseña.

---

# 3. Resumen de endpoints

| # | Método | Endpoint | Descripción | Autenticación |
|---|---|---|---|---|
| 1 | `POST` | `/api/User/register` | Registrar usuario. | No |
| 2 | `POST` | `/api/User/login` | Iniciar sesión. | No |
| 3 | `POST` | `/api/User/refresh` | Renovar tokens. | Refresh token |
| 4 | `GET` | `/api/User/account` | Consultar cuenta. | Sí |
| 5 | `POST` | `/api/User/logout` | Cerrar sesión. | Sí |
| 6 | `PUT` | `/api/User/password` | Cambiar contraseña. | Sí |
| 7 | `DELETE` | `/api/User/account` | Eliminar cuenta. | Sí |
| 8 | `PATCH` | `/api/User/account` | Actualizar cuenta. | Sí |
| 9 | `POST` | `/api/User/account/profile-picture` | Subir fotografía. | Sí |
| 10 | `GET` | `/api/User/account/profile-picture` | Consultar fotografía. | Sí |
| 11 | `DELETE` | `/api/User/account/profile-picture` | Eliminar fotografía. | Sí |
| 12 | `POST` | `/api/User/forgot-password` | Solicitar recuperación. | No |
| 13 | `POST` | `/api/User/reset-password` | Restablecer contraseña. | No |

---

# 4. Validaciones de entrada

AuthService utiliza FluentValidation para validar los datos recibidos en las solicitudes.

Las validaciones se ejecutan antes de procesar las operaciones correspondientes.

### 4.1 Registro de usuario

| Campo | Validaciones |
|---|---|
| `username` | Obligatorio. Mínimo 5 y máximo 80 caracteres. |
| `email` | Obligatorio. Formato de correo electrónico y máximo 100 caracteres. |
| `password` | Obligatorio. Mínimo 6 y máximo 255 caracteres. |
| `password` | Debe contener mayúscula, minúscula, número y uno de estos caracteres especiales: `@$!%.*?&`. |
| `confirmPassword` | Obligatorio. Debe coincidir con la contraseña. |
| `fullName` | Obligatorio. Mínimo 2 y máximo 100 caracteres. |

### 4.2 Inicio de sesión

| Campo | Validaciones |
|---|---|
| `email` | Obligatorio y con formato válido. |
| `password` | Obligatorio. Mínimo 6 caracteres. |

### 4.3 Renovación de token

| Campo | Validaciones |
|---|---|
| `refreshToken` | Obligatorio. |

### 4.4 Cambio de contraseña

| Campo | Validaciones |
|---|---|
| `currentPassword` | Obligatorio. |
| `newPassword` | Obligatorio. Mínimo 6 y máximo 255 caracteres. |
| `newPassword` | Debe contener mayúsculas, minúsculas, números y caracteres especiales. |
| `newPassword` | Debe ser diferente de la contraseña actual. |
| `confirmPassword` | Obligatorio. Debe coincidir con la nueva contraseña. |

### 4.5 Eliminación de cuenta

| Campo | Validaciones |
|---|---|
| `password` | Obligatorio. |

### 4.6 Actualización de cuenta

| Campo | Validaciones |
|---|---|
| `username` | Si se proporciona, no puede estar vacío. Mínimo 5 y máximo 80 caracteres. |
| `email` | Si se proporciona, no puede estar vacío. Debe tener formato válido y máximo 100 caracteres. |
| `fullName` | Si se proporciona, no puede estar vacío. Mínimo 2 y máximo 100 caracteres. |
| `biography` | Máximo 2000 caracteres. |
| `phoneNumber` | Máximo 30 caracteres. |
| `country` | Máximo 100 caracteres. |
| `city` | Máximo 100 caracteres. |
| `institution` | Máximo 200 caracteres. |
| `career` | Máximo 150 caracteres. |
| `studentId` | Máximo 100 caracteres. |

Los campos que no se proporcionan o que tienen valor `null` no se someten a validación.

### 4.7 Solicitud de recuperación de contraseña

| Campo | Validaciones |
|---|---|
| `email` | Obligatorio. Debe tener formato válido y máximo 254 caracteres. |

### 4.8 Restablecimiento de contraseña

| Campo | Validaciones |
|---|---|
| `email` | Obligatorio. Debe tener formato válido y máximo 254 caracteres. |
| `token` | Obligatorio. |
| `newPassword` | Obligatorio. Mínimo 8 caracteres. |
| `newPassword` | Debe contener al menos una mayúscula, una minúscula y un número. |

### 4.9 Consideraciones generales

- Las validaciones se implementan mediante FluentValidation.
- Los errores de validación producen respuestas HTTP `400 Bad Request` en los endpoints correspondientes.
- Los mensajes de validación describen el campo que presenta el problema.
- Las reglas de contraseña varían según la operación.
- Las validaciones de formato no sustituyen las comprobaciones de negocio, como verificar que un correo o nombre de usuario no esté registrado previamente.

---

# 5. Seguridad

AuthService implementa diferentes mecanismos para proteger las cuentas y la información de los usuarios.

## 5.1 Autenticación mediante JWT

El servicio utiliza JSON Web Tokens para autenticar las solicitudes protegidas.

Los tokens incluyen claims que permiten identificar al usuario y validar la sesión.

Entre los claims utilizados se encuentran:

| Claim | Descripción |
|---|---|
| `sub` | Identificador único del usuario. |
| `unique_name` | Nombre de usuario. |
| `email` | Correo electrónico. |
| `jti` | Identificador único del token. |

La firma de los tokens utiliza HMAC-SHA256.

La duración del access token se configura mediante los parámetros del servicio.

## 5.2 Refresh tokens

El servicio utiliza refresh tokens para renovar las sesiones sin solicitar nuevamente las credenciales del usuario.

La renovación implementa rotación de tokens para evitar la reutilización de refresh tokens anteriores.

La vigencia del refresh token es de 7 días.

## 5.3 Revocación de tokens mediante Redis

Redis se utiliza para almacenar los identificadores de los access tokens revocados.

Cuando el usuario cierra sesión o cambia su contraseña, el servicio agrega el identificador `jti` del token a una lista de revocación.

La clave utilizada sigue el formato:

```text
blacklist:{jti}
```

El tiempo de expiración de la entrada corresponde al tiempo restante de validez del access token.

## 5.4 Protección de contraseñas

Las contraseñas no se almacenan en texto plano.

El servicio utiliza BCrypt para generar y verificar los hashes de las contraseñas.

## 5.5 Cifrado de información personal

El servicio utiliza AES-GCM para proteger información personal almacenada en la base de datos.

Entre los campos protegidos se encuentran:

- Nombre completo.
- Biografía.
- Número telefónico.
- País.
- Ciudad.
- Institución educativa.
- Carrera.
- Identificador estudiantil.

El correo electrónico y el nombre de usuario no se encuentran dentro de los campos cifrados descritos para este mecanismo.

## 5.6 Recuperación de contraseña

El proceso de recuperación utiliza tokens aleatorios que se almacenan mediante hashes SHA-256.

Esto evita guardar el token original de recuperación directamente en la base de datos.

Los tokens tienen una duración limitada y se invalidan después de utilizarse.

## 5.7 Limitación de solicitudes

El servicio implementa limitación de solicitudes para operaciones sensibles de autenticación, incluyendo:

- Registro.
- Inicio de sesión.
- Renovación de tokens.

Esto ayuda a reducir solicitudes abusivas y automatizadas contra los mecanismos de autenticación.

---

# 6. Configuración y dependencias

AuthService utiliza configuración externa para administrar sus conexiones y credenciales.

Entre los elementos de configuración se encuentran:

| Configuración | Uso |
|---|---|
| `ConnectionStrings` | Conexión con PostgreSQL. |
| `Jwt` | Configuración de emisión y validación de tokens. |
| `PasswordReset` | Configuración del proceso de recuperación de contraseña. |
| `Email` | Configuración del servidor SMTP. |
| Redis | Almacenamiento de tokens revocados. |

Los valores sensibles, como contraseñas, claves de cifrado, secretos JWT y credenciales SMTP, deben mantenerse fuera del código fuente.

El servicio utiliza User Secrets durante el desarrollo para almacenar información confidencial.

---

# 7. Consideraciones finales

AuthService centraliza las operaciones relacionadas con la identidad y seguridad de los usuarios de Nootra.

Sus funcionalidades permiten:

- Crear y autenticar cuentas.
- Administrar sesiones mediante JWT y refresh tokens.
- Consultar y modificar información personal.
- Cambiar y recuperar contraseñas.
- Eliminar cuentas.
- Administrar fotografías de perfil.
- Revocar sesiones mediante Redis.
- Proteger información personal mediante cifrado AES-GCM.
- Almacenar contraseñas mediante BCrypt.
- Validar solicitudes mediante FluentValidation.

Este microservicio proporciona la funcionalidad de autenticación y administración de usuarios utilizada por los demás componentes de la plataforma Nootra.