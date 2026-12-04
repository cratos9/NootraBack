# Nootra Backend

**Backend de Nootra: una plataforma integral orientada a estudiantes.**

Nootra es un proyecto de ingeniería de software cuyo objetivo es reunir diferentes herramientas y servicios en una plataforma centralizada para apoyar la organización académica y la comunicación entre estudiantes.

Este repositorio contiene la implementación del backend de Nootra, desarrollado mediante una arquitectura de servicios independientes. Cada servicio administra una parte específica del sistema y cuenta con su propia lógica de negocio y base de datos.

> **Estado del proyecto:** Backend finalizado. El desarrollo del frontend no forma parte de este repositorio.

---

## Tabla de contenidos

- [Descripción general](#descripción-general)
- [Objetivos](#objetivos)
- [Arquitectura](#arquitectura)
- [Tecnologías](#tecnologías)
- [Servicios](#servicios)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Requisitos previos](#requisitos-previos)
- [Instalación desde cero](#instalación-desde-cero)
- [Configuración](#configuración)
- [Bases de datos y migraciones](#bases-de-datos-y-migraciones)
- [Ejecución de los servicios](#ejecución-de-los-servicios)
- [Autenticación y seguridad](#autenticación-y-seguridad)
- [Documentación de las API](#documentación-de-las-api)
- [Control de versiones](#control-de-versiones)
- [Validación](#validación)
- [Equipo de desarrollo](#equipo-de-desarrollo)
- [Trabajo futuro](#trabajo-futuro)
- [Licencia](#licencia)

---

## Descripción general

Nootra surge como una propuesta para centralizar distintas herramientas que un estudiante puede necesitar durante su vida académica.

El sistema contempla funcionalidades relacionadas con:

- Administración de cuentas y autenticación.
- Organización de libros y notas.
- Gestión de tareas y eventos de calendario.
- Creación de notas rápidas.
- Comunicación entre usuarios.
- Asistencia mediante inteligencia artificial.
- Administración de planes y suscripciones.

El backend se desarrolló mediante servicios independientes para separar responsabilidades, facilitar el mantenimiento y permitir que cada módulo evolucione sin depender directamente de la implementación interna de los demás.

El proyecto toma como referencia características de plataformas como Discord, Joplin y WhatsApp, adaptándolas a un entorno enfocado en estudiantes.

## Objetivos

### Objetivo general

Desarrollar el backend de una plataforma integral para estudiantes, implementando servicios independientes que permitan administrar información académica, comunicación, organización personal y asistencia mediante inteligencia artificial.

### Objetivos específicos

- Implementar autenticación y administración segura de usuarios.
- Desarrollar servicios independientes para las funcionalidades principales.
- Separar la persistencia de información mediante bases de datos por servicio.
- Implementar mecanismos de autenticación compartidos mediante JWT.
- Incorporar Redis para funcionalidades de caché y comunicación entre componentes que lo requieran.
- Proporcionar API REST documentadas para el consumo de los servicios.
- Aplicar mecanismos de validación, control de acceso y protección de información.
- Facilitar el mantenimiento y la evolución independiente de los módulos.

---

## Arquitectura

Nootra utiliza una arquitectura basada en servicios independientes. Cada servicio representa un módulo funcional del sistema y administra sus propias operaciones.

Los servicios están desarrollados con dos tecnologías principales:

- **ASP.NET Core:** utilizado para los servicios de autenticación y mensajería.
- **FastAPI:** utilizado para los servicios de administración académica, inteligencia artificial y suscripciones.

### Distribución de servicios

| Servicio | Tecnología | Responsabilidad |
|---|---|---|
| AuthService | ASP.NET Core | Autenticación y administración de usuarios |
| BookService | FastAPI | Administración de libros, notas y archivos adjuntos |
| IAService | FastAPI | Conversaciones y asistencia mediante IA |
| MensajeService | ASP.NET Core | Comunicación entre usuarios |
| FastNotesService | FastAPI | Administración de notas rápidas |
| TaskService | FastAPI | Administración de tareas |
| CalendarService | FastAPI | Administración de eventos de calendario |
| SubscriptionService | FastAPI | Planes, suscripciones y transacciones simuladas |

### Bases de datos independientes

Cada servicio cuenta con su propia base de datos PostgreSQL.

Esta separación permite que los servicios administren sus datos de manera independiente y evita establecer dependencias directas entre sus modelos internos.

El esquema de nombres sigue la convención:

`nootra_<nombre_del_servicio>`

Ejemplos:

- `nootra_auth`
- `nootra_books`
- `nootra_ia`
- `nootra_mensajes`

Los demás servicios siguen la misma convención.

Los identificadores de usuario se comparten mediante los tokens JWT. Esto permite asociar información de un usuario entre servicios sin requerir una relación de clave foránea entre bases de datos independientes.

### Redis

Redis se utiliza como infraestructura compartida por los servicios que requieren funcionalidades de caché o administración de información temporal.

No sustituye a PostgreSQL como almacenamiento principal de los datos persistentes.

---

## Tecnologías

### Backend

| Tecnología | Uso |
|---|---|
| C# | Desarrollo de servicios .NET |
| ASP.NET Core 8 | API de autenticación y mensajería |
| Python | Desarrollo de servicios FastAPI |
| FastAPI | Construcción de API REST |
| Entity Framework Core | ORM y migraciones de servicios .NET |
| SQLAlchemy | ORM para servicios Python |
| Pydantic | Validación y definición de esquemas |
| Alembic | Migraciones de bases de datos Python |
| SignalR | Comunicación en tiempo real |
| HTTPX | Comunicación HTTP asíncrona |
| PyJWT / JWT Bearer | Validación de tokens |

### Bases de datos e infraestructura

| Tecnología | Uso |
|---|---|
| PostgreSQL | Persistencia de información |
| Redis | Caché e información temporal |
| EF Core | Administración de esquemas en servicios .NET |
| Alembic | Administración de esquemas en servicios Python |

### Seguridad y herramientas adicionales

| Tecnología | Uso |
|---|---|
| BCrypt | Hash de contraseñas |
| AES-GCM | Cifrado de información sensible |
| Fernet | Cifrado de información en BookService |
| FluentValidation | Validación de modelos en .NET |
| MailKit | Envío de correos electrónicos |
| SkiaSharp | Procesamiento de imágenes |
| SlowAPI | Limitación de solicitudes |
| Swagger / OpenAPI | Documentación de API |
| Uvicorn | Servidor ASGI para FastAPI |

---

## Servicios

Nootra está compuesto por ocho servicios independientes.

### 1. AuthService

**Tecnología:** ASP.NET Core 8, C#, Entity Framework Core y PostgreSQL.

Es el servicio responsable de la autenticación y administración de cuentas de usuario.

Entre sus funcionalidades se encuentran:

- Registro de usuarios.
- Inicio de sesión.
- Generación y renovación de tokens.
- Consulta de información de cuenta.
- Cierre de sesión.
- Cambio de contraseña.
- Actualización de información de usuario.
- Eliminación de cuentas.
- Administración de fotografías de perfil.
- Recuperación y restablecimiento de contraseñas.

**Características técnicas:**

- Autenticación mediante JWT.
- Hash de contraseñas con BCrypt.
- Cifrado AES-GCM para información personal sensible.
- Revocación de tokens mediante Redis.
- Renovación de tokens de actualización.
- Recuperación de contraseñas mediante correo electrónico.
- Validación de solicitudes mediante FluentValidation.
- Procesamiento de imágenes con SkiaSharp.

### 2. BookService

**Tecnología:** Python, FastAPI, SQLAlchemy y PostgreSQL.

Administra los recursos relacionados con libros, notas y archivos adjuntos.

Entre sus funcionalidades se encuentran:

- Crear, consultar, actualizar y eliminar libros.
- Consultar y administrar notas asociadas.
- Administrar archivos adjuntos.
- Consultar recursos propios.
- Consultar recursos públicos.
- Cambiar estados de los recursos.
- Consultar información mediante filtros y paginación cuando corresponde.

**Características técnicas:**

- Autenticación mediante JWT.
- Cifrado Fernet para información de libros y notas.
- Caché mediante Redis.
- Invalidación de caché después de modificaciones.
- Persistencia mediante SQLAlchemy.
- Migraciones mediante Alembic.
- Validación de archivos y extensiones permitidas.

### 3. IAService

**Tecnología:** Python, FastAPI, SQLAlchemy, PostgreSQL y HTTPX.

Administra las conversaciones entre los usuarios y el asistente de inteligencia artificial.

Entre sus funcionalidades se encuentran:

- Crear conversaciones.
- Consultar conversaciones activas.
- Consultar conversaciones archivadas.
- Consultar conversaciones favoritas.
- Actualizar información de conversaciones.
- Archivar y marcar conversaciones como favoritas.
- Eliminar conversaciones.
- Enviar consultas al proveedor de inteligencia artificial.
- Consultar el historial de mensajes.
- Actualizar y eliminar mensajes.
- Registrar estadísticas de consumo y rendimiento.

**Características técnicas:**

- Integración con un proveedor externo de inteligencia artificial.
- Comunicación asíncrona mediante HTTPX.
- Historial de conversación con roles de usuario y asistente.
- Control de longitud de consultas e historial.
- Sanitización de contenido HTML.
- Limitación de solicitudes mediante SlowAPI.
- Seguimiento de solicitudes mediante identificadores.
- Registro de consumo de tokens y tiempos de respuesta.

La configuración del proveedor de IA se administra mediante variables de entorno, evitando incluir las credenciales directamente en el código fuente.

### 4. MensajeService

**Tecnología:** ASP.NET Core 8, C#, Entity Framework Core, PostgreSQL y SignalR.

Es el servicio encargado de la comunicación entre usuarios.

Entre sus funcionalidades se encuentran:

- Administración de contactos.
- Solicitudes de contacto.
- Conversaciones directas.
- Envío y recepción de mensajes.
- Administración de archivos adjuntos.
- Seguimiento de estados de entrega y lectura.
- Comunicación en tiempo real mediante SignalR.
- Restricciones de comunicación entre usuarios bloqueados.

**Características técnicas:**

- Autenticación mediante JWT.
- Comunicación en tiempo real con SignalR.
- Persistencia mediante Entity Framework Core.
- PostgreSQL como base de datos.
- Redis como infraestructura compartida.
- Validación de propiedad de recursos.
- Organización de conexiones por usuario mediante grupos de SignalR.

### 5. FastNotesService

**Tecnología:** Python, FastAPI, SQLAlchemy y PostgreSQL.

Administra notas rápidas que funcionan como pequeños recordatorios o notas adhesivas.

Entre sus funcionalidades se encuentran:

- Crear notas rápidas.
- Consultar las notas del usuario autenticado.
- Eliminar notas.
- Asignar colores a las notas.

**Características técnicas:**

- Contenido limitado a 150 caracteres.
- Colores permitidos mediante valores definidos.
- Identificación del propietario mediante JWT.
- Persistencia mediante SQLAlchemy.
- Migraciones mediante Alembic.

### 6. TaskService

**Tecnología:** Python, FastAPI, SQLAlchemy y PostgreSQL.

Administra las tareas de los usuarios y permite organizar actividades pendientes.

Este servicio contempla las operaciones de administración de tareas, así como sus características de organización y consulta.

Entre sus responsabilidades se encuentran:

- Administración de tareas.
- Asignación de prioridades.
- Organización mediante categorías y etiquetas.
- Consulta y filtrado de tareas.
- Administración de fechas y vencimientos.
- Identificación de tareas expiradas.

### 7. CalendarService

**Tecnología:** Python, FastAPI, SQLAlchemy y PostgreSQL.

Administra los eventos del calendario de cada usuario.

Entre sus funcionalidades se encuentran:

- Crear eventos.
- Consultar eventos.
- Consultar un evento específico.
- Actualizar eventos.
- Eliminar eventos.
- Marcar eventos como completados.
- Revertir el estado de finalización.
- Consultar eventos mediante filtros de fechas, prioridad y estado.

**Características técnicas:**

- Manejo de fechas con zona horaria.
- Normalización de fechas a UTC.
- Validación del intervalo entre inicio y finalización.
- Estados calculados dinámicamente.
- Identificación de eventos expirados.
- Migraciones mediante Alembic.

### 8. SubscriptionService

**Tecnología:** Python, FastAPI, SQLAlchemy y PostgreSQL.

Administra los planes disponibles, las suscripciones de los usuarios y el historial de transacciones.

Entre sus funcionalidades se encuentran:

- Consultar planes disponibles.
- Consultar una suscripción actual.
- Crear suscripciones.
- Cambiar de plan.
- Cancelar suscripciones.
- Pausar suscripciones.
- Registrar métodos de pago.
- Actualizar métodos de pago.
- Establecer métodos de pago predeterminados.
- Desactivar métodos de pago.
- Consultar transacciones.
- Consultar el historial de pagos de una suscripción.

**Características técnicas:**

- Planes individuales.
- Ciclo de facturación mensual.
- Administración de estados de suscripción.
- Registro de transacciones.
- Asociación de métodos de pago.
- Simulación de pagos mediante `MockPaymentProvider`.

> **Importante:** Los pagos son simulados. El servicio no representa una integración con una pasarela de pago real.

---

## Estructura del repositorio

La estructura principal del repositorio es la siguiente:

```text
NootraBack/
│
├── .vscode/
│
├── app/
│   │
│   ├── AuthService/
│   │
│   ├── BookService/
│   │
│   ├── IAService/
│   │
│   ├── MensajeService/
│   │
│   ├── FastNotesService/
│   │
│   ├── TaskService/
│   │
│   ├── CalendarService/
│   │
│   └── SubscriptionService/
│
├── .gitignore
└── README.md
```

Cada carpeta dentro de `app/` contiene la implementación independiente de su respectivo servicio.

Los servicios Python cuentan con configuración de Alembic para administrar sus migraciones. Los servicios .NET utilizan Entity Framework Core.

---

## Requisitos previos

Para trabajar con el repositorio se necesitan las siguientes herramientas:

| Herramienta | Versión utilizada o requerida |
|---|---|
| Git | 2.25.1 o compatible |
| .NET SDK | 8.0 |
| Python | Compatible con las dependencias de cada servicio |
| pip | Administrador de paquetes de Python |
| PostgreSQL | Servidor de base de datos |
| Redis | Servidor de caché |
| Uvicorn | Servidor ASGI |
| Entity Framework Core Tools | Para migraciones .NET |
| Alembic | Para migraciones Python |

También se recomienda utilizar Visual Studio Code para facilitar el desarrollo y la administración del repositorio.

### Entorno de desarrollo utilizado

El entorno de desarrollo del proyecto se configuró sobre:

- Ubuntu 20.04.6 LTS mediante WSL.
- .NET SDK 8.0.425.
- Python 3.13.5.
- PostgreSQL 12.22.
- Redis 8.0.6.
- Git 2.25.1.

Las versiones anteriores corresponden al entorno utilizado durante el desarrollo y no implican que todas sean las únicas versiones compatibles.

---

## Instalación desde cero

Esta sección describe el procedimiento para preparar un entorno de desarrollo desde una instalación limpia de Windows hasta ejecutar los ocho servicios del backend de Nootra.

El entorno recomendado utiliza Windows, WSL 2 con Ubuntu, PostgreSQL, Redis, Python y .NET 8.

> **Nota:** Los comandos están planteados para Ubuntu 22.04 LTS o 24.04 LTS en WSL 2. El entorno utilizado originalmente para desarrollar Nootra fue Ubuntu 20.04.6 LTS, pero se recomienda utilizar una versión LTS más reciente para una instalación nueva.

### 1. Instalar WSL 2 en Windows

WSL (Windows Subsystem for Linux) permite ejecutar una distribución Linux directamente desde Windows, sin necesidad de instalar un sistema operativo independiente.

#### 1.1. Habilitar WSL

1. Abrir el menú Inicio de Windows.
2. Buscar PowerShell.
3. Seleccionar **Ejecutar como administrador**.
4. Ejecutar:

```powershell
wsl --install
```

Este comando instala WSL, habilita los componentes necesarios e instala Ubuntu como distribución predeterminada.

5. Reiniciar Windows cuando el sistema lo solicite.

Si se desea consultar las distribuciones disponibles:

```powershell
wsl --list --online
```

Para instalar Ubuntu 22.04 específicamente:

```powershell
wsl --install -d Ubuntu-22.04
```

#### 1.2. Configurar Ubuntu

Después de reiniciar:

1. Abrir Ubuntu desde el menú Inicio.
2. Esperar a que finalice la instalación inicial.
3. Crear un nombre de usuario de Linux.
4. Establecer una contraseña.

Esta cuenta será independiente de la cuenta de Windows.

Verificar la instalación desde PowerShell:

```powershell
wsl --list --verbose
```

La distribución Ubuntu debe aparecer utilizando la versión 2 de WSL.

Si aparece como WSL 1:

```powershell
wsl --set-version Ubuntu-22.04 2
```

#### 1.3. Actualizar Ubuntu

Abrir la terminal de Ubuntu y ejecutar:

```bash
sudo apt update
sudo apt upgrade -y
```

Instalar herramientas básicas:

```bash
sudo apt install -y \
    build-essential \
    curl \
    wget \
    git \
    unzip \
    zip \
    ca-certificates \
    gnupg \
    software-properties-common \
    pkg-config \
    libssl-dev \
    zlib1g-dev \
    libbz2-dev \
    libreadline-dev \
    libsqlite3-dev \
    libffi-dev \
    liblzma-dev \
    tk-dev \
    xz-utils \
    libncursesw5-dev
```

Estas herramientas permiten descargar archivos, administrar el código fuente y compilar dependencias necesarias para Python y otros componentes.

### 2. Configurar WSL para trabajar con servicios

Comprobar que systemd esté habilitado:

```bash
ps -p 1 -o comm=
```

Si el resultado es `systemd`, no es necesario realizar cambios.

Si no está habilitado, editar:

```bash
sudo nano /etc/wsl.conf
```

Agregar:

```ini
[boot]
systemd=true
```

Guardar el archivo y cerrar Ubuntu.

Desde PowerShell ejecutar:

```powershell
wsl --shutdown
```

Volver a abrir Ubuntu y comprobar:

```bash
systemctl status
```

Esto permite administrar PostgreSQL y Redis mediante `systemctl`.

### 3. Instalar Git

Git permite descargar el repositorio y administrar las ramas de desarrollo.

Instalarlo:

```bash
sudo apt install -y git
```

Comprobar la instalación:

```bash
git --version
```

Configurar la identidad utilizada para los commits:

```bash
git config --global user.name "Nombre del desarrollador"

git config --global user.email "correo@example.com"
```

Consultar la configuración:

```bash
git config --global --list
```

### 4. Instalar Python y pip

Los servicios FastAPI utilizan Python como lenguaje principal.

Se recomienda utilizar `pyenv` para administrar versiones de Python sin modificar la instalación del sistema operativo.

#### 4.1. Instalar pyenv

Clonar el repositorio de pyenv:

```bash
curl https://pyenv.run | bash
```

Agregar la configuración a `~/.bashrc`:

```bash
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.bashrc

echo '[[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.bashrc

echo 'eval "$(pyenv init - bash)"' >> ~/.bashrc
```

Recargar la configuración:

```bash
source ~/.bashrc
```

Comprobar:

```bash
pyenv --version
```

#### 4.2. Instalar Python

Consultar las versiones disponibles:

```bash
pyenv install --list
```

Instalar la versión de Python utilizada en el entorno de desarrollo:

```bash
pyenv install 3.13.5
```

Establecerla como versión global del usuario:

```bash
pyenv global 3.13.5
```

Verificar:

```bash
python --version
pip --version
```

> La versión 3.13.5 corresponde al entorno de desarrollo registrado para Nootra. Si alguna dependencia de un servicio no es compatible con esta versión, deberá utilizarse una versión compatible con las dependencias de ese servicio.

#### 4.3. Crear entornos virtuales

Cada servicio Python debe trabajar dentro de su propio entorno virtual.

Ejemplo para BookService:

```bash
cd ~/proyectos/NootraBack/app/BookService

python -m venv .venv

source .venv/bin/activate
```

Actualizar pip:

```bash
python -m pip install --upgrade pip
```

Instalar las dependencias:

```bash
pip install -r requirimets.txt
```

Para salir del entorno virtual:

```bash
deactivate
```

El procedimiento se repite para cada servicio Python, utilizando su propio entorno virtual y su archivo de dependencias correspondiente.

### 5. Instalar .NET 8

AuthService y MensajeService están desarrollados con ASP.NET Core 8.

Instalar el SDK de .NET 8 permite compilar, ejecutar y administrar ambos proyectos.

#### Ubuntu 22.04

Agregar el repositorio de backports de .NET:

```bash
sudo add-apt-repository ppa:dotnet/backports
sudo apt update
```

Instalar el SDK:

```bash
sudo apt install -y dotnet-sdk-8.0
```

#### Ubuntu 24.04

Instalar el SDK desde los repositorios de Ubuntu:

```bash
sudo apt update
sudo apt install -y dotnet-sdk-8.0
```

#### Verificar la instalación

```bash
dotnet --version
```

Consultar los SDK instalados:

```bash
dotnet --list-sdks
```

Consultar los entornos de ejecución:

```bash
dotnet --list-runtimes
```

#### Instalar Entity Framework Core Tools

Los servicios .NET utilizan Entity Framework Core para administrar las migraciones.

Instalar la herramienta:

```bash
dotnet tool install --global dotnet-ef
```

Agregar las herramientas globales al PATH:

```bash
echo 'export PATH="$PATH:$HOME/.dotnet/tools"' >> ~/.bashrc

source ~/.bashrc
```

Comprobar:

```bash
dotnet ef --version
```

### 6. Instalar PostgreSQL

PostgreSQL es el sistema de gestión de bases de datos utilizado por los ocho servicios.

Instalar el servidor y las herramientas de cliente:

```bash
sudo apt update

sudo apt install -y postgresql postgresql-contrib
```

Iniciar el servicio:

```bash
sudo systemctl enable postgresql

sudo systemctl start postgresql
```

Comprobar su estado:

```bash
sudo systemctl status postgresql
```

Consultar la versión:

```bash
psql --version
```

#### 6.1. Configurar el usuario administrador

Acceder a PostgreSQL:

```bash
sudo -u postgres psql
```

Establecer una contraseña para el usuario `postgres`:

```sql
ALTER USER postgres WITH PASSWORD 'TU_PASSWORD';
```

Salir:

```sql
\q
```

#### 6.2. Crear las bases de datos

Nootra utiliza una base de datos independiente para cada servicio.

Los nombres siguen la convención `nootra_<nombre_del_servicio>`.

Ejecutar:

```bash
sudo -u postgres psql
```

Crear las bases de datos:

```sql
CREATE DATABASE nootra_auth;
CREATE DATABASE nootra_books;
CREATE DATABASE nootra_ia;
CREATE DATABASE nootra_mensajes;
CREATE DATABASE nootra_fastnotes;
CREATE DATABASE nootra_tasks;
CREATE DATABASE nootra_calendar;
CREATE DATABASE nootra_subscription;
```

Salir:

```sql
\q
```

Verificar las bases de datos:

```bash
sudo -u postgres psql -l
```

> Los nombres de las bases de datos deben coincidir exactamente con los utilizados en las cadenas de conexión de cada servicio.

### 7. Instalar Redis

Redis es utilizado como infraestructura compartida por los servicios que requieren caché o almacenamiento temporal.

Agregar el repositorio oficial de Redis:

```bash
sudo apt install -y lsb-release curl gpg

curl -fsSL https://packages.redis.io/gpg | \
sudo gpg --dearmor -o /usr/share/keyrings/redis-archive-keyring.gpg

sudo chmod 644 /usr/share/keyrings/redis-archive-keyring.gpg

echo "deb [signed-by=/usr/share/keyrings/redis-archive-keyring.gpg] https://packages.redis.io/deb $(lsb_release -cs) main" | \
sudo tee /etc/apt/sources.list.d/redis.list
```

Actualizar los repositorios:

```bash
sudo apt update
```

Instalar Redis:

```bash
sudo apt install -y redis
```

Iniciar el servicio:

```bash
sudo systemctl enable redis-server

sudo systemctl start redis-server
```

Comprobar su estado:

```bash
sudo systemctl status redis-server
```

Probar la conexión:

```bash
redis-cli ping
```

La respuesta esperada es:

```text
PONG
```

La conexión local predeterminada utilizada por Nootra es:

```text
localhost:6379
```

### 8. Instalar Visual Studio Code

Visual Studio Code permite editar el código fuente y trabajar directamente dentro del entorno Linux mediante WSL.

1. Descargar e instalar Visual Studio Code desde:

   https://code.visualstudio.com/

2. Abrir Visual Studio Code.

3. Acceder a la sección de extensiones.

4. Buscar e instalar la extensión:

   **WSL — Microsoft**

5. Abrir Ubuntu.

6. Navegar al directorio del proyecto.

7. Ejecutar:

```bash
code .
```

Visual Studio Code abrirá el repositorio utilizando el entorno de desarrollo de WSL.

Se recomienda instalar las extensiones correspondientes a:

- Python.
- C#.
- C# Dev Kit.
- SQLTools o una extensión equivalente para PostgreSQL.
- REST Client, opcionalmente.

### 9. Descargar NootraBack

Crear el directorio de proyectos:

```bash
mkdir -p ~/proyectos

cd ~/proyectos
```

Clonar el repositorio:

```bash
git clone https://github.com/cratos9/NootraBack.git
```

Entrar al repositorio:

```bash
cd NootraBack
```

Consultar las ramas:

```bash
git branch -a
```

Consultar la estructura:

```bash
ls -la

ls app
```

Abrir el proyecto:

```bash
code .
```

### 10. Configurar los servicios

Antes de ejecutar cualquier servicio es necesario configurar sus conexiones y credenciales.

#### 10.1. Servicios Python

Cada servicio debe contar con su archivo `.env` dentro de su respectiva carpeta.

La estructura general de configuración es:

```env
APP_NAME=
DEBUG=
PORT=

DATABASE_URL=

SECRET_KEY=
JWT_ALGORITHM=
JWT_ISSUER=AuthService
JWT_AUDIENCE=AuthService

REDIS_CACHE_EXPIRE=
ENCRYPTION_KEY=
```

IAService también requiere:

```env
API_IA_URL=
API_IA_MODEL=
API_IA_KEY=

SYSTEM_PROMPT=
DANGEROUS_PROMPT=
```

Los valores deben corresponder a la configuración de cada servicio y a sus mecanismos de validación.

Las cadenas de conexión a PostgreSQL deben apuntar a la base de datos correspondiente.

Ejemplo:

```env
DATABASE_URL=postgresql://postgres:TU_PASSWORD@localhost:5432/nootra_books
```

Las claves de seguridad y cifrado deben generarse y configurarse de acuerdo con los requisitos de cada servicio.

#### 10.2. Servicios .NET

AuthService y MensajeService utilizan User Secrets para almacenar información sensible durante el desarrollo.

Acceder a la carpeta de AuthService:

```bash
cd ~/proyectos/NootraBack/app/AuthService
```

Restaurar las dependencias:

```bash
dotnet restore
```

Configurar las cadenas de conexión:

```bash
dotnet user-secrets set "ConnectionStrings:DefaultConnection" "Host=localhost;Port=5432;Database=nootra_auth;Username=postgres;Password=TU_PASSWORD"

dotnet user-secrets set "ConnectionStrings:Redis" "localhost:6379"
```

Configurar las claves necesarias para JWT, cifrado y correo electrónico:

```bash
dotnet user-secrets set "Jwt:Key" "TU_CLAVE_JWT"

dotnet user-secrets set "Encryption:Key" "TU_CLAVE_DE_CIFRADO"

dotnet user-secrets set "Email:SenderEmail" "TU_CORREO"

dotnet user-secrets set "Email:Password" "TU_CREDENCIAL_DE_CORREO"
```

Acceder a MensajeService:

```bash
cd ~/proyectos/NootraBack/app/MensajeService
```

Restaurar las dependencias:

```bash
dotnet restore
```

Configurar sus conexiones:

```bash
dotnet user-secrets set "ConnectionStrings:DefaultConnection" "Host=localhost;Port=5432;Database=nootra_mensajes;Username=postgres;Password=TU_PASSWORD"

dotnet user-secrets set "ConnectionStrings:Redis" "localhost:6379"
```

Configurar los valores JWT y de cifrado:

```bash
dotnet user-secrets set "Jwt:SecretKey" "TU_CLAVE_JWT"

dotnet user-secrets set "Jwt:Issuer" "AuthService"

dotnet user-secrets set "Jwt:Audience" "AuthService"

dotnet user-secrets set "Encryption:Key" "TU_CLAVE_DE_CIFRADO"
```

> No deben utilizarse claves ficticias para intentar autenticar usuarios reales. Los valores de JWT y cifrado deben coincidir con los requisitos de los servicios que los validan.

### 11. Instalar dependencias de los servicios

Cada servicio debe instalar sus dependencias de manera independiente.

#### Servicios Python

Los servicios Python utilizan entornos virtuales para evitar conflictos entre dependencias.

Ejemplo de instalación:

```bash
cd ~/proyectos/NootraBack/app/BookService

python -m venv .venv

source .venv/bin/activate

pip install --upgrade pip

pip install -r requirimets.txt
```

El mismo procedimiento debe realizarse en:

```text
app/BookService
app/IAService
app/FastNotesService
app/TaskService
app/CalendarService
app/SubscriptionService
```

Cada servicio debe utilizar su archivo de dependencias correspondiente.

#### Servicios .NET

Para AuthService:

```bash
cd ~/proyectos/NootraBack/app/AuthService

dotnet restore
```

Para MensajeService:

```bash
cd ~/proyectos/NootraBack/app/MensajeService

dotnet restore
```

### 12. Aplicar las migraciones

Después de configurar las bases de datos y las conexiones, es necesario crear las tablas correspondientes.

#### Servicios Python: Alembic

Los servicios Python utilizan Alembic para administrar las migraciones.

Ejemplo con BookService:

```bash
cd ~/proyectos/NootraBack/app/BookService

source .venv/bin/activate

alembic upgrade head
```

Repetir el procedimiento para:

- BookService.
- IAService.
- FastNotesService.
- TaskService.
- CalendarService.
- SubscriptionService.

Siempre se debe ejecutar Alembic desde el directorio del servicio correspondiente.

#### Servicios .NET: Entity Framework Core

AuthService:

```bash
cd ~/proyectos/NootraBack/app/AuthService

dotnet ef database update
```

MensajeService:

```bash
cd ~/proyectos/NootraBack/app/MensajeService

dotnet ef database update
```

Cada servicio aplica sus propias migraciones sobre su base de datos.

### 13. Ejecutar los servicios

Una vez instaladas las dependencias, configuradas las conexiones y aplicadas las migraciones, los servicios pueden ejecutarse individualmente.

#### Servicios Python

Activar el entorno virtual y ejecutar Uvicorn.

Ejemplo:

```bash
cd ~/proyectos/NootraBack/app/BookService

source .venv/bin/activate

uvicorn MODULO:APLICACION --reload --port PUERTO
```

Los valores `MODULO`, `APLICACION` y `PUERTO` deben sustituirse por los valores definidos en el punto de entrada de cada servicio.

Repetir el procedimiento para IAService, FastNotesService, TaskService, CalendarService y SubscriptionService.

#### Servicios .NET

AuthService:

```bash
cd ~/proyectos/NootraBack/app/AuthService

dotnet run
```

MensajeService:

```bash
cd ~/proyectos/NootraBack/app/MensajeService

dotnet run
```

Las direcciones y puertos dependen de la configuración de cada proyecto.

### 14. Verificar la instalación

Antes de comenzar a utilizar Nootra, comprobar que las herramientas principales estén instaladas.

```bash
git --version

python --version

pip --version

pyenv --version

dotnet --version

psql --version

redis-server --version

uvicorn --version
```

Comprobar PostgreSQL:

```bash
sudo systemctl status postgresql
```

Comprobar Redis:

```bash
redis-cli ping
```

Comprobar las bases de datos:

```bash
sudo -u postgres psql -l
```

Comprobar las migraciones de un servicio Python:

```bash
cd ~/proyectos/NootraBack/app/BookService

source .venv/bin/activate

alembic current
```

Comprobar las migraciones de un servicio .NET:

```bash
cd ~/proyectos/NootraBack/app/AuthService

dotnet ef migrations list
```

### 15. Orden recomendado de preparación y ejecución

Para evitar errores derivados de dependencias no disponibles, se recomienda preparar el entorno en el siguiente orden:

1. Instalar WSL 2 y Ubuntu.
2. Actualizar Ubuntu e instalar herramientas básicas.
3. Instalar Git.
4. Instalar Python, pip y pyenv.
5. Instalar .NET 8 y Entity Framework Core Tools.
6. Instalar PostgreSQL.
7. Crear las ocho bases de datos.
8. Instalar Redis.
9. Instalar Visual Studio Code y la extensión WSL.
10. Clonar NootraBack.
11. Configurar las variables de entorno y User Secrets.
12. Crear los entornos virtuales e instalar dependencias.
13. Restaurar los paquetes .NET.
14. Aplicar las migraciones de Alembic y Entity Framework Core.
15. Iniciar los servicios.

---

## Configuración

Los servicios utilizan variables de entorno o mecanismos de administración de secretos para mantener separadas las credenciales de la configuración del código fuente.

**No se deben publicar contraseñas, claves JWT, claves de cifrado ni credenciales de proveedores externos.**

### Configuración de servicios Python

Los servicios Python comparten una estructura general de variables de entorno:

```env
APP_NAME=
DEBUG=
PORT=

DATABASE_URL=

SECRET_KEY=
JWT_ALGORITHM=
JWT_ISSUER=AuthService
JWT_AUDIENCE=AuthService

REDIS_CACHE_EXPIRE=
ENCRYPTION_KEY=
```

Cada variable tiene una responsabilidad específica:

| Variable | Propósito |
|---|---|
| `APP_NAME` | Nombre de la aplicación |
| `DEBUG` | Habilitar o deshabilitar el modo de depuración |
| `PORT` | Puerto de ejecución |
| `DATABASE_URL` | Cadena de conexión a PostgreSQL |
| `SECRET_KEY` | Clave utilizada por los mecanismos de seguridad configurados |
| `JWT_ALGORITHM` | Algoritmo de validación JWT |
| `JWT_ISSUER` | Emisor esperado del token |
| `JWT_AUDIENCE` | Audiencia esperada del token |
| `REDIS_CACHE_EXPIRE` | Tiempo de expiración de caché cuando corresponde |
| `ENCRYPTION_KEY` | Clave de cifrado cuando el servicio la requiere |

#### Variables adicionales de IAService

IAService requiere variables adicionales para comunicarse con el proveedor de inteligencia artificial:

```env
API_IA_URL=
API_IA_MODEL=
API_IA_KEY=

SYSTEM_PROMPT=
DANGEROUS_PROMPT=
```

| Variable | Propósito |
|---|---|
| `API_IA_URL` | Dirección del proveedor de IA |
| `API_IA_MODEL` | Modelo utilizado |
| `API_IA_KEY` | Credencial del proveedor |
| `SYSTEM_PROMPT` | Instrucciones generales del asistente |
| `DANGEROUS_PROMPT` | Instrucciones adicionales para solicitudes identificadas como peligrosas |

### Dependencias Python

Los servicios Python utilizan FastAPI y comparten una base tecnológica común.

El archivo de dependencias de BookService se encuentra en:

```text
app/BookService/requirimets.txt
```

Para instalar sus dependencias:

```bash
cd app/BookService

python -m venv .venv
source .venv/bin/activate

pip install -r requirimets.txt
```

Los demás servicios Python siguen la misma base tecnológica general. IAService incorpora, además, las dependencias necesarias para la comunicación con el proveedor de inteligencia artificial.

### Configuración de AuthService

AuthService utiliza `appsettings.json` para la configuración general y .NET User Secrets para almacenar valores sensibles durante el desarrollo.

Ejemplo de configuración general:

```json
{
  "Email": {
    "Host": "smtp.gmail.com",
    "Port": 587,
    "SenderName": "Nootra",
    "SenderEmail": ""
  },
  "PasswordReset": {
    "FrontendUrl": "http://localhost:5173/reset-password",
    "TokenExpirationInMinutes": 15
  },
  "ConnectionStrings": {
    "DefaultConnection": "",
    "Redis": ""
  },
  "Jwt": {
    "Issuer": "AuthService",
    "Audience": "AuthService",
    "DurationInMinutes": 60
  },
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*"
}
```

Los siguientes valores se administran mediante User Secrets:

- `Jwt:Key`
- `Encryption:Key`
- `Email:SenderEmail`
- `Email:Password`
- `ConnectionStrings:Redis`
- `ConnectionStrings:DefaultConnection`

Para consultar los secretos configurados:

```bash
dotnet user-secrets list
```

Para establecer un secreto:

```bash
dotnet user-secrets set "Jwt:Key" "TU_CLAVE_JWT"
```

Ejemplo para configurar la conexión a PostgreSQL:

```bash
dotnet user-secrets set "ConnectionStrings:DefaultConnection" "Host=localhost;Port=5432;Database=nootra_auth;Username=postgres;Password=TU_PASSWORD"
```

Ejemplo para configurar Redis:

```bash
dotnet user-secrets set "ConnectionStrings:Redis" "localhost:6379"
```

### Configuración de MensajeService

MensajeService también utiliza `appsettings.json` y .NET User Secrets.

Configuración general:

```json
{
  "ConnectionStrings": {
    "DefaultConnection": "",
    "Redis": ""
  },
  "Jwt": {
    "Issuer": "AuthService",
    "Audience": "AuthService"
  },
  "FileStorage": {
    "RootPath": "App_Data/Uploads"
  },
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "AllowedHosts": "*"
}
```

Los secretos configurados incluyen:

- `Jwt:SecretKey`
- `Jwt:Issuer`
- `Jwt:Audience`
- `Encryption:Key`
- `ConnectionStrings:Redis`
- `ConnectionStrings:DefaultConnection`

Para establecer los valores:

```bash
dotnet user-secrets set "Jwt:SecretKey" "TU_CLAVE_JWT"

dotnet user-secrets set "Jwt:Issuer" "AuthService"

dotnet user-secrets set "Jwt:Audience" "AuthService"

dotnet user-secrets set "ConnectionStrings:Redis" "localhost:6379"

dotnet user-secrets set "ConnectionStrings:DefaultConnection" "Host=localhost;Port=5432;Database=nootra_mensajes;Username=postgres;Password=TU_PASSWORD"
```

> Los identificadores de User Secrets son propios de cada proyecto .NET. Ejecuta estos comandos desde la carpeta del servicio correspondiente.

---

## Bases de datos y migraciones

Nootra utiliza PostgreSQL como sistema de gestión de bases de datos.

Cada servicio mantiene su propio esquema de persistencia y administra sus migraciones de manera independiente.

### Servicios Python

Los servicios desarrollados con FastAPI utilizan Alembic.

Los directorios de migraciones se encuentran dentro de cada servicio y su configuración se define mediante `alembic.ini`.

Para consultar el estado de las migraciones:

```bash
alembic current
```

Para aplicar las migraciones pendientes:

```bash
alembic upgrade head
```

Para consultar el historial:

```bash
alembic history
```

Estos comandos deben ejecutarse desde la carpeta del servicio correspondiente y con su entorno virtual activado.

### Servicios .NET

AuthService y MensajeService utilizan Entity Framework Core.

Para aplicar las migraciones:

```bash
dotnet ef database update
```

Para consultar las migraciones disponibles:

```bash
dotnet ef migrations list
```

Los comandos deben ejecutarse desde el directorio del proyecto .NET correspondiente.

### Datos iniciales

Las bases de datos no requieren datos precargados para su inicialización.

Los registros se generan mediante las operaciones propias de cada servicio.

---

## Ejecución de los servicios

Antes de iniciar los servicios:

1. Verificar que PostgreSQL esté activo.
2. Verificar que Redis esté activo cuando el servicio lo requiera.
3. Crear las bases de datos correspondientes.
4. Configurar las variables de entorno o User Secrets.
5. Aplicar las migraciones.
6. Instalar las dependencias del servicio.

### Servicios Python

Activar el entorno virtual correspondiente:

```bash
cd app/BookService

source .venv/bin/activate
```

Iniciar el servidor mediante Uvicorn:

```bash
uvicorn MODULO:APLICACION --reload --port PUERTO
```

Los valores `MODULO`, `APLICACION` y `PUERTO` deben corresponder al punto de entrada y configuración real de cada servicio.

### Servicios .NET

Para iniciar AuthService:

```bash
cd app/AuthService

dotnet restore
dotnet run
```

Para iniciar MensajeService:

```bash
cd app/MensajeService

dotnet restore
dotnet run
```

Las direcciones y puertos de ejecución dependen de la configuración de cada proyecto.

---

## Autenticación y seguridad

La seguridad es una parte fundamental de Nootra, debido a que sus servicios administran información personal y recursos privados de cada usuario.

### JSON Web Tokens

Los servicios utilizan JWT para identificar y autenticar a los usuarios.

AuthService es responsable de emitir los tokens. Los demás servicios validan los tokens recibidos para permitir el acceso a los recursos correspondientes.

La validación contempla elementos como:

- Firma del token.
- Algoritmo de firma.
- Emisor.
- Audiencia.
- Expiración, cuando está definida.
- Identificador del usuario.

Los servicios Python obtienen el identificador del usuario mediante el claim `sub`.

### Protección de contraseñas

AuthService utiliza BCrypt para almacenar contraseñas mediante hash, evitando guardar contraseñas en texto plano.

### Cifrado de información

Se utilizan mecanismos de cifrado para proteger información sensible:

- AES-GCM en AuthService.
- Fernet en BookService.

### Revocación de tokens

AuthService utiliza Redis para mantener información de revocación de tokens.

Esto permite invalidar sesiones cuando se realizan operaciones como cerrar sesión o cambiar la contraseña.

### Validación de solicitudes

Los servicios aplican validaciones sobre los datos recibidos para evitar operaciones inválidas y mantener la integridad de la información.

### Protección de recursos

Los servicios verifican que los recursos consultados o modificados pertenezcan al usuario autenticado, evitando el acceso no autorizado a información de otros usuarios.

---

## Documentación de las API

Los servicios FastAPI y ASP.NET Core cuentan con documentación mediante Swagger/OpenAPI, de acuerdo con la configuración de cada aplicación.

En los servicios FastAPI se dispone de las siguientes rutas habituales:

| Ruta | Descripción |
|---|---|
| `/docs` | Interfaz Swagger UI |
| `/redoc` | Documentación ReDoc |
| `/openapi.json` | Especificación OpenAPI |

La documentación específica de los endpoints, parámetros, cuerpos de solicitud, respuestas y códigos de error se encuentra en los documentos `API.md` de los servicios que cuentan con ellos.

Para consultar la documentación interactiva, inicia el servicio correspondiente y accede a su ruta `/docs`.

---

## Control de versiones

El repositorio utiliza Git y GitHub para administrar el código fuente y mantener ramas de trabajo independientes.

Repositorio:

[https://github.com/cratos9/NootraBack](https://github.com/cratos9/NootraBack)

### Ramas de desarrollo

| Rama | Responsabilidad |
|---|---|
| `main` | Rama principal del proyecto |
| `AuthService` | Desarrollo de AuthService |
| `BookService` | Desarrollo de BookService |
| `IAService` | Desarrollo de IAService |
| `MensajeService` | Desarrollo de MensajeService |
| `feature/tasks` | Desarrollo de funcionalidades asignadas a Rafael |

Las ramas permiten separar el desarrollo de los módulos y posteriormente integrar los cambios en la rama principal.

---

## Validación

La validación de las API se realiza mediante herramientas de prueba manual y documentación interactiva.

Las principales herramientas utilizadas son:

- **Postman:** envío de solicitudes HTTP y validación de respuestas.
- **Swagger UI:** consulta e interacción con los endpoints.
- **ReDoc:** consulta de la documentación de las API.

Durante la validación se revisan aspectos como:

- Respuestas exitosas.
- Errores de validación.
- Autenticación y autorización.
- Acceso a recursos propios.
- Restricciones de operaciones.
- Persistencia de información.
- Comportamiento de los servicios ante solicitudes inválidas.

La validación descrita corresponde a pruebas manuales mediante Postman y Swagger; no se presenta como una suite automatizada de pruebas.

---

## Equipo de desarrollo

El proyecto fue desarrollado por:

| Integrante | Responsabilidades |
|---|---|
| Miguel Angel Quiroz Hernandez | AuthService, BookService, IAService y MensajeService |
| Jesús Rafael Contreras Gálvez | FastNotesService, TaskService, CalendarService y SubscriptionService |

El desarrollo se distribuyó por módulos para permitir que cada integrante trabajara de manera independiente en los servicios asignados.

---

## Trabajo futuro

Aunque el backend se encuentra finalizado, Nootra contempla oportunidades de evolución.

Entre las posibles etapas posteriores se encuentran:

- Desarrollo e integración del frontend.
- Despliegue de los servicios en un entorno de producción.
- Configuración de un dominio para acceder a la plataforma.
- Integración de los servicios en una experiencia unificada.
- Incorporación de nuevas funcionalidades.
- Optimización del rendimiento y consumo de recursos.
- Ampliación de los mecanismos de monitoreo y observabilidad.
- Integración de una pasarela de pagos real, en caso de requerirse.
- Ampliación de las capacidades del asistente de inteligencia artificial.

Estas actividades representan posibles etapas de evolución y no deben interpretarse como funcionalidades ya desplegadas.

---

## Licencia

Este repositorio no especifica actualmente una licencia de software.

El código fuente se encuentra disponible públicamente en GitHub, pero su publicación no implica por sí misma que se otorguen permisos de uso, modificación o distribución bajo una licencia de código abierto.

---

**Nootra Backend — Proyecto Integrador Final 2026**