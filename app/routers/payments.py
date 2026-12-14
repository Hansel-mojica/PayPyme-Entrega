
import uuid

from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.database import get_db
from app.core.dependencies import get_current_user

from app.models.models import (
    User,
    PaymentRequest,
    PaymentStatus
)

from app.schemas.schemas import (
    PaymentRequestCreate,
    PaymentRequestResponse,
    PaymentProcess,
    PaymentSummary
)

from app.services.anomaly_detector import detect_anomalies

from app.schemas.schemas import (
    PaymentRequestCreate,
    PaymentRequestResponse,
    PaymentProcess,
    PaymentSummary,
    PaymentPublicResponse
)

router = APIRouter(
    prefix="/payments",
    tags=["Pagos"]
)


# ==================================
# CREAR SOLICITUD DE PAGO
# ==================================

@router.post(
    "/requests",
    response_model=PaymentRequestResponse,
    status_code=201
)
def create_payment_request(
    data: PaymentRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    reference = f"PP-{uuid.uuid4().hex[:12].upper()}"

    payment = PaymentRequest(
        reference=reference,
        merchant_id=current_user.id,
        customer_name=data.customer_name,
        amount=data.amount,
        concept=data.concept,
        payment_link=f"http://localhost:5173/pago/{reference}",
        status=PaymentStatus.PENDIENTE
    )

    try:
        db.add(payment)
        db.commit()
        db.refresh(payment)

        return payment

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="No se pudo crear la solicitud."
        )


# ==================================
# PROCESAR PAGO SIMULADO
# ==================================

@router.post(
    "/{reference}/process",
    response_model=PaymentRequestResponse
)
def process_payment(
    reference: str,
    data: PaymentProcess,
    db: Session = Depends(get_db)
):

    payment = db.query(PaymentRequest).filter(
        PaymentRequest.reference == reference
    ).with_for_update().first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Solicitud de pago no encontrada."
        )

    # Reintento de una operación ya procesada
    if payment.idempotency_key == data.idempotency_key:
        return payment
        
    # Evitar reutilizar una clave en otro pago
    existing_key = db.query(PaymentRequest).filter(
        PaymentRequest.idempotency_key == data.idempotency_key,
        PaymentRequest.id != payment.id
    ).first()

    if existing_key:
        raise HTTPException(
            status_code=409,
            detail="La clave de idempotencia ya fue utilizada."
        )
    if payment.status != PaymentStatus.PENDIENTE:
        raise HTTPException(
            status_code=409,
            detail="Esta solicitud ya fue procesada."
        )

    try:
        payment.status = PaymentStatus.PROCESANDO
        db.flush()

        # Simulación de procesamiento
        if data.test_card_number == "4242424242424242":

            payment.status = PaymentStatus.APROBADA

        else:

            payment.status = PaymentStatus.RECHAZADA

        # Nunca almacenamos el número completo
        payment.payment_method_masked = "Tarjeta de prueba **** 4242" \
            if payment.status == PaymentStatus.APROBADA \
            else "Tarjeta de prueba **** 0002"

        payment.idempotency_key = data.idempotency_key

        # Analizar posibles anomalías
        alerts = detect_anomalies(db, payment)

        if alerts:
            payment.is_flagged = True
            payment.alert_reason = " ".join(alerts)

        db.commit()
        db.refresh(payment)

        return payment

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al procesar el pago."
        )


# ==================================
# HISTORIAL DE PAGOS
# ==================================

@router.get(
    "",
    response_model=list[PaymentRequestResponse]
)
def list_payments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return db.query(PaymentRequest).filter(
        PaymentRequest.merchant_id == current_user.id
    ).order_by(
        PaymentRequest.created_at.desc()
    ).all()


# ==================================
# RESUMEN FINANCIERO
# ==================================

@router.get(
    "/summary",
    response_model=PaymentSummary
)
def payment_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    payments = db.query(PaymentRequest).filter(
        PaymentRequest.merchant_id == current_user.id
    ).all()

    approved = sum(
        (p.amount for p in payments
         if p.status == PaymentStatus.APROBADA),
        Decimal("0.00")
    )

    pending = sum(
        (p.amount for p in payments
         if p.status == PaymentStatus.PENDIENTE),
        Decimal("0.00")
    )

    rejected = sum(
        (p.amount for p in payments
         if p.status == PaymentStatus.RECHAZADA),
        Decimal("0.00")
    )

    alerts = sum(
        1 for p in payments if p.is_flagged
    )

    return PaymentSummary(
        total_approved=approved,
        total_pending=pending,
        total_rejected=rejected,
        total_alerts=alerts
    )

@router.get(
    "/public/{reference}",
    response_model=PaymentPublicResponse
)
def get_public_payment(
    reference: str,
    db: Session = Depends(get_db)
):

    payment = db.query(PaymentRequest).filter(
        PaymentRequest.reference == reference
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Solicitud de pago no encontrada."
        )

    return payment