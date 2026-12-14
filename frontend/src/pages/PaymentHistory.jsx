
import { useEffect, useMemo, useState } from "react";
import { getPayments } from "../services/paymentService";
import "../styles/PaymentHistory.css";

function money(value) {
    return new Intl.NumberFormat("es-PA", {
        style: "currency",
        currency: "USD"
    }).format(Number(value || 0));
}

function date(value) {
    return new Date(value).toLocaleString("es-PA", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit"
    });
}

function normalizeStatus(status) {
    return String(status).toUpperCase().split(".").pop();
}

const statusLabels = {
    APROBADA: "Aprobado",
    PENDIENTE: "Pendiente",
    RECHAZADA: "Rechazado",
    PROCESANDO: "Procesando",
    CANCELADA: "Cancelado"
};

export default function PaymentHistory({ onBack }) {
    const [payments, setPayments] = useState([]);
    const [filter, setFilter] = useState("TODOS");
    const [selectedPayment, setSelectedPayment] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadPayments() {
            try {
                const data = await getPayments();
                setPayments(data);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadPayments();
    }, []);

    const filteredPayments = useMemo(() => {
        if (filter === "TODOS") return payments;

        return payments.filter(
            payment => normalizeStatus(payment.status) === filter
        );
    }, [payments, filter]);

    if (loading) {
        return (
            <main className="history-container">
                <p>Cargando historial...</p>
            </main>
        );
    }

    if (error) {
        return (
            <main className="history-container">
                <p className="history-error">{error}</p>
                <button onClick={onBack}>Volver al panel</button>
            </main>
        );
    }

    if (selectedPayment) {
        const payment = selectedPayment;
        const status = normalizeStatus(payment.status);

        return (
            <main className="history-container">
                <section className="history-card">
                    <button
                        className="history-back"
                        onClick={() => setSelectedPayment(null)}
                    >
                        ← Volver al historial
                    </button>

                    <div className="detail-heading">
                        <span>Detalle de operación</span>
                        <h1>{money(payment.amount)}</h1>
                        <span className={`history-status status-${status.toLowerCase()}`}>
                            {statusLabels[status] || status}
                        </span>
                    </div>

                    <div className="detail-list">
                        <div>
                            <span>Cliente</span>
                            <strong>{payment.customer_name}</strong>
                        </div>

                        <div>
                            <span>Concepto</span>
                            <strong>{payment.concept}</strong>
                        </div>

                        <div>
                            <span>Referencia</span>
                            <strong>{payment.reference}</strong>
                        </div>

                        <div>
                            <span>Método de pago</span>
                            <strong>{payment.payment_method_masked || "Sin procesar"}</strong>
                        </div>

                        <div>
                            <span>Fecha de creación</span>
                            <strong>{date(payment.created_at)}</strong>
                        </div>

                        <div>
                            <span>Última actualización</span>
                            <strong>{date(payment.updated_at)}</strong>
                        </div>
                    </div>

                    {payment.is_flagged && (
                        <div className="history-alert">
                            <strong>⚠ Alerta preventiva</strong>
                            <p>
                                {payment.alert_reason ||
                                    "Esta operación presenta un comportamiento inusual."}
                            </p>
                            <small>
                                La alerta no significa que el pago haya sido rechazado.
                            </small>
                        </div>
                    )}
                </section>
            </main>
        );
    }

    return (
        <main className="history-container">
            <header className="history-header">
                <button className="history-back" onClick={onBack}>
                    ← Volver al panel
                </button>

                <h1>Historial de cobros</h1>
                <p>Consulta las operaciones de tu comercio.</p>
            </header>

            <section className="history-card">
                <div className="history-summary">
                    <strong>{filteredPayments.length}</strong>
                    <span>operaciones encontradas</span>
                </div>

                <div className="history-filters">
                    {["TODOS", "PENDIENTE", "APROBADA", "RECHAZADA"].map(status => (
                        <button
                            key={status}
                            className={filter === status ? "active" : ""}
                            onClick={() => setFilter(status)}
                        >
                            {status === "TODOS"
                                ? "Todos"
                                : statusLabels[status]}
                        </button>
                    ))}
                </div>

                {filteredPayments.length === 0 ? (
                    <div className="history-empty">
                        <h3>No hay cobros para mostrar</h3>
                        <p>Prueba con otro filtro o crea una nueva solicitud.</p>
                    </div>
                ) : (
                    <div className="history-list">
                        {filteredPayments.map(payment => {
                            const status = normalizeStatus(payment.status);

                            return (
                                <button
                                    className="history-item"
                                    key={payment.id}
                                    onClick={() => setSelectedPayment(payment)}
                                >
                                    <div className="history-item-main">
                                        <strong>{payment.customer_name}</strong>
                                        <span>{payment.concept}</span>
                                        <small>{date(payment.created_at)}</small>
                                    </div>

                                    <div className="history-item-side">
                                        <strong>{money(payment.amount)}</strong>

                                        <span className={`history-status status-${status.toLowerCase()}`}>
                                            {statusLabels[status] || status}
                                        </span>

                                        {payment.is_flagged && (
                                            <small className="flag-label">
                                                ⚠ Alerta
                                            </small>
                                        )}
                                    </div>
                                </button>
                            );
                        })}
                    </div>
                )}
            </section>
        </main>
    );
}
