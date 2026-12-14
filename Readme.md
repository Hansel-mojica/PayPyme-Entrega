# PayPyme 💳

**Cobros digitales simples y seguros para pequeños emprendimientos.**

PayPyme es un MVP académico de una pasarela de pagos simulada. Permite a los comerciantes crear solicitudes de cobro, compartir enlaces de pago y consultar sus transacciones desde una interfaz web.

También incorpora un detector básico de anomalías que analiza patrones de las transacciones y genera alertas preventivas.

> ⚠️ **Importante:** PayPyme es exclusivamente una aplicación de demostración. No procesa dinero real, no utiliza tarjetas bancarias reales y no está conectado a entidades financieras.

---

## 📋 Características principales

- Registro e inicio de sesión de comerciantes.
- Autenticación mediante JWT.
- Creación de solicitudes de pago.
- Generación de referencias y enlaces públicos de cobro.
- Simulación de pagos aprobados y rechazados.
- Historial de transacciones.
- Dashboard con resumen de actividad.
- Detector de anomalías basado en reglas.
- Alertas preventivas para operaciones inusuales.
- Validación de datos y control de idempotencia.

## 🛠️ Tecnologías

| Componente | Tecnología |
|---|---|
| Backend | Python + FastAPI |
| Base de datos | PostgreSQL |
| ORM | SQLAlchemy |
| Validación | Pydantic |
| Seguridad | bcrypt + JWT |
| Frontend | React |
| Herramienta frontend | Vite |
| Estilos | CSS |
| Pruebas | pytest |

---

## 📦 Requisitos previos

Antes de ejecutar el proyecto, necesitas instalar:

- Python 3.11 o superior.
- Node.js y npm.
- PostgreSQL 18 o una versión compatible.
- Git (opcional, para clonar el repositorio).

Comprueba que las herramientas estén disponibles:

```cmd
python --version
node --version
npm --version
psql --version
```

## 🚀 Instalación

### 1. Obtener el proyecto

Si utilizas Git:

```cmd
git clone URL_DEL_REPOSITORIO
cd PayPyme
```

También puedes descargar el proyecto como ZIP y extraerlo.

### 2. Crear el entorno virtual

Desde la carpeta raíz:

```cmd
python -m venv venv
```

Activarlo en Windows CMD:

```cmd
venv\Scripts\activate
```

### 3. Instalar las dependencias del backend

```cmd
pip install -r requirements.txt
```

### 4. Configurar PostgreSQL

Crea una base de datos llamada:

```sql
CREATE DATABASE paypyme_db;
```

Después, configura las variables de entorno necesarias en el archivo `.env`, tomando como referencia `.env.example`.

Asegúrate de configurar correctamente:

- La conexión a PostgreSQL.
- La clave secreta utilizada para JWT.
- Los parámetros de configuración requeridos por la aplicación.

No compartas tu archivo `.env` ni publiques claves secretas.

### 5. Instalar las dependencias del frontend

Desde la raíz del proyecto:

```cmd
cd frontend
npm install
```

---

## ▶️ Ejecutar la aplicación

PayPyme requiere ejecutar el backend y el frontend por separado.

### Terminal 1: Backend

Desde la raíz del proyecto, con el entorno virtual activado:

```cmd
python -m uvicorn app.main:app --reload
```

El backend estará disponible en:

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs

### Terminal 2: Frontend

Desde la carpeta `frontend`:

```cmd
npm run dev
```

La interfaz estará disponible en:

http://localhost:5173

**Mantén ambas terminales abiertas mientras utilizas la aplicación.**

---

# 🧪 Guía de pruebas

Esta sección permite probar las funcionalidades principales de PayPyme.

## 1. Registrar un comerciante

1. Abre http://localhost:5173.
2. Selecciona la opción de registro.
3. Introduce el nombre del emprendimiento, correo electrónico y contraseña.
4. Completa el registro.
5. Inicia sesión con las credenciales creadas.

Cada persona que pruebe la aplicación puede registrar su propio comerciante.

## 2. Crear una solicitud de pago

Desde el Dashboard:

1. Selecciona la opción para crear un pago.
2. Introduce el nombre del cliente.
3. Especifica el importe.
4. Escribe el concepto del cobro.
5. Crea la solicitud.

El sistema generará una referencia y un enlace público de pago.

## 3. Realizar un pago de prueba

Abre el enlace generado.

En la página pública podrás consultar los datos de la solicitud y seleccionar una tarjeta de prueba.

### Tarjetas disponibles

| Número de tarjeta | Resultado |
|---|---|
| `4242424242424242` | Pago aprobado |
| `4000000000000002` | Pago rechazado |

Estas tarjetas son valores ficticios utilizados exclusivamente para la simulación.

No introduzcas información de tarjetas bancarias reales.

## 4. Consultar el resultado

Después de procesar el pago:

- Se muestra el estado de la transacción.
- Se presenta el método de pago enmascarado.
- Se muestra una alerta cuando el detector identifica alguna anomalía.
- El resultado queda registrado en el historial del comerciante.

## 5. Consultar el Dashboard y el historial

Regresa al panel principal para comprobar los cambios.

Puedes revisar:

- Resumen de operaciones.
- Pagos aprobados.
- Pagos pendientes.
- Pagos rechazados.
- Alertas preventivas.
- Historial de solicitudes.

---

# 🤖 Pruebas del detector de anomalías

PayPyme incorpora un detector básico de anomalías basado en reglas.

Su objetivo es identificar patrones inusuales en las transacciones de prueba.

### Reglas de detección

| Regla | Condición |
|---|---|
| Importe inusual | El importe supera tres veces el promedio histórico de pagos aprobados del comerciante. |
| Solicitudes repetidas | Se detectan solicitudes repetidas del mismo cliente dentro de cinco minutos. |
| Horario inusual | La operación ocurre entre las 00:00 y las 04:59, hora de Panamá. |
| Rechazos consecutivos | Los tres pagos anteriores del mismo cliente fueron rechazados. |

### Ejemplo: importe inusual

Para probar esta regla:

1. Registra un comerciante.
2. Crea una solicitud por un importe pequeño, por ejemplo, B/.10.
3. Procesa el pago con la tarjeta aprobada.
4. Crea otra solicitud para el mismo comerciante por B/.1,000.
5. Procesa el segundo pago con la tarjeta aprobada.
6. Consulta el resultado.

El segundo pago debería generar una alerta por superar tres veces el promedio histórico de pagos aprobados.

**Importante:** una alerta no significa que el pago haya sido rechazado. El detector únicamente marca operaciones que podrían requerir revisión.

---

# 🧪 Ejecutar las pruebas automatizadas

El proyecto incluye pruebas con pytest.

Desde la raíz del proyecto y con el entorno virtual activado:

```cmd
python -m pytest tests -v
```

La última ejecución completa registrada durante el desarrollo obtuvo:

```text
26 passed, 1 warning
```

Las pruebas cubren:

- Autenticación.
- Registro de comerciantes.
- Creación de solicitudes.
- Procesamiento de pagos.
- Validaciones.
- Idempotencia.
- Separación de información entre comerciantes.
- Resúmenes de pagos.
- Detección de anomalías.

Las pruebas automatizadas utilizan una base de datos SQLite en memoria para aislar los datos de prueba.

---

# 📚 Documentación adicional

La documentación técnica y los diagramas del proyecto se encuentran en la carpeta `documentation/`.

Para consultar los endpoints y probar la API directamente, visita:

http://localhost:8000/docs

---

# ⚠️ Limitaciones conocidas

- Las transacciones son simuladas.
- No existe integración con bancos ni proveedores de pagos reales.
- El detector utiliza reglas predefinidas y no un modelo de inteligencia artificial entrenado.
- Las alertas no determinan automáticamente si existe fraude.
- La funcionalidad de cancelación está contemplada en el modelo, pero no dispone de un endpoint específico.
- La aplicación es un prototipo académico y no está preparada para procesar pagos en producción.

---

# 👨‍💻 Proyecto académico

**PayPyme — Pasarela de pagos simulada para pequeños emprendimientos.**

Desarrollado como proyecto académico para demostrar la integración de tecnologías backend, frontend, bases de datos, seguridad, procesamiento simulado y detección básica de anomalías.

**Versión:** 1.0

**Estado:** MVP académico.