# PayPyme — Documentación de la Fase 3
## Motor de detección de anomalías

### 1. Objetivo

Implementar un mecanismo preventivo que identifique comportamientos inusuales durante el procesamiento de pagos simulados, generando alertas para revisión humana sin bloquear automáticamente las operaciones.

### 2. Implementación

Se desarrolló el módulo:

`app/services/anomaly_detector.py`

La función principal `detect_anomalies()` analiza las operaciones de un comercio mediante consultas a la base de datos y devuelve una lista de alertas.

La detección se integra en el endpoint de procesamiento de pagos, antes de confirmar los cambios en la base de datos.

Cuando se identifican anomalías:

- `is_flagged` cambia a `true`.
- `alert_reason` almacena los motivos detectados.
- El estado del pago conserva su resultado normal: aprobado o rechazado.
- La operación queda disponible para revisión humana.

### 3. Reglas de detección

| Regla | Condición |
|---|---|
| Monto inusual | Importe superior a tres veces el promedio histórico de pagos aprobados del comercio. |
| Solicitudes repetidas | Dos o más solicitudes anteriores del mismo cliente durante los últimos cinco minutos. |
| Horario inusual | Operación realizada entre las 00:00 y las 04:59, hora de Panamá. |
| Rechazos consecutivos | Los tres pagos anteriores del mismo cliente fueron rechazados. |

Las reglas pueden generar más de una alerta para una misma operación.

### 4. Pruebas automatizadas

Archivo: `tests/test_anomaly_detector.py`

Se implementaron cinco pruebas con pytest y una base de datos SQLite en memoria.

| Prueba | Resultado |
|---|---|
| Detección de monto inusual | APROBADA |
| Detección de solicitudes repetidas | APROBADA |
| Detección de horario inusual | APROBADA |
| Detección de tres rechazos consecutivos | APROBADA |
| Operación sin anomalías | APROBADA |

**Resultado:** 5 pruebas aprobadas de 5.

Tiempo de ejecución: 0.95 segundos.

### 5. Validación de integración

Se realizó una prueba desde Swagger utilizando un pago simulado de B/. 1,000.00.

Resultado obtenido:

- Referencia: `PP-DDCFF8F6D0AD`
- Estado: `aprobada`
- Tarjeta enmascarada: `**** 4242`
- Anomalía detectada: `true`
- Motivo: importe superior a tres veces el promedio histórico.

También se verificó el resumen financiero:

| Indicador | Resultado |
|---|---:|
| Total aprobado | B/. 1,025.50 |
| Total pendiente | B/. 0.00 |
| Total rechazado | B/. 75.00 |
| Total de alertas | 1 |

La alerta se reflejó correctamente en el resumen del comercio.

### 6. Dependencias adicionales

Se incorporó `tzdata` para permitir el uso de zonas horarias IANA en entornos Windows.

```text
tzdata>=2025.2
```

La zona horaria utilizada es `America/Panama`.

### 7. Alcance y limitaciones

El mecanismo implementado es un motor de detección basado en reglas. No utiliza un modelo de Machine Learning entrenado.

Las alertas representan indicadores preventivos y no determinan por sí solas que una operación sea fraudulenta.

La revisión humana es necesaria antes de tomar decisiones adicionales.

### 8. Estado de la fase

**FASE 3 COMPLETADA Y VALIDADA.**

Se implementaron las cuatro reglas de detección, se aprobaron las cinco pruebas automatizadas y se verificó el funcionamiento mediante una operación real dentro del entorno simulado de PayPyme.
