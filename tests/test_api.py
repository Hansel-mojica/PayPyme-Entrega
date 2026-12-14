
import pytest

from decimal import Decimal
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database.database import Base, get_db


# ==================================
# BASE DE DATOS TEMPORAL PARA TESTS
# ==================================

@pytest.fixture
def client():

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# ==================================
# FUNCIONES AUXILIARES
# ==================================

def register_user(client, email="tienda@test.com"):

    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "PayPyme123",
            "business_name": "Tienda de prueba"
        }
    )

    return response


def login_user(client, email="tienda@test.com"):

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "PayPyme123"
        }
    )

    return response.json()["access_token"]


def auth_headers(token):

    return {
        "Authorization": f"Bearer {token}"
    }


def create_payment(client, token, amount="25.50"):

    return client.post(
        "/payments/requests",
        headers=auth_headers(token),
        json={
            "customer_name": "Cliente de prueba",
            "amount": amount,
            "concept": "Compra de prueba"
        }
    )


def process_payment(
    client,
    reference,
    card="4242424242424242",
    key="clave-idempotencia-001"
):

    return client.post(
        f"/payments/{reference}/process",
        json={
            "test_card_number": card,
            "idempotency_key": key
        }
    )


# ==================================
# PRUEBAS GENERALES
# ==================================

def test_root_and_health(client):

    assert client.get("/").status_code == 200
    assert client.get("/health").json()["status"] == "healthy"


def test_register_user(client):

    response = register_user(client)

    assert response.status_code == 201
    assert response.json()["email"] == "tienda@test.com"


def test_register_duplicate_email(client):

    register_user(client)

    response = register_user(client)

    assert response.status_code == 409


def test_login_success(client):

    register_user(client)

    response = client.post(
        "/auth/login",
        json={
            "email": "tienda@test.com",
            "password": "PayPyme123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_invalid_credentials(client):

    register_user(client)

    response = client.post(
        "/auth/login",
        json={
            "email": "tienda@test.com",
            "password": "ContraseñaIncorrecta"
        }
    )

    assert response.status_code == 401


def test_payments_require_authentication(client):

    response = client.get("/payments")

    assert response.status_code == 401


# ==================================
# PRUEBAS DE PAGOS
# ==================================

def test_create_payment(client):

    register_user(client)
    token = login_user(client)

    response = create_payment(client, token)

    assert response.status_code == 201
    assert response.json()["status"] == "pendiente"
    assert response.json()["amount"] == "25.50"


def test_process_approved_payment(client):

    register_user(client)
    token = login_user(client)

    payment = create_payment(client, token).json()

    response = process_payment(
        client,
        payment["reference"]
    )

    assert response.status_code == 200
    assert response.json()["status"] == "aprobada"
    assert response.json()["payment_method_masked"].endswith("4242")


def test_process_rejected_payment(client):

    register_user(client)
    token = login_user(client)

    payment = create_payment(client, token).json()

    response = process_payment(
        client,
        payment["reference"],
        card="4000000000000002",
        key="clave-idempotencia-002"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "rechazada"
    assert response.json()["payment_method_masked"].endswith("0002")


def test_payment_already_processed(client):

    register_user(client)
    token = login_user(client)

    payment = create_payment(client, token).json()
    reference = payment["reference"]

    process_payment(
        client,
        reference,
        key="clave-idempotencia-003"
    )

    response = process_payment(
        client,
        reference,
        key="clave-idempotencia-004"
    )

    assert response.status_code == 409


def test_payment_idempotency(client):

    register_user(client)
    token = login_user(client)

    payment = create_payment(client, token).json()
    reference = payment["reference"]

    first_response = process_payment(
        client,
        reference,
        key="clave-idempotencia-005"
    )

    retry_response = process_payment(
        client,
        reference,
        card="4000000000000002",
        key="clave-idempotencia-005"
    )

    assert first_response.status_code == 200
    assert retry_response.status_code == 200

    assert (
        retry_response.json()["status"]
        == first_response.json()["status"]
    )


def test_payment_not_found(client):

    response = process_payment(
        client,
        "PP-REFERENCIA-INEXISTENTE"
    )

    assert response.status_code == 404


# ==================================
# VALIDACIONES MONETARIAS
# ==================================

@pytest.mark.parametrize(
    "amount",
    [
        "0",
        "-10.00",
        "10.999",
        "NaN",
        "Infinity"
    ]
)
def test_invalid_payment_amount(client, amount):

    register_user(client)
    token = login_user(client)

    response = create_payment(
        client,
        token,
        amount=amount
    )

    assert response.status_code == 422


# ==================================
# AISLAMIENTO ENTRE COMERCIOS
# ==================================

def test_merchant_only_sees_own_payments(client):

    register_user(client, "tienda1@test.com")
    token1 = login_user(client, "tienda1@test.com")

    register_user(client, "tienda2@test.com")
    token2 = login_user(client, "tienda2@test.com")

    create_payment(client, token1)

    response = client.get(
        "/payments",
        headers=auth_headers(token2)
    )

    assert response.status_code == 200
    assert response.json() == []


def test_merchant_summary_is_independent(client):

    register_user(client, "tienda1@test.com")
    token1 = login_user(client, "tienda1@test.com")

    register_user(client, "tienda2@test.com")
    token2 = login_user(client, "tienda2@test.com")

    payment = create_payment(client, token1).json()

    process_payment(
        client,
        payment["reference"],
        key="clave-idempotencia-006"
    )

    response = client.get(
        "/payments/summary",
        headers=auth_headers(token2)
    )

    assert response.status_code == 200
    assert response.json()["total_approved"] == "0.00"
    assert response.json()["total_alerts"] == 0


# ==================================
# RESUMEN FINANCIERO
# ==================================

def test_payment_summary(client):

    register_user(client)
    token = login_user(client)

    approved = create_payment(
        client, token, "25.50"
    ).json()

    rejected = create_payment(
        client, token, "75.00"
    ).json()

    process_payment(
        client,
        approved["reference"],
        key="clave-idempotencia-007"
    )

    process_payment(
        client,
        rejected["reference"],
        card="4000000000000002",
        key="clave-idempotencia-008"
    )

    response = client.get(
        "/payments/summary",
        headers=auth_headers(token)
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_approved"] == "25.50"
    assert data["total_rejected"] == "75.00"
    assert data["total_pending"] == "0.00"


def test_idempotency_key_cannot_be_reused(client):

    register_user(client)
    token = login_user(client)

    payment1 = create_payment(
        client, token, "20.00"
    ).json()

    payment2 = create_payment(
        client, token, "30.00"
    ).json()

    shared_key = "clave-compartida-001"

    first_response = process_payment(
        client,
        payment1["reference"],
        key=shared_key
    )

    second_response = process_payment(
        client,
        payment2["reference"],
        key=shared_key
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 409
