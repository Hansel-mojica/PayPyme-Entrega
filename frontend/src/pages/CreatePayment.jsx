
import { useState } from "react";
import { createPayment } from "../services/paymentService";
import "../styles/CreatePayment.css";

export default function CreatePayment({ onBack }) {
    const [customerName, setCustomerName] = useState("");
    const [amount, setAmount] = useState("");
    const [concept, setConcept] = useState("");
    const [payment, setPayment] = useState(null);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    async function handleSubmit(event) {
        event.preventDefault();
        setError("");
        setLoading(true);

        try {
            const result = await createPayment({
                customer_name: customerName.trim(),
                amount: amount,
                concept: concept.trim()
            });

            setPayment(result);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    async function copyLink() {
        try {
            await navigator.clipboard.writeText(payment.payment_link);
        } catch {
            setError("No se pudo copiar el enlace. Puedes seleccionarlo manualmente.");
        }
    }

    if (payment) {
        return (
            <main className="create-container">
                <section className="create-card result-card">
                    <div className="result-icon">✓</div>

                    <h1>Cobro creado</h1>
                    <p className="result-description">
                        La solicitud se registró correctamente.
                    </p>

                    <div className="created-amount">
                        <span>Importe solicitado</span>
                        <strong>
                            {new Intl.NumberFormat("es-PA", {
                                style: "currency",
                                currency: "USD"
                            }).format(Number(payment.amount))}
                        </strong>
                    </div>

                    <div className="result-details">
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
                            <span>Estado</span>
                            <strong>{payment.status}</strong>
                        </div>
                    </div>

                    <label className="link-label">
                        Enlace de pago
                        <input
                            type="text"
                            value={payment.payment_link}
                            readOnly
                        />
                    </label>

                    <button
                        className="create-primary-button"
                        onClick={copyLink}
                    >
                        Copiar enlace
                    </button>

                    <button className="create-secondary-button" onClick={onBack}>
                        Volver al panel
                    </button>
                </section>
            </main>
        );
    }

    return (
        <main className="create-container">
            <section className="create-card">
                <button className="back-button" onClick={onBack}>
                    ← Volver
                </button>

                <div className="create-heading">
                    <span>Nuevo cobro</span>
                    <h1>Crea una solicitud de pago</h1>
                    <p>
                        Introduce los datos para generar un enlace de cobro
                        para tu cliente.
                    </p>
                </div>

                <form onSubmit={handleSubmit} className="create-form">
                    <label>
                        Nombre del cliente
                        <input
                            type="text"
                            value={customerName}
                            onChange={(e) => setCustomerName(e.target.value)}
                            placeholder="Ej. Juan Pérez"
                            minLength={2}
                            maxLength={150}
                            required
                        />
                    </label>

                    <label>
                        Importe (USD)
                        <input
                            type="number"
                            value={amount}
                            onChange={(e) => setAmount(e.target.value)}
                            placeholder="0.00"
                            min="0.01"
                            max="9999999999.99"
                            step="0.01"
                            required
                        />
                    </label>

                    <label>
                        Concepto del cobro
                        <textarea
                            value={concept}
                            onChange={(e) => setConcept(e.target.value)}
                            placeholder="Describe el producto o servicio..."
                            minLength={2}
                            maxLength={255}
                            rows={3}
                            required
                        />
                    </label>

                    {error && (
                        <div className="create-error" role="alert">
                            {error}
                        </div>
                    )}

                    <button
                        type="submit"
                        className="create-primary-button"
                        disabled={loading}
                    >
                        {loading ? "Creando cobro..." : "Generar cobro"}
                    </button>
                </form>

                <p className="create-note">
                    Se generará una referencia única y un enlace de pago simulado.
                </p>

                <button
                    className="create-primary-button"
                    onClick={() => window.open(
                        payment.payment_link,
                        "_blank",
                        "noopener,noreferrer"
                    )}
                >
                    Abrir página de pago
                </button>
            </section>
        </main>
    );
}
