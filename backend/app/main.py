from fastapi import FastAPI

from app.core.errors import register_error_handlers
from app.routes import auth, conversions, rates, users
from app.schemas.error import ErrorResponse

app = FastAPI(
    title="API de Cotações",
    description="Salva conversões de moedas com a cotação do momento.",
    version="0.1.0",
    responses={
        422: {"model": ErrorResponse, "description": "Dados inválidos"},
        500: {"model": ErrorResponse, "description": "Erro interno"},
    },
)

register_error_handlers(app)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(rates.router)
app.include_router(conversions.router)
