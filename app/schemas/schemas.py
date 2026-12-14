
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Annotated, Optional

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    BeforeValidator
)

from app.models.models import PaymentStatus


# Validación estricta de montos monetarios
def validate_decimal(value):

    if isinstance(value, float):
        raise ValueError(
            "El monto debe enviarse como Decimal o cadena decimal."
        )

    try:
        amount = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Monto monetario inválido.")

    if not amount.is_finite():
        raise ValueError("El monto debe ser un número finito.")

    if amount.as_tuple().exponent < -2:
        raise ValueError(
            "El monto admite máximo dos decimales."
        )

    return amount


MoneyAmount = Annotated[
    Decimal,
    BeforeValidator(validate_decimal),
    Field(
        gt=Decimal("0"),
        max_digits=12,
        decimal_places=2
    )
]


# ==========================
# ESQUEMAS DE USUARIOS
# ==========================

class UserCreate(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )

    business_name: str = Field(
        min_length=2,
        max_length=150
    )


class UserResponse(BaseModel):

    id: int
    email: EmailStr
    business_name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==========================
# ESQUEMAS DE PAGOS
# ==========================

class PaymentRequestCreate(BaseModel):

    customer_name: str = Field(
        min_length=2,
        max_length=150
    )

    amount: MoneyAmount

    concept: str = Field(
        min_length=2,
        max_length=255
    )


class PaymentRequestResponse(BaseModel):

    id: int
    reference: str
    merchant_id: int
    customer_name: str
    amount: Decimal
    concept: str
    payment_link: str
    status: PaymentStatus
    payment_method_masked: Optional[str] = None
    is_flagged: bool
    alert_reason: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==========================
# ESQUEMAS DE PROCESAMIENTO
# ==========================


class PaymentProcess(BaseModel):

    # Tarjetas exclusivamente ficticias
    test_card_number: str = Field(
        pattern=r"^(4242424242424242|4000000000000002)$"
    )

    idempotency_key: str = Field(
        min_length=16,
        max_length=100
    )



# ==========================
# RESUMEN DE PAGOS
# ==========================

class PaymentSummary(BaseModel):

    total_approved: Decimal
    total_pending: Decimal
    total_rejected: Decimal
    total_alerts: int



# ==========================
# AUTENTICACIÓN
# ==========================

class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )


class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"


class PaymentPublicResponse(BaseModel):

    reference: str
    customer_name: str
    amount: Decimal
    concept: str
    status: PaymentStatus

    model_config = ConfigDict(from_attributes=True)