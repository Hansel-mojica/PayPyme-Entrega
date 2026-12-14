
from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.models.models import PaymentRequest, PaymentStatus


def detect_anomalies(
    db: Session,
    payment: PaymentRequest,
    current_time: datetime | None = None
) -> list[str]:

    alerts = []

    now = current_time or datetime.now(
        ZoneInfo("America/Panama")
    )

    # 1. Monto superior a tres veces el promedio histórico
    average_amount = db.query(
        # Solo pagos aprobados anteriores del comercio
        PaymentRequest.amount
    ).filter(
        PaymentRequest.merchant_id == payment.merchant_id,
        PaymentRequest.status == PaymentStatus.APROBADA,
        PaymentRequest.id != payment.id
    ).all()

    if average_amount:
        average = sum(
            (item[0] for item in average_amount),
            Decimal("0.00")
        ) / len(average_amount)

        if payment.amount > average * Decimal("3"):
            alerts.append(
                "El importe supera tres veces el promedio histórico."
            )

    # 2. Solicitudes repetitivas del mismo cliente en cinco minutos
    five_minutes_ago = now - timedelta(minutes=5)

    repeated_requests = db.query(PaymentRequest).filter(
        PaymentRequest.merchant_id == payment.merchant_id,
        PaymentRequest.customer_name == payment.customer_name,
        PaymentRequest.created_at >= five_minutes_ago,
        PaymentRequest.id != payment.id
    ).count()

    if repeated_requests >= 2:
        alerts.append(
            "El cliente ha generado varias solicitudes en cinco minutos."
        )

    # 3. Operación durante la madrugada (00:00 a 05:00)
    if now.hour < 5:
        alerts.append(
            "La operación se realizó durante un horario inusual."
        )

    # 4. Tres últimos pagos del cliente rechazados consecutivamente
    previous_payments = db.query(PaymentRequest).filter(
        PaymentRequest.merchant_id == payment.merchant_id,
        PaymentRequest.customer_name == payment.customer_name,
        PaymentRequest.id != payment.id
    ).order_by(
        PaymentRequest.created_at.desc()
    ).limit(3).all()

    if (
        len(previous_payments) == 3
        and all(
            p.status == PaymentStatus.RECHAZADA
            for p in previous_payments
        )
    ):
        alerts.append(
            "El cliente acumula tres pagos rechazados consecutivos."
        )

    return alerts
