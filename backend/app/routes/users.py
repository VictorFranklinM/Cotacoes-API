from fastapi import APIRouter

from app.routes.dependencies import CurrentUser
from app.schemas.auth import UserResponse
from app.schemas.error import ErrorResponse

router = APIRouter(prefix="/users", tags=["Usuários"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Dados do usuário autenticado",
    responses={401: {"model": ErrorResponse, "description": "Token ausente ou inválido"}},
)
def me(user: CurrentUser):
    return user
