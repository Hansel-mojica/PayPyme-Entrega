from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database.database import Base, engine

# Importar modelos para registrar sus tablas
from app.models import models

# Importar routers
from app.routers import auth, payments


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Pasarela de pagos simulada para "
        "pequeños emprendimientos."
    ),
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Crear tablas si todavía no existen
Base.metadata.create_all(bind=engine)


# Registrar endpoints
app.include_router(auth.router)
app.include_router(payments.router)


@app.get("/")
def root():

    return {
        "application": "PayPyme",
        "message": "API funcionando correctamente",
        "environment": settings.APP_ENV
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }
