
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    Boolean,
    DateTime,
    ForeignKey,
    Enum
)
from sqlalchemy.orm import relationship

from app.database.database import Base

import enum


# Estados permitidos para una solicitud de pago
class PaymentStatus(str, enum.Enum):
    PENDIENTE = "pendiente"
    PROCESANDO = "procesando"
    APROBADA = "aprobada"
    RECHAZADA = "rechazada"
    CANCELADA = "cancelada"


# Modelo de comercios
class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(
        String(150),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = Column(
        String(255),
        nullable=False
    )

    business_name = Column(
        String(150),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Un comercio puede tener muchas solicitudes
    payment_requests = relationship(
        "PaymentRequest",
        back_populates="merchant"
    )


# Modelo de solicitudes de pago
class PaymentRequest(Base):

    __tablename__ = "payment_requests"

    id = Column(Integer, primary_key=True, index=True)

    reference = Column(
        String(30),
        unique=True,
        nullable=False,
        index=True
    )

    merchant_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    customer_name = Column(
        String(150),
        nullable=False
    )

    # Numeric evita almacenar dinero como float
    amount = Column(
        Numeric(12, 2, asdecimal=True),
        nullable=False
    )

    concept = Column(
        String(255),
        nullable=False
    )

    payment_link = Column(
        String(255),
        unique=True,
        nullable=False
    )

    status = Column(
        Enum(PaymentStatus, name="payment_status"),
        default=PaymentStatus.PENDIENTE,
        nullable=False
    )

    payment_method_masked = Column(
        String(50),
        nullable=True
    )

    idempotency_key = Column(
        String(100),
        unique=True,
        nullable=True
    )

    is_flagged = Column(
        Boolean,
        default=False,
        nullable=False
    )

    alert_reason = Column(
        String(500),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relación con el comercio propietario
    merchant = relationship(
        "User",
        back_populates="payment_requests"
    )
