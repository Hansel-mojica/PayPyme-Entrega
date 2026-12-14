# PAYPYME
## Documentación técnica — Fase 1: Estructura y configuración inicial

**Proyecto:** PayPyme — Cobros digitales simples y seguros para pequeños emprendimientos.  
**Asignatura:** Electiva I — Desarrollo de Software Fintech con IA.  
**Fase:** 1 de 5 — Fundamentos y configuración del sistema.

---

## 1. Introducción

La primera fase del desarrollo de PayPyme tuvo como propósito establecer los fundamentos técnicos del proyecto, preparando el entorno de desarrollo, organizando su estructura de carpetas y configurando los componentes necesarios para trabajar con una API REST y una base de datos relacional.

PayPyme es una plataforma de pagos simulados orientada a pequeños emprendimientos. Su objetivo es facilitar la creación de solicitudes de pago, la simulación de transacciones y la identificación preventiva de posibles anomalías.

En esta etapa se preparó la arquitectura inicial utilizando Python, FastAPI, PostgreSQL, SQLAlchemy y Pydantic v2.

## 2. Objetivos de la fase

### 2.1. Objetivo general

Establecer una estructura modular y configurar los componentes fundamentales del backend de PayPyme para permitir el desarrollo posterior de sus funcionalidades.

### 2.2. Objetivos específicos

- Configurar el entorno virtual de Python.
- Instalar las dependencias necesarias.
- Organizar el proyecto mediante una arquitectura modular.
- Configurar las variables de entorno.
- Establecer la conexión con PostgreSQL mediante SQLAlchemy.
- Definir los modelos relacionales de la aplicación.
- Crear los esquemas de validación utilizando Pydantic v2.
- Inicializar el servidor FastAPI y comprobar su funcionamiento.

## 3. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python 3.11+ | Lenguaje de programación del backend. |
| FastAPI | Desarrollo de la API REST. |
| Uvicorn | Servidor ASGI para ejecutar FastAPI. |
| PostgreSQL 18.7 | Sistema gestor de bases de datos. |
| SQLAlchemy 2 | ORM para gestionar las entidades y relaciones. |
| Psycopg2 | Controlador de conexión entre Python y PostgreSQL. |
| Pydantic v2 | Validación y serialización de datos. |
| Pydantic Settings | Gestión de configuraciones mediante variables de entorno. |
| Python-dotenv | Lectura de variables desde archivos `.env`. |

## 4. Estructura del proyecto

Se estableció una organización modular para separar las responsabilidades de cada componente.

```text
PayPyme/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   └── database.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py
│   │
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── schemas.py
│   │
│   ├── routers/
│   │   └── __init__.py
│   │
│   └── services/
│       └── __init__.py
│
├── tests/
│   └── __init__.py
│
├── .env
├── .env.example
├── .gitignore
└── requirements.txt
```

### Descripción de los directorios

- **app/core:** contiene la configuración general y componentes centrales de seguridad y aplicación.
- **app/database:** administra la conexión y las sesiones de la base de datos.
- **app/models:** contiene las entidades que representan las tablas de PostgreSQL.
- **app/schemas:** define los formatos de entrada y salida de la API.
- **app/routers:** aloja los endpoints REST.
- **app/services:** contendrá la lógica de negocio independiente de los endpoints.
- **tests:** contiene las pruebas automatizadas del sistema.

Esta organización permite mantener el código ordenado y facilita su mantenimiento y ampliación.

## 5. Configuración del entorno

Se creó un entorno virtual mediante el módulo `venv` de Python.

```cmd
python -m venv venv
venv\Scripts\activate
```

El entorno virtual permite instalar las dependencias del proyecto de forma independiente de otras aplicaciones Python instaladas en el equipo.

También se creó el archivo `requirements.txt` para registrar las bibliotecas utilizadas y facilitar su instalación.

```cmd
pip install -r requirements.txt
```

## 6. Gestión de variables de entorno

Se implementó un archivo `.env` para almacenar configuraciones que no deben estar directamente escritas en el código fuente.

Entre las variables configuradas se encuentran:

- `APP_NAME`: nombre de la aplicación.
- `APP_ENV`: entorno de ejecución.
- `DEBUG`: indicador de depuración.
- `DATABASE_URL`: dirección de conexión a PostgreSQL.
- `SECRET_KEY`: clave utilizada posteriormente para la autenticación.

Se creó también `.env.example` como plantilla de configuración.

El archivo `.gitignore` excluye elementos que no deben incluirse en el repositorio, como el entorno virtual, archivos temporales y credenciales privadas.

## 7. Configuración de PostgreSQL y SQLAlchemy

Se instaló PostgreSQL 18.7 y se creó la base de datos:

**Nombre:** `paypyme_db`

Se configuró SQLAlchemy para establecer la comunicación entre la aplicación Python y PostgreSQL.

En `app/database/database.py` se definieron los siguientes componentes:

| Componente | Responsabilidad |
|---|---|
| `engine` | Administra la conexión con PostgreSQL. |
| `SessionLocal` | Genera sesiones para interactuar con la base de datos. |
| `Base` | Clase base de los modelos ORM. |
| `get_db()` | Proporciona sesiones y garantiza su cierre. |

Se utilizó el controlador `psycopg2` mediante la siguiente configuración:

```text
postgresql+psycopg2://usuario:contraseña@localhost:5432/paypyme_db
```

La conexión fue comprobada mediante una consulta SQL que permitió recuperar la versión del servidor PostgreSQL.

**Resultado obtenido:** PostgreSQL 18.7, compilación de 64 bits para Windows.

## 8. Diseño de los modelos relacionales

Se definieron dos entidades principales utilizando SQLAlchemy.

### 8.1. Modelo User

Representa a los comercios registrados en PayPyme.

| Campo | Tipo | Descripción |
|---|---|---|
| id | Integer | Identificador primario. |
| email | String(150) | Correo electrónico único. |
| password_hash | String(255) | Contraseña almacenada como hash. |
| business_name | String(150) | Nombre del comercio. |
| created_at | DateTime | Fecha de registro. |

### 8.2. Modelo PaymentRequest

Representa las solicitudes de pago y sus transacciones simuladas.

| Campo | Tipo | Descripción |
|---|---|---|
| id | Integer | Identificador primario. |
| reference | String(30) | Referencia única de pago. |
| merchant_id | Integer | Identificador del comercio propietario. |
| customer_name | String(150) | Nombre del cliente. |
| amount | Numeric(12,2) | Importe monetario. |
| concept | String(255) | Descripción del pago. |
| payment_link | String(255) | Enlace de pago simulado. |
| status | Enum | Estado de la solicitud. |
| payment_method_masked | String(50) | Método de pago enmascarado. |
| idempotency_key | String(100) | Clave para identificar operaciones repetidas. |
| is_flagged | Boolean | Indicador de posible anomalía. |
| alert_reason | String(500) | Explicación de una alerta. |
| created_at | DateTime | Fecha de creación. |
| updated_at | DateTime | Fecha de actualización. |

### 8.3. Relación entre entidades

Se estableció una relación de uno a muchos (1:N).

Un comercio puede tener múltiples solicitudes de pago, mientras que cada solicitud pertenece a un único comercio.

La relación se implementó mediante una clave foránea `merchant_id` en la tabla `payment_requests`.

### 8.4. Estados de las solicitudes

Se definió una enumeración denominada `PaymentStatus` con los siguientes estados:

- `pendiente`
- `procesando`
- `aprobada`
- `rechazada`
- `cancelada`

Estos estados representan el ciclo de vida de una solicitud de pago.

### 8.5. Tratamiento de valores monetarios

Se utilizó el tipo `Numeric(12,2)` de SQLAlchemy con `asdecimal=True`.

Esta decisión permite representar importes monetarios mediante valores `Decimal`, evitando los errores de precisión asociados al uso de números de punto flotante (`float`).

## 9. Esquemas de validación con Pydantic v2

Se implementaron esquemas para validar los datos intercambiados entre los clientes y la API.

Los esquemas definidos fueron:

| Esquema | Función |
|---|---|
| `UserCreate` | Validar los datos de registro de un comercio. |
| `UserResponse` | Definir la información pública de un comercio. |
| `PaymentRequestCreate` | Validar los datos de una solicitud de pago. |
| `PaymentRequestResponse` | Estructurar la respuesta de una solicitud. |
| `PaymentProcess` | Validar los datos de una simulación de pago. |
| `PaymentSummary` | Representar el resumen de las transacciones. |

Se implementó un tipo monetario personalizado denominado `MoneyAmount`, basado en `Decimal` y validadores de Pydantic.

Este tipo establece las siguientes condiciones:

- El importe debe ser mayor que cero.
- No se aceptan valores `float`.
- Se permiten como máximo dos posiciones decimales.
- El importe debe ser finito.
- Se limita la precisión a doce dígitos.

También se utilizó `ConfigDict(from_attributes=True)` para permitir la conversión de modelos SQLAlchemy a esquemas de respuesta.

## 10. Inicialización de FastAPI

Se configuró el archivo `app/main.py` como punto de entrada de la aplicación.

Se definieron los siguientes elementos:

- Inicialización de la instancia FastAPI.
- Configuración del nombre, descripción y versión.
- Importación de los modelos para registrar sus metadatos.
- Creación inicial de las tablas mediante `Base.metadata.create_all()`.
- Endpoint raíz `/`.
- Endpoint de comprobación `/health`.

La aplicación se ejecuta mediante:

```cmd
python -m uvicorn app.main:app --reload
```

Se utilizó esta modalidad para iniciar Uvicorn como módulo de Python, debido a que Windows bloqueó inicialmente la ejecución directa de `uvicorn.exe` mediante una política de Device Guard.

## 11. Pruebas y verificaciones realizadas

Durante esta fase se realizaron comprobaciones para verificar la configuración inicial.

| Prueba | Resultado |
|---|---|
| Creación del entorno virtual | Exitoso |
| Instalación de dependencias | Exitoso |
| Instalación de PostgreSQL 18.7 | Exitoso |
| Creación de `paypyme_db` | Exitoso |
| Conexión desde SQLAlchemy | Exitoso |
| Consulta de versión de PostgreSQL | Exitoso |
| Inicio del servidor FastAPI | Exitoso |
| Inicialización de los modelos | Configurada |
| Creación de tablas | Configurada mediante `create_all()` |

La documentación interactiva de FastAPI se encuentra disponible mediante:

```text
http://127.0.0.1:8000/docs
```

El endpoint de comprobación del servidor se encuentra disponible en:

```text
http://127.0.0.1:8000/health
```

## 12. Resultado de la fase

Al finalizar la primera fase se establecieron los fundamentos técnicos de PayPyme.

Se dispone de:

1. Un proyecto Python organizado modularmente.
2. Un entorno virtual con las dependencias necesarias.
3. Una configuración centralizada mediante variables de entorno.
4. Una base de datos PostgreSQL 18.7.
5. Una conexión funcional mediante SQLAlchemy.
6. Dos modelos relacionales principales.
7. Esquemas Pydantic para validar la información.
8. Una aplicación FastAPI inicializada y documentada mediante Swagger UI.

Estos componentes constituyen la base sobre la cual se implementarán los procesos de autenticación, gestión de solicitudes de pago, procesamiento de transacciones y detección de anomalías.

## 13. Conclusión

La primera fase permitió preparar la infraestructura de software necesaria para el desarrollo del MVP PayPyme.

La separación entre modelos, esquemas, configuración y acceso a datos proporciona una estructura organizada que facilita la implementación de nuevas funcionalidades sin concentrar todas las responsabilidades en un único archivo.

Asimismo, la elección de PostgreSQL, SQLAlchemy y Pydantic permite trabajar con persistencia relacional, operaciones monetarias precisas y validación de información.

Con esta base técnica establecida, el proyecto queda preparado para avanzar hacia la segunda fase, enfocada en la seguridad y la implementación de los endpoints REST necesarios para administrar y procesar pagos simulados.
