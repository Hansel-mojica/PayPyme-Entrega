# PAYPYME
## Documentación técnica final del proyecto

**Versión:** 1.0  
**Proyecto:** PayPyme – Pasarela de pagos simulada para pequeños emprendimientos.  
**Tipo:** MVP académico  
**Tecnologías principales:** Python, FastAPI, PostgreSQL, SQLAlchemy, Pydantic, React y Vite.

---

# 1. Introducción

PayPyme es un prototipo de pasarela de pagos digitales orientado a pequeños emprendimientos. Su propósito es facilitar la creación y gestión de solicitudes de cobro mediante enlaces de pago, permitiendo simular transacciones y consultar sus resultados desde una interfaz web.

El proyecto aborda un problema frecuente entre pequeños comerciantes: la verificación manual de pagos y el riesgo de confiar en comprobantes falsificados o inconsistentes.

La solución permite centralizar las solicitudes de pago, consultar sus estados y generar alertas preventivas mediante un detector básico de anomalías.

**Importante:** PayPyme es un entorno académico de simulación. No procesa dinero real ni se conecta con entidades bancarias.

# 2. Objetivos

## 2.1. Objetivo general

Desarrollar un MVP de una pasarela de pagos simulada que permita a pequeños emprendimientos generar solicitudes de cobro, procesar transacciones de prueba y detectar comportamientos inusuales mediante un sistema básico de análisis de anomalías.

## 2.2. Objetivos específicos

- Implementar autenticación de comerciantes.
- Permitir la creación de solicitudes de pago.
- Generar referencias únicas y enlaces públicos de cobro.
- Simular transacciones aprobadas y rechazadas.
- Implementar controles de idempotencia.
- Registrar y consultar el historial de pagos.
- Generar alertas preventivas ante posibles anomalías.
- Desarrollar una interfaz web para gestionar las operaciones.
- Validar el funcionamiento mediante pruebas automatizadas.

# 3. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Lenguaje del backend |
| FastAPI | Desarrollo de la API REST |
| PostgreSQL | Base de datos relacional |
| SQLAlchemy | ORM y acceso a datos |
| Pydantic | Validación de información |
| bcrypt | Hash de contraseñas |
| JWT | Autenticación mediante tokens |
| React | Desarrollo de la interfaz |
| Vite | Herramienta de desarrollo frontend |
| CSS | Diseño y estilos |
| pytest | Pruebas automatizadas |

# 4. Arquitectura del sistema

PayPyme utiliza una arquitectura cliente-servidor dividida en dos componentes principales:

**Frontend:** desarrollado con React. Permite iniciar sesión, administrar solicitudes de pago, consultar el historial y visualizar los resultados de las transacciones.

**Backend:** desarrollado con FastAPI. Gestiona la autenticación, las solicitudes, el procesamiento simulado, la persistencia de datos y el análisis de anomalías.

**Base de datos:** PostgreSQL almacena los comerciantes y las solicitudes de pago.

## 4.1. Flujo general

1. El comerciante inicia sesión.
2. El frontend obtiene el token de autenticación.
3. El comerciante crea una solicitud de pago.
4. El backend registra la solicitud y genera una referencia única.
5. Se genera un enlace público para el cliente.
6. El cliente accede al enlace y selecciona una tarjeta de prueba.
7. El backend simula el resultado de la transacción.
8. Se ejecuta el detector de anomalías.
9. El resultado queda almacenado en PostgreSQL.
10. El comerciante puede consultar la información desde el Dashboard y el historial.

# 5. Estructura del proyecto

La organización principal del proyecto es la siguiente:

```text
PayPyme/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── security.py
│   │   └── dependencies.py
│   │
│   ├── database/
│   │   └── database.py
│   │
│   ├── models/
│   │   └── models.py
│   │
│   ├── schemas/
│   │   └── schemas.py
│   │
│   ├── routers/
│   │   ├── auth.py
│   │   └── payments.py
│   │
│   └── services/
│       └── anomaly_detector.py
│
├── tests/
│   ├── test_api.py
│   └── test_anomaly_detector.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── context/
│   │   └── styles/
│   ├── package.json
│   └── vite.config.js
│
├── documentation/
│
├── .env
├── .env.example
├── .gitignore
└── requirements.txt
```

# 6. Base de datos

Se utiliza PostgreSQL como sistema de gestión de base de datos.

Se definieron dos entidades principales:

## 6.1. Tabla users

Almacena la información de los comerciantes registrados.

| Campo | Descripción |
|---|---|
| id | Identificador del comerciante |
| email | Correo electrónico único |
| password_hash | Contraseña almacenada mediante hash |
| business_name | Nombre del emprendimiento |
| created_at | Fecha de creación |

## 6.2. Tabla payment_requests

Almacena las solicitudes de pago y sus resultados.

| Campo | Descripción |
|---|---|
| id | Identificador interno |
| reference | Referencia única del pago |
| merchant_id | Comerciante propietario |
| customer_name | Nombre del cliente |
| amount | Importe solicitado |
| concept | Concepto del cobro |
| payment_link | Enlace público |
| status | Estado de la solicitud |
| payment_method_masked | Método de pago enmascarado |
| idempotency_key | Clave de idempotencia |
| is_flagged | Indica si existe una alerta |
| alert_reason | Motivo de la alerta |
| created_at | Fecha de creación |
| updated_at | Última actualización |

## 6.3. Relación

Un comerciante puede tener múltiples solicitudes de pago.

La relación se implementa mediante `merchant_id`, que referencia el identificador de la tabla `users`.

## 6.4. Manejo de importes

Los importes monetarios se almacenan utilizando `NUMERIC(12,2)` y el tipo `Decimal` de Python.

Esto evita utilizar números de punto flotante para representar cantidades monetarias.

# 7. Estados de las solicitudes

El sistema contempla cinco estados:

| Estado | Descripción |
|---|---|
| pendiente | Solicitud creada y disponible para procesarse |
| procesando | Transacción en proceso de simulación |
| aprobada | Transacción aprobada |
| rechazada | Transacción rechazada |
| cancelada | Estado contemplado en el modelo |

El flujo principal implementado es:

**Pendiente → Procesando → Aprobada / Rechazada**

El estado cancelada está definido en el modelo, pero no se implementó una operación específica para cancelar solicitudes.

# 8. Autenticación y seguridad

Se implementaron mecanismos básicos de protección para el entorno académico.

## 8.1. Contraseñas

Las contraseñas no se almacenan directamente. Se utiliza bcrypt para generar hashes.

## 8.2. Autenticación JWT

Al iniciar sesión correctamente, el backend genera un token JWT firmado mediante HS256.

El token tiene una duración configurada de 60 minutos.

Las rutas privadas utilizan dependencias de FastAPI para verificar la identidad del comerciante.

## 8.3. Validación de información

Pydantic valida los datos recibidos por la API.

Entre las validaciones implementadas se encuentran:

- Correos electrónicos válidos.
- Longitud mínima y máxima de contraseñas.
- Campos obligatorios.
- Importes mayores que cero.
- Máximo de dos decimales.
- Rechazo de valores monetarios no finitos.
- Restricción de tarjetas a los números de prueba permitidos.

## 8.4. Idempotencia

Se implementó una clave de idempotencia única para cada operación procesada.

Su finalidad es evitar que una misma solicitud sea procesada repetidamente como si fueran operaciones diferentes.

El backend contempla:

- Reconocer un reintento con la misma clave y la misma solicitud.
- Rechazar la reutilización de una clave en otra solicitud.
- Evitar procesar nuevamente una solicitud que ya fue completada.

# 9. API REST

La API se desarrolló con FastAPI.

Los principales endpoints son:

## 9.1. Autenticación

| Método | Endpoint | Función |
|---|---|---|
| POST | /auth/register | Registrar un comerciante |
| POST | /auth/login | Iniciar sesión |

## 9.2. Pagos

| Método | Endpoint | Función |
|---|---|---|
| POST | /payments/requests | Crear una solicitud |
| POST | /payments/{reference}/process | Procesar una transacción simulada |
| GET | /payments | Consultar historial del comerciante |
| GET | /payments/summary | Consultar resumen financiero |
| GET | /payments/public/{reference} | Consultar una solicitud pública |

La documentación interactiva de la API está disponible mediante Swagger UI en:

`http://localhost:8000/docs`

# 10. Simulación de transacciones

PayPyme utiliza tarjetas ficticias para representar distintos resultados de procesamiento.

| Tarjeta de prueba | Resultado |
|---|---|
| 4242424242424242 | Aprobada |
| 4000000000000002 | Rechazada |

El sistema registra el resultado y almacena una descripción enmascarada del método de pago.

No se almacenan números completos de tarjetas reales.

# 11. Detector básico de anomalías

Uno de los componentes principales de PayPyme es el detector preventivo de anomalías, desarrollado en:

`app/services/anomaly_detector.py`

Este componente realiza una simulación de análisis de patrones sobre las transacciones de prueba.

No utiliza un modelo de aprendizaje automático entrenado. Se implementó mediante reglas de detección definidas previamente.

## 11.1. Reglas implementadas

**Regla 1. Importe inusual**

Identifica operaciones cuyo importe supera tres veces el promedio histórico de pagos aprobados del comerciante.

**Regla 2. Solicitudes repetidas**

Detecta solicitudes repetidas del mismo cliente dentro de un intervalo de cinco minutos.

**Regla 3. Horario inusual**

Identifica operaciones realizadas entre las 00:00 y las 04:59, utilizando la zona horaria de Panamá.

**Regla 4. Rechazos consecutivos**

Identifica operaciones cuando los tres pagos anteriores del mismo cliente fueron rechazados.

## 11.2. Funcionamiento

Cuando una transacción se procesa, el detector analiza el historial disponible y evalúa las reglas establecidas.

Si identifica alguna condición sospechosa:

- Marca la operación con `is_flagged = True`.
- Registra los motivos en `alert_reason`.
- Conserva el resultado original de la transacción.
- Permite que el comercio revise la alerta.

## 11.3. Importancia de las alertas

Las alertas son preventivas. No representan una confirmación de fraude ni provocan automáticamente el rechazo de una transacción.

La decisión de revisar una operación corresponde al comerciante.

# 12. Interfaz de usuario

El frontend fue desarrollado con React y Vite.

Se implementaron las siguientes pantallas:

## 12.1. Autenticación

Permite registrar comerciantes e iniciar sesión.

## 12.2. Dashboard

Presenta información general de las operaciones:

- Total de pagos aprobados.
- Total de pagos pendientes.
- Total de pagos rechazados.
- Cantidad de alertas preventivas.
- Actividad reciente.

## 12.3. Creación de pagos

Permite introducir:

- Nombre del cliente.
- Importe.
- Concepto del cobro.

Al crear una solicitud, se muestra su referencia y el enlace público generado.

## 12.4. Página pública de pago

Permite consultar los datos de una solicitud sin iniciar sesión como comerciante.

El cliente puede seleccionar una tarjeta de prueba y realizar la simulación.

Al finalizar, se presenta el resultado de la transacción y, cuando corresponde, una alerta preventiva.

## 12.5. Historial

Permite consultar las solicitudes del comerciante, sus estados y los detalles asociados.

# 13. Pruebas automatizadas

Se utilizó pytest para comprobar el comportamiento del backend.

La suite de pruebas se divide en dos archivos principales:

- `tests/test_api.py`
- `tests/test_anomaly_detector.py`

## 13.1. Pruebas de API

Se verificaron aspectos como:

- Disponibilidad de la API.
- Registro de comerciantes.
- Prevención de correos duplicados.
- Inicio de sesión.
- Protección de endpoints.
- Creación de solicitudes.
- Procesamiento aprobado y rechazado.
- Validación de importes.
- Idempotencia.
- Aislamiento de información entre comerciantes.
- Resumen financiero.
- Manejo de solicitudes inexistentes.

## 13.2. Pruebas del detector

Se verificaron los cuatro escenarios de anomalías y un escenario sin anomalías.

## 13.3. Resultado registrado

La última ejecución completa documentada de la suite obtuvo:

**26 pruebas aprobadas.**

```text
26 passed, 1 warning
```

Se registró una advertencia de deprecación relacionada con la integración de Starlette y HTTPX en el entorno de pruebas. No impidió la aprobación de las pruebas.

# 14. Configuración y ejecución

## 14.1. Requisitos

- Python 3.11 o superior.
- Node.js y npm.
- PostgreSQL.
- Dependencias de Python y JavaScript.

## 14.2. Configuración del backend

Instalar las dependencias:

```cmd
pip install -r requirements.txt
```

Configurar las variables de entorno en `.env`, incluyendo la conexión a PostgreSQL y los parámetros de seguridad.

Crear la base de datos `paypyme_db` en PostgreSQL.

Iniciar el backend:

```cmd
python -m uvicorn app.main:app --reload
```

La API estará disponible en:

`http://localhost:8000`

## 14.3. Configuración del frontend

Ingresar al directorio:

```cmd
cd frontend
```

Instalar dependencias:

```cmd
npm install
```

Iniciar React:

```cmd
npm run dev
```

La interfaz estará disponible en:

`http://localhost:5173`

## 14.4. Ejecución de pruebas

Desde la raíz del proyecto:

```cmd
python -m pytest tests -v
```

# 15. Limitaciones del proyecto

PayPyme es un MVP académico y presenta las siguientes limitaciones:

1. No realiza transacciones bancarias reales.
2. No se conecta con proveedores de servicios de pago.
3. Las tarjetas utilizadas son exclusivamente ficticias.
4. El detector de anomalías funciona mediante reglas, no mediante un modelo de IA entrenado.
5. Las alertas requieren interpretación y revisión humana.
6. El estado cancelada está contemplado en el modelo, pero no cuenta con un endpoint específico.
7. La página pública de procesamiento es una simulación y no debe utilizarse como infraestructura de pagos en producción.
8. Se requieren controles adicionales de seguridad, como mecanismos de autorización pública más robustos y protección contra abuso, antes de un despliegue real.

# 16. Conclusiones

El desarrollo de PayPyme permitió construir un prototipo funcional de una pasarela de pagos simulada, integrando una API REST, una base de datos relacional y una interfaz web.

Se implementaron funcionalidades para registrar comerciantes, generar solicitudes de cobro, simular transacciones, consultar historiales y presentar resúmenes de actividad.

Además, se incorporó un detector básico de anomalías que permite identificar comportamientos inusuales mediante reglas preventivas y generar alertas para su revisión.

El proyecto permitió aplicar conocimientos de desarrollo backend, frontend, modelado de bases de datos, validación de información, autenticación, seguridad básica y pruebas automatizadas.

En conclusión, PayPyme cumple el propósito de demostrar cómo un pequeño emprendimiento podría gestionar solicitudes de cobro digitales dentro de un entorno controlado de simulación, dejando una base técnica que podría ampliarse en futuras versiones.

---

**Fin de la documentación técnica final de PayPyme.**