
import { useState } from "react";
import { login, register } from "../services/authService";
import "../styles/AuthPage.css";

export default function AuthPage({ onLogin }) {
    const [mode, setMode] = useState("login");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [businessName, setBusinessName] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    async function handleSubmit(event) {
        event.preventDefault();
        setError("");
        setLoading(true);

        try {
            if (mode === "register") {
                await register(email, password, businessName);
            }

            await login(email, password);
            onLogin();
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    return (
        <main className="auth-container">
            <section className="auth-card">
                <div className="brand">
                    <div className="brand-icon">P</div>
                    <h1>PayPyme</h1>
                    <p>Cobros digitales simples y seguros</p>
                </div>

                <div className="auth-heading">
                    <h2>
                        {mode === "login"
                            ? "Bienvenido de nuevo"
                            : "Crea tu cuenta"}
                    </h2>

                    <p>
                        {mode === "login"
                            ? "Ingresa a tu cuenta para administrar tus cobros."
                            : "Registra tu emprendimiento y comienza a cobrar."}
                    </p>
                </div>

                <form onSubmit={handleSubmit}>
                    {mode === "register" && (
                        <label>
                            Nombre del comercio
                            <input
                                type="text"
                                value={businessName}
                                onChange={(e) =>
                                    setBusinessName(e.target.value)
                                }
                                placeholder="Mi Tiendita"
                                minLength={2}
                                maxLength={150}
                                required
                            />
                        </label>
                    )}

                    <label>
                        Correo electrónico
                        <input
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder="correo@ejemplo.com"
                            required
                        />
                    </label>

                    <label>
                        Contraseña
                        <input
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            placeholder="Mínimo 8 caracteres"
                            minLength={8}
                            maxLength={128}
                            required
                        />
                    </label>

                    {error && (
                        <div className="auth-error" role="alert">
                            {error}
                        </div>
                    )}

                    <button
                        type="submit"
                        className="primary-button"
                        disabled={loading}
                    >
                        {loading
                            ? "Procesando..."
                            : mode === "login"
                                ? "Iniciar sesión"
                                : "Crear cuenta"}
                    </button>
                </form>

                <div className="auth-switch">
                    {mode === "login" ? (
                        <>
                            ¿Todavía no tienes cuenta?
                            <button
                                type="button"
                                onClick={() => {
                                    setMode("register");
                                    setError("");
                                }}
                            >
                                Crear cuenta
                            </button>
                        </>
                    ) : (
                        <>
                            ¿Ya tienes una cuenta?
                            <button
                                type="button"
                                onClick={() => {
                                    setMode("login");
                                    setError("");
                                }}
                            >
                                Iniciar sesión
                            </button>
                        </>
                    )}
                </div>

                <p className="auth-footer">
                    PayPyme · Plataforma de cobros digitales
                </p>
            </section>
        </main>
    );
}
