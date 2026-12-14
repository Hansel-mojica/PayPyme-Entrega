
import { useEffect, useState } from "react";
import { getPaymentSummary, getPayments } from "../services/paymentService";
import "../styles/Dashboard.css";

function formatMoney(value) {
    return new Intl.NumberFormat("es-PA", {
        style: "currency",
        currency: "USD"
    }).format(Number(value || 0));
}

function formatDate(value) {
    return new Date(value).toLocaleDateString("es-PA", {
        day: "2-digit",
        month: "short",
        year: "numeric"
    });
}

function getStatusLabel(status) {
    const labels = {
        APROBADA: "Aprobado",
        PENDIENTE: "Pendiente",
        RECHAZADA: "Rechazado",
        PROCESANDO: "Procesando",
        CANCELADA: "Cancelado"
    };

    return labels[status] || status;
}

export default function Dashboard({ onCreatePayment, onHistory, onLogout }) {
    const [summary, setSummary] = useState(null);
    const [payments, setPayments] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadDashboard() {
            try {
                const [summaryData, paymentData] = await Promise.all([
                    getPaymentSummary(),
                    getPayments()
                ]);

                setSummary(summaryData);
                setPayments(paymentData);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadDashboard();
    }, []);

    if (loading) {
        return <main className="dashboard-container">Cargando PayPyme...</main>;
    }

    if (error) {
        return (
            <main className="dashboard-container">
                <p className="dashboard-error">{error}</p>
                <button onClick={onLogout}>Cerrar sesión</button>
            </main>
        );
    }

    const recentPayments = payments.slice(0, 5);
    const alerts = payments.filter(payment => payment.is_flagged);

    return (
        <main className="dashboard-container">
            <header className="dashboard-header">
                <div>
                    <span className="dashboard-greeting">Panel principal</span>
                    <h1>¡Bienvenido a PayPyme!</h1>
                    <p>Administra tus cobros y revisa tu actividad.</p>
                </div>

                <button className="logout-button" onClick={onLogout}>
                    Salir
                </button>
            </header>

            <section className="balance-card">
                <span>Total cobrado</span>
                <h2>{formatMoney(summary.total_approved)}</h2>

                <div className="balance-details">
                    <div>
                        <span>Pendiente</span>
                        <strong>{formatMoney(summary.total_pending)}</strong>
                    </div>

                    <div>
                        <span>Rechazado</span>
                        <strong>{formatMoney(summary.total_rejected)}</strong>
                    </div>
                </div>

                <button onClick={onCreatePayment}>
                    + Crear cobro
                </button>
            </section>

            <section className="dashboard-stats">
                <article className="stat-card">
                    <span>Operaciones</span>
                    <strong>{payments.length}</strong>
                </article>

                <article className="stat-card">
                    <span>Alertas preventivas</span>
                    <strong>{summary.total_alerts}</strong>
                </article>
            </section>

            {alerts.length > 0 && (
                <section className="alerts-section">
                    <div className="section-heading">
                        <div>
                            <h2>Alertas preventivas</h2>
                            <p>Operaciones que requieren atención.</p>
                        </div>
                        <span className="alert-counter">{alerts.length}</span>
                    </div>

                    {alerts.slice(0, 3).map(payment => (
                        <article className="alert-card" key={payment.id}>
                            <div>
                                <strong>{payment.customer_name}</strong>
                                <span>{payment.reference}</span>
                            </div>

                            <strong>{formatMoney(payment.amount)}</strong>

                            <p>{payment.alert_reason || "Se detectó una anomalía."}</p>
                        </article>
                    ))}
                </section>
            )}

            <section className="recent-section">
                <div className="section-heading">
                    <div>
                        <h2>Últimos movimientos</h2>
                        <p>Actividad reciente de tu comercio.</p>
                    </div>

                    <button onClick={onHistory}>Ver todos</button>
                </div>

                {recentPayments.length === 0 ? (
                    <div className="empty-state">
                        <h3>Aún no tienes cobros</h3>
                        <p>Cuando crees tu primera solicitud, aparecerá aquí.</p>
                    </div>
                ) : (
                    <div className="payments-list">
                        {recentPayments.map(payment => (
                            <article className="payment-item" key={payment.id}>
                                <div className="payment-icon">₿</div>

                                <div className="payment-info">
                                    <strong>{payment.customer_name}</strong>
                                    <span>{payment.concept}</span>
                                    <small>{formatDate(payment.created_at)}</small>
                                </div>

                                <div className="payment-amount">
                                    <strong>{formatMoney(payment.amount)}</strong>
                                    <span className={`status status-${String(payment.status).toLowerCase()}`}>
                                        {getStatusLabel(payment.status)}
                                    </span>
                                </div>
                            </article>
                        ))}
                    </div>
                )}
            </section>
        </main>
    );
}
