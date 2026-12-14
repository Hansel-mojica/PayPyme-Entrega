
from datetime import datetime, timedelta, timezone

from jose import jwt
from passlib.context import CryptContext

from app.core.config import settings


# Algoritmo para proteger contraseñas
password_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

# Configuración JWT
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def hash_password(password: str) -> str:
    """Genera el hash de una contraseña."""
    return password_context.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    """Comprueba una contraseña."""
    return password_context.verify(
        plain_password,
        hashed_password
    )


def create_access_token(user_id: int) -> str:
    """Genera un token JWT para el comercio."""

    expiration = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expiration
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=ALGORITHM
    )
