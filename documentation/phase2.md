# PayPyme — Documentación de la Fase 2
## Seguridad y desarrollo de endpoints REST

### 1. Introducción

Durante la segunda fase del desarrollo de PayPyme se implementaron los mecanismos de autenticación y seguridad, junto con los principales endpoints REST necesarios para gestionar solicitudes de pago y ejecutar transacciones simuladas.

El objetivo fue permitir que los comercios registrados pudieran autenticarse, crear solicitudes de pago, procesarlas y consultar su historial y resumen financiero.

### 2. Objetivos

- Implementar autenticación mediante JWT.
- Proteger los endpoints que requieren un usuario autenticado.
- Incorporar el registro e inicio de sesión de comercios.
- Desarrollar la creación y consulta de solicitudes de pago.
- Simular el procesamiento de pagos aprobados y rechazados.
- Implementar un mecanismo básico de idempotencia.
- Proporcionar un resumen de las operaciones financieras.

### 3. Seguridad y autenticación

Se desarrolló un mecanismo de autenticación basado en JSON Web Tokens (JWT).

**Componentes implementados:**

- `security.py`: contiene las funciones para generar y verificar hashes de contraseñas, así como generar tokens JWT.
- `dependencies.py`: valida los tokens recibidos y obtiene el usuario autenticado desde la base de datos.
- `auth.py`: contiene los endpoints para registrar e iniciar sesión.

Las contraseñas se almacenan mediante hashes, evitando guardar las contraseñas originales en la base de datos.

Los endpoints protegidos utilizan la dependencia `get_current_user`, que verifica la identidad del usuario antes de permitir el acceso.

### 4. Endpoints de autenticación

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/auth/register` | Registra un nuevo comercio. |
| POST | `/auth/login` | Autentica al comercio y devuelve un JWT. |

### 5. Gestión de solicitudes de pago

Se desarrolló el módulo `payments.py`, encargado de gestionar las solicitudes y sus operaciones.

**Creación de solicitudes**

`POST /payments/requests`

Permite crear una solicitud de pago utilizando los siguientes datos:

- Nombre del cliente.
- Importe.
- Concepto de la operación.

El sistema genera automáticamente una referencia única con el formato `PP-XXXXXXXXXXXX` y construye un enlace de pago asociado.

La solicitud se almacena inicialmente con estado `pendiente`.

**Consulta del historial**

`GET /payments`

Permite consultar las solicitudes pertenecientes al comercio autenticado.

**Consulta del resumen financiero**

`GET /payments/summary`

Devuelve los importes acumulados de pagos aprobados, pendientes y rechazados, además del total de alertas registradas.

### 6. Procesamiento de pagos simulados

Se implementó el endpoint:

`POST /payments/{reference}/process`

Este endpoint permite procesar una solicitud utilizando números de tarjeta de prueba.

Se configuraron dos escenarios:

| Número de prueba | Resultado |
|---|---|
| `4242424242424242` | Pago aprobado. |
| `4000000000000002` | Pago rechazado. |

Estos números se utilizan exclusivamente para simular resultados. No se realizan cobros reales ni se establece conexión con entidades bancarias.

El sistema actualiza el estado de la solicitud y almacena una representación enmascarada del método de pago.

### 7. Idempotencia

Se incorporó el atributo `idempotency_key` para identificar solicitudes de procesamiento y evitar que una misma operación sea ejecutada nuevamente.

Cuando se recibe una solicitud con la misma clave de idempotencia asociada al pago ya procesado, el sistema devuelve el resultado existente.

También se contempla la restricción de unicidad de las claves para evitar su reutilización en solicitudes diferentes.

Esta implementación corresponde a una versión básica de idempotencia. Su comportamiento bajo solicitudes concurrentes deberá reforzarse y verificarse en una fase posterior.

### 8. Pruebas y verificaciones realizadas

Las pruebas funcionales se realizaron mediante la documentación interactiva de Swagger UI, disponible en `/docs`.

| Prueba | Resultado observado |
|---|---|
| Registro de comercio | Satisfactorio. |
| Inicio de sesión | Satisfactorio. |
| Autenticación mediante JWT | Satisfactorio. |
| Creación de solicitud | HTTP 