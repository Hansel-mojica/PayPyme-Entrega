
import { useEffect, useState } from "react";
import {
    getPublicPayment,
    processPublicPayment
} from "../services/paymentService";
import "../styles/PublicPayment.css";

function formatMoney(value) {
    return new Intl.NumberFormat("es-PA", {
        style: "currency",
        currency: "USD"
    }).format(Number(value || 0));
}

export default function PublicPayment({ reference }) {
    const [payment, setPayment] = useState(null);
    const [cardNumber, setCardNumber] = useState("");
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(true);
    const [processing, setProcessing] = useState(false);
    const [error, setError] = useState("");

    useEffect(() => {
        async function loadPayment() {
            try {
                const data = await getPublicPayment(reference);
                setPayment(data);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        }

        loadPayment();
    }, [reference]);

    async function handlePayment(event) {
        event.preventDefault();
        setError("");
        setProcessing(true);

        try {
            const data = await processPublicPayment(
                reference,
                cardNumber
            );

            setPayment(data);
            setResult(data);
        } catch (err) {
            setError(err.message);
        } finally {
            setProcessing(false);
        }
    }

    if (loading) {
        return (
            <main className="public-container">
                <p>Consultando solicitud de pago...</p>
            </main>
        );
    }

    if (error && !payment) {
        return (
            <main className="public-container">
                <section className="public-card">
                    <h1>No pudimos encontrar el cobro</h1>
                    <p>{error}</p>
                </section>
            </main>
        );
    }

    if (result) {
        const approved = result.status === "aprobada";

        return (
            <main className="public-container">
                <section className="public-card public-result">
                    <div className={`public-result-icon ${approved ? "success" : "failure"}`}>
                        {approved ? "✓" : "×"}
                    </div>

                    <h1>
                        {approved
                            ? "¡Pago realizado!"
                            : "No pudimos procesar el pago"}
                    </h1>

                    <p>
                        {approved
                            ? "La operación fue aprobada correctamente."
                            : "La tarjeta de prueba fue rechazada."}
                    </p>

                    <div className="public-result-details">
                        <span>Importe</span>
                        <strong>{formatMoney(result.amount)}</strong>

                        <span>Referencia</span>
                        <strong>{result.reference}</strong>

                        <span>Estado</span>
                        <strong>{result.status}</strong>
                    </div>

                    {result.is_flagged && (
                        <div className="public-warning">
                            <strong>Alerta preventiva</strong>
                            <p>
                                Esta operación presenta un comportamiento
                                inusual y requiere revisión del comercio.
                            </p>
                        </div>
                    )}

                    <p className="public-disclaimer">
                        Esta es una simulación de pago. No se realizó ningún
                        movimiento de dinero real.
                    </p>
                </section>
            </main>
        );
    }

    const pending = payment.status === "pendiente";

    return (
        <main className="public-container">
            <section className="public-card">
                <div className="public-brand">
                    <div className="public-brand-icon">P</div>
                    <strong>PayPyme</strong>
                </div>

                <button
                    type="button"
                    className="public-back-button"
                    onClick={() => window.location.href = "/"}
                >
                    ← Volver al panel
                </button>

                <div className="public-heading">
                    <span>Solicitud de pago</span>
                    <h1>{formatMoney(payment.amount)}</h1>
                    <p>Pago solicitado por un comercio.</p>
                </div>

                <div className="public-details">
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
                </div>

                {pending ? (
                    <form onSubmit={handlePayment} className="public-form">
                        <label>
                            Tarjeta de prueba
                            <select
                                value={cardNumber}
                                onChange={(e) => setCardNumber(e.target.value)}
                                required
                            >
                                <option value="">Selecciona una tarjeta</option>
                                <option value="4242424242424242">
                                    **** 4242 — Aprobada
                                </option>
                                <option value="4000000000000002">
                                    **** 0002 — Rechazada
                                </option>
                            </select>
                        </label>

                        {error && (
                            <div className="public-error" role="alert">
                                {error}
                            </div>
                        )}

                        <button
                            type="submit"
                            disabled={processing}
                        >
                            {processing ? "Procesando..." : "Pagar ahora"}
                        </button>
                    </form>
                ) : (
                    <div className="public-warning">
                        <strong>Solicitud no disponible</strong>
                        <p>
                            Esta solicitud ya no está pendiente.
                            Estado actual: {payment.status}.
                        </p>
                    </div>
                )}

                <p className="public-disclaimer">
                    Entorno académico de simulación. No se utilizan tarjetas
                    reales ni se realizan cobros de dinero.
                </p>
                <button
                    type="button"
                    className="public-back-button"
                    onClick={() => window.location.href = "/"}
                >
                    Volver al panel
                </button>
            </section>
        </main>
    );
}
