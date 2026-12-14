# PayPyme — Documentación de la Fase 4
## Pruebas automatizadas y validación del sistema

### 1. Objetivo

Validar el funcionamiento de los componentes principales de PayPyme mediante pruebas automatizadas con `pytest`, verificando que los endpoints REST, la autenticación, el procesamiento de pagos, las validaciones y el detector de anomalías respondan correctamente.

### 2. Herramientas utilizadas

- **pytest:** ejecución de pruebas automatizadas.
- **FastAPI TestClient:** simulación de solicitudes HTTP.
- **SQLAlchemy:** gestión de modelos y sesiones de prueba.
- **SQLite en memoria:** base de datos aislada para las pruebas.
- **Pydantic:** validación de datos de entrada y salida.

Las pruebas utilizan una base de datos temporal para evitar modificar los registros de desarrollo en PostgreSQL.

### 3. Cobertura de pruebas

Se implementaron **26 pruebas automatizadas**, distribuidas de la siguiente manera:

| Área evaluada | Pruebas |
|---|---:|
| Detector de anomalías | 5 |
| Endpoints principales y salud del sistema | 1 |
| Registro e inicio de sesión | 4 |
| Protección de endpoints | 1 |
| Creación de solicitudes de pago | 1 |
| Procesamiento e idempotencia de pagos | 6 |
| Validación de montos | 5 |
| Aislamiento de pagos por comercio | 1 |
| Independencia de datos entre comercios | 1 |
| Resumen de pagos | 1 |
| **Total** | **26** |

### 4. Validaciones realizadas

**Autenticación y seguridad**
- Registro exitoso de usuarios.
- Prevención de correos duplicados.
- Inicio de sesión con credenciales válidas.
- Rechazo de credenciales incorrectas.
- Protección de endpoints que requieren autenticación.

**Gestión y procesamiento de pagos**
- Creación de solicitudes.
- Aprobación de pagos simulados.
- Rechazo de pagos simulados.
- Prevención del procesamiento de una solicitud ya procesada.
- Respuesta idempotente cuando se repite la misma solicitud con la misma clave.
- Respuesta 404 cuando no existe la referencia.

**Validación financiera**
- Rechazo de montos iguales a cero.
- Rechazo de montos negativos.
- Rechazo de valores con más de dos decimales.
- Rechazo de valores no finitos como `NaN` e `Infinity`.

**Separación de información**
- Cada comercio únicamente puede consultar sus propias solicitudes.
- Los resúmenes financieros se calculan independientemente por comercio.

**Detección de anomalías**
- Identificación de montos inusuales.
- Detección de solicitudes repetitivas.
- Identificación de operaciones en horarios inusuales.
- Detección de rechazos consecutivos.
- Confirmación de que una operación normal no genera alertas innecesarias.

### 5. Validación de idempotencia

Se agregó una prueba adicional para comprobar que una clave de idempotencia no pueda reutilizarse en dos solicitudes de pago diferentes.

Se identificó que el sistema inicialmente respondía con un error HTTP 500 al intentar reutilizar una clave globalmente única.

Se corrigió la lógica del endpoint de procesamiento para consultar si la clave ya está asociada a otra solicitud y responder con:

- **HTTP 200:** repetición de la misma operación con su misma clave.
- **HTTP 409:** intento de reutilizar una clave en otra solicitud.
- **HTTP 409:** intento de procesar nuevamente una solicitud que ya fue procesada con otra clave.

La restricción de unicidad en la base de datos también se mantiene como protección adicional.

### 6. Resultado de ejecución

Comando utilizado:

```cmd
python -m pytest -v
```

Resultado:

```text
collected 26 items

26 passed, 1 warning in 14.67s
```

<escape> </escape>

**Resultado:** 26 pruebas aprobadas y 0 pruebas fallidas.

Se presentó una advertencia de deprecación relacionada con el uso de `httpx` en `starlette.testclient`. Esta advertencia no afectó la ejecución ni los resultados de las pruebas.

### 7. Limitaciones

- Las pruebas automatizadas utilizan SQLite en memoria; no sustituyen una prueba completa de integración con PostgreSQL.
- Los pagos son simulados y no involucran tarjetas reales ni movimientos bancarios.
- La detección de anomalías utiliza reglas predefinidas, no un modelo de aprendizaje automático entrenado.
- La restricción de unicidad de idempotencia es global. Una futura ampliación podría definir su alcance por comercio.
- La restricción de base de datos protege contra duplicados concurrentes, aunque el manejo específico de posibles conflictos de concurrencia puede fortalecerse posteriormente.

### 8. Conclusión

La Fase 4 permitió comprobar que los componentes principales de PayPyme funcionan de acuerdo con los requisitos establecidos.

Las 26 pruebas aprobadas respaldan el comportamiento de la autenticación, la gestión de pagos, las validaciones de montos, el aislamiento de información y el detector de anomalías.

Con esta fase finalizada, el MVP cuenta con una base funcional y un conjunto de pruebas automatizadas que facilitan la detección de errores y futuras modificaciones.

**Estado de la Fase 4: COMPLETADA.**