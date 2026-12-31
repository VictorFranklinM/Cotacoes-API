from fastapi import FastAPI

from app.core.errors import register_error_handlers
from app.routes import auth, conversions, rates, users
from app.schemas.error import ErrorResponse

DESCRIPTION = """
Converte valores entre moedas com a cotação do momento, obtida na
[AwesomeAPI](https://docs.awesomeapi.com.br/api-de-moedas), e salva o resultado por usuário.

### Como testar
1. Crie um usuário em `POST /auth/register`.
2. Faça login em `POST /auth/login` e copie o `access_token`.
3. Clique em **Authorize**, cole o token e use as demais rotas.

Erros têm o formato `{"error": "mensagem"}`. Horários estão no fuso de Brasília.
"""

TAGS = [
    {"name": "Autenticação", "description": "Cadastro e login. Não exigem token."},
    {"name": "Cotações", "description": "Consulta à AwesomeAPI, com cache no Redis."},
    {"name": "Conversões", "description": "Conversões salvas do usuário autenticado."},
    {"name": "Usuários", "description": "Dados do usuário autenticado."},
]

app = FastAPI(
    title="API de Cotações",
    description=DESCRIPTION,
    openapi_tags=TAGS,
    version="1.0.0",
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
