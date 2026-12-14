
import { useState } from "react";

import AuthPage from "./pages/AuthPage";
import Dashboard from "./pages/Dashboard";
import CreatePayment from "./pages/CreatePayment";
import PaymentHistory from "./pages/PaymentHistory";
import PublicPayment from "./pages/PublicPayment";

function App() {
    const [authenticated, setAuthenticated] = useState(
        Boolean(localStorage.getItem("token"))
    );

    const [page, setPage] = useState("dashboard");

    // Detectar si se abrió un enlace público de pago
    const paymentMatch = window.location.pathname.match(
        /^\/pago\/(PP-[A-F0-9]+)$/i
    );

    // Los clientes no necesitan iniciar sesión
    if (paymentMatch) {
        return <PublicPayment reference={paymentMatch[1]} />;
    }

    function handleLogout() {
        localStorage.removeItem("token");
        setAuthenticated(false);
        setPage("dashboard");
    }

    // Autenticación del comerciante
    if (!authenticated) {
        return (
            <AuthPage onLogin={() => setAuthenticated(true)} />
        );
    }

    // Crear cobro
    if (page === "create") {
        return (
            <CreatePayment
                onBack={() => setPage("dashboard")}
            />
        );
    }

    // Historial
    if (page === "history") {
        return (
            <PaymentHistory
                onBack={() => setPage("dashboard")}
            />
        );
    }

    // Dashboard
    return (
        <Dashboard
            onCreatePayment={() => setPage("create")}
            onHistory={() => setPage("history")}
            onLogout={handleLogout}
        />
    );
}

export default App;
