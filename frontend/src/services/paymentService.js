
import { apiRequest } from "./api";

export async function getPaymentSummary() {
    return apiRequest("/payments/summary");
}

export async function getPayments() {
    return apiRequest("/payments");
}

export async function createPayment(paymentData) {
    return apiRequest("/payments/requests", {
        method: "POST",
        body: JSON.stringify(paymentData)
    });
}

export async function processPayment(reference, cardNumber, idempotencyKey) {
    return apiRequest(`/payments/${reference}/process`, {
        method: "POST",
        body: JSON.stringify({
            test_card_number: cardNumber,
            idempotency_key: idempotencyKey
        })
    });
}

export async function getPublicPayment(reference) {
    return apiRequest(`/payments/public/${reference}`);
}

export async function processPublicPayment(reference, cardNumber) {
    return apiRequest(`/payments/${reference}/process`, {
        method: "POST",
        body: JSON.stringify({
            test_card_number: cardNumber,
            idempotency_key: crypto.randomUUID()
        })
    });
}