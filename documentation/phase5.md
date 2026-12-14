# PayPyme — Fase 5: Documentación técnica

## 1. Diagrama de arquitectura

Representa la organización general del sistema y la comunicación entre sus componentes.

```mermaid
flowchart TD
    U[Comercio / Usuario] --> UI[Interfaz web - Figma]
    UI --> API[API REST - FastAPI]

    API --> AUTH[Autenticación y seguridad]
    API --> PAY[Gestión de pagos]
    API --> SUMMARY[Resumen e historial]

    AUTH --> SEC[Hash de contraseñas y JWT]
    PAY --> DB[(PostgreSQL)]
    AUTH --> DB
    SUMMARY --> DB

    PAY --> AI[Detector de anomalías]
    AI --> ALERT[Generación de alertas]
    ALERT --> DB
```

**Descripción:**

- La interfaz representa la experiencia visual del comercio.
- FastAPI recibe y procesa las solicitudes.
- El módulo de autenticación administra el acceso.
- El módulo de pagos crea y procesa transacciones simuladas.
- PostgreSQL almacena los usuarios y las solicitudes.
- El detector analiza patrones y genera alertas preventivas.

La interfaz de Figma representa el diseño visual; no implica que todas sus pantallas estén conectadas actualmente al backend.

## 2. Diagrama entidad-relación (ER)

Representa la estructura de almacenamiento de PayPyme.

```mermaid
erDiagram
    USERS ||--o{ PAYMENT_REQUESTS : registra

    USERS {
        int id PK
        string email UK
        string password_hash
        string business_name
        datetime created_at
    }

    PAYMENT_REQUESTS {
        int id PK
        string reference UK
        int merchant_id FK
        string customer_name
        decimal amount
        string concept
        string payment_link UK
        enum status
        string payment_method_masked
        string idempotency_key UK
        boolean is_flagged
        string alert_reason
        datetime created_at
        datetime updated_at
    }
```

**Descripción:**

Un usuario representa un comercio registrado en PayPyme. Cada comercio puede crear múltiples solicitudes de pago.

La tabla `payment_requests` almacena la información de cada operación, incluyendo su estado, importe, referencia, método de pago enmascarado y posibles alertas.

La relación entre ambas tablas es de uno a muchos: un usuario puede tener muchas solicitudes, pero cada solicitud pertenece a un único comercio.

## 3. Diagrama de flujo del proceso de pago

Describe el recorrido de una solicitud desde su creación hasta su resultado.

```mermaid
flowchart TD
    A[Comercio inicia sesión] --> B[Crear solicitud de pago]
    B --> C[Validar información]
    C --> D{Datos válidos?}

    D -- No --> E[Mostrar error]
    D -- Sí --> F[Guardar solicitud pendiente]

    F --> G[Generar referencia y enlace]
    G --> H[Cliente accede al enlace]
    H --> I[Introducir tarjeta de prueba]
    I --> J[Procesar pago simulado]

    J --> K{Tarjeta de prueba}
    K -- Aprobación --> L[Pago aprobado]
    K -- Rechazo --> M[Pago rechazado]

    L --> N[Analizar anomalías]
    M --> N

    N --> O{Se detecta anomalía?}
    O -- Sí --> P[Generar alerta preventiva]
    O -- No --> Q[Guardar resultado]

    P --> Q
    Q --> R[Actualizar historial y resumen]
```

**Descripción:**

El comercio crea una solicitud con el nombre del cliente, importe y concepto. PayPyme valida los datos y genera una referencia junto con un enlace de pago.

El cliente utiliza una tarjeta de prueba para simular el pago. El sistema determina si la operación es aprobada o rechazada y posteriormente ejecuta el detector de anomalías.

Si se identifica un comportamiento inusual, se genera una alerta que queda registrada junto con la transacción.

## 4. Diagrama de secuencia

Representa la comunicación entre los participantes durante el procesamiento de un pago.

```mermaid
sequenceDiagram
    actor Comercio
    actor Cliente
    participant API as FastAPI
    participant DB as PostgreSQL
    participant IA as Detector de anomalías

    Comercio->>API: Crear solicitud de pago
    API->>DB: Guardar solicitud pendiente
    DB-->>API: Solicitud registrada
    API-->>Comercio: Referencia y enlace

    Cliente->>API: Enviar datos de tarjeta de prueba
    API->>DB: Consultar solicitud
    DB-->>API: Datos de la solicitud

    API->>API: Validar idempotencia
    API->>API: Simular procesamiento
    API->>IA: Analizar patrones de transacción

    IA->>DB: Consultar historial del comercio
    DB-->>IA: Transacciones anteriores
    IA-->>API: Resultado del análisis

    API->>DB: Actualizar estado y posibles alertas
    DB-->>API: Confirmación

    API-->>Cliente: Resultado del pago
    Comercio->>API: Consultar historial
    API->>DB: Obtener transacciones
    DB-->>API: Historial actualizado
    API-->>Comercio: Mostrar resultados y alertas
```

**Descripción:**

El diagrama muestra cómo FastAPI coordina la operación, consulta PostgreSQL y solicita al detector de anomalías el análisis de la transacción.

El resultado final se almacena y puede consultarse desde el historial del comercio.

## 5. Diagrama de máquina de estados

Representa los estados definidos para una solicitud de pago.

```mermaid
stateDiagram-v2
    [*] --> Pendiente

    Pendiente --> Procesando: Iniciar pago
    Procesando --> Aprobada: Tarjeta aprobada
    Procesando --> Rechazada: Tarjeta rechazada

    Pendiente --> Cancelada: Cancelación

    Aprobada --> [*]
    Rechazada --> [*]
    Cancelada --> [*]
```

**Descripción:**

Los estados definidos en PayPyme son:

- `PENDIENTE`: solicitud creada, todavía sin procesar.
- `PROCESANDO`: operación en proceso.
- `APROBADA`: pago simulado exitosamente.
- `RECHAZADA`: pago simulado rechazado.
- `CANCELADA`: estado contemplado en el modelo de datos.

La alerta de anomalía no constituye un estado adicional. Una transacción puede estar aprobada o rechazada y, simultáneamente, tener una alerta preventiva.

**Nota de implementación:** el estado `CANCELADA` está definido en el modelo, pero todavía no existe un endpoint de cancelación implementado. El diagrama representa los estados contemplados y la transición prevista, no una funcionalidad ya verificada.

---

## 6. Integración del detector de anomalías

PayPyme incorpora un mecanismo preventivo que analiza las transacciones de prueba utilizando reglas predefinidas.

| Regla | Condición |
|---|---|
| Monto inusual | Importe superior a tres veces el promedio histórico. |
| Solicitudes repetitivas | Varias solicitudes del mismo cliente en cinco minutos. |
| Horario inusual | Operación entre las 00:00 y las 04:59. |
| Rechazos consecutivos | Tres pagos rechazados consecutivamente. |

Cuando se identifica una anomalía, el sistema registra:

- `is_flagged`: indica si la operación generó una alerta.
- `alert_reason`: explica los motivos detectados.

El mecanismo no bloquea automáticamente las transacciones. Su finalidad es proporcionar información preventiva para una posible revisión humana.

## 7. Conclusión

La documentación técnica de PayPyme permite comprender su arquitectura, estructura de datos, flujo de procesamiento, comunicación entre componentes y ciclo de vida de las solicitudes de pago.

Los diagramas complementan la implementación realizada durante las fases anteriores y facilitan la explicación del funcionamiento del MVP.

**Estado de la documentación técnica: diagramas elaborados.**