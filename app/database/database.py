
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings


# Motor de conexión a PostgreSQL
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True
)


# Administrador de sesiones
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Clase base para los modelos
Base = declarative_base()


# Dependencia para obtener sesiones de base de datos
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
