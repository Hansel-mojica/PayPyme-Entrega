
import { apiRequest } from "./api";

export async function login(email, password) {
    const data = await apiRequest("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password })
    });

    localStorage.setItem("token", data.access_token);

    return data;
}

export async function register(email, password, business_name) {
    return await apiRequest("/auth/register", {
        method: "POST",
        body: JSON.stringify({
            email,
            password,
            business_name
        })
    });
}

export function logout() {
    localStorage.removeItem("token");
}
