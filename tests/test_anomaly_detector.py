
import pytest

from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.database import Base
from app.models.models import User, PaymentRequest, PaymentStatus
from app.services.anomaly_detector import detect_anomalies


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    session = TestingSession()

    user = User(
        email="prueba@paypyme.com",
        password_hash="hash_prueba",
        business_name="Comercio de prueba"
    )

    session.add(user)
    session.commit()

    yield session, user

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def create_payment(
    db,
    user,
    reference,
    customer,
    amount,
    status,
    created_at
):
    payment = PaymentRequest(
        reference=reference,
        merchant_id=user.id,
        customer_name=customer,
        amount=Decimal(amount),
        concept="Compra de prueba",
        payment_link=f"http://paypyme.sim/pago/{reference}",
        status=status,
        created_at=created_at
    )

    db.add(payment)
    db.flush()

    return payment


def test_unusual_amount(db):
    session, user = db

    now = datetime(2026, 12, 13, 15, 0, tzinfo=ZoneInfo("America/Panama"))

    create_payment(
        session, user, "HIST-001", "Cliente A",
        "10.00", PaymentStatus.APROBADA, now - timedelta(days=1)
    )

    payment = create_payment(
        session, user, "TEST-001", "Cliente B",
        "40.00", PaymentStatus.APROBADA, now
    )

    alerts = detect_anomalies(session, payment, now)

    assert any("importe" in alert.lower() for alert in alerts)


def test_repeated_requests(db):
    session, user = db

    now = datetime(2026, 12, 13, 15, 0, tzinfo=ZoneInfo("America/Panama"))

    for i in range(2):
        create_payment(
            session, user, f"HIST-{i}", "Cliente Repetido",
            "10.00", PaymentStatus.PENDIENTE,
            now - timedelta(minutes=3)
        )

    payment = create_payment(
        session, user, "TEST-002", "Cliente Repetido",
        "10.00", PaymentStatus.APROBADA, now
    )

    alerts = detect_anomalies(session, payment, now)

    assert any("varias solicitudes" in alert.lower() for alert in alerts)


def test_unusual_schedule(db):
    session, user = db

    now = datetime(2026, 12, 13, 2, 30, tzinfo=ZoneInfo("America/Panama"))

    payment = create_payment(
        session, user, "TEST-003", "Cliente Madrugada",
        "10.00", PaymentStatus.APROBADA, now
    )

    alerts = detect_anomalies(session, payment, now)

    assert any("horario inusual" in alert.lower() for alert in alerts)


def test_consecutive_rejections(db):
    session, user = db

    now = datetime(2026, 12, 13, 15, 0, tzinfo=ZoneInfo("America/Panama"))

    for i in range(3):
        create_payment(
            session, user, f"REJ-{i}", "Cliente Riesgoso",
            "10.00", PaymentStatus.RECHAZADA,
            now - timedelta(minutes=i + 1)
        )

    payment = create_payment(
        session, user, "TEST-004", "Cliente Riesgoso",
        "10.00", PaymentStatus.APROBADA, now
    )

    alerts = detect_anomalies(session, payment, now)

    assert any("rechazados consecutivos" in alert.lower() for alert in alerts)


def test_no_anomalies(db):
    session, user = db

    now = datetime(2026, 12, 13, 15, 0, tzinfo=ZoneInfo("America/Panama"))

    payment = create_payment(
        session, user, "TEST-005", "Cliente Normal",
        "10.00", PaymentStatus.APROBADA, now
    )

    alerts = detect_anomalies(session, payment, now)

    assert alerts == []
