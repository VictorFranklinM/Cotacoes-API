from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from app.core.config import get_settings
from app.repositories.user_repository import UserRepository
from app.routes.dependencies import DbSession
from app.schemas.auth import Credentials, RegisterRequest, TokenResponse, UserResponse
from app.schemas.error import ErrorResponse
from app.services.auth_service import AuthService, EmailAlreadyRegistered, InvalidCredentials

router = APIRouter(prefix="/auth", tags=["Autenticação"])


def get_auth_service(db: DbSession) -> AuthService:
    return AuthService(UserRepository(db))


Service = Annotated[AuthService, Depends(get_auth_service)]


@router.post(
    "/register",
    status_code=201,
    response_model=UserResponse,
    summary="Cria um usuário",
    responses={409: {"model": ErrorResponse, "description": "E-mail já cadastrado"}},
)
def register(data: RegisterRequest, service: Service):
    try:
        return service.register(data.email, data.password)
    except EmailAlreadyRegistered:
        raise HTTPException(409, "E-mail já cadastrado") from None


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Devolve um token JWT",
    responses={401: {"model": ErrorResponse, "description": "E-mail ou senha incorretos"}},
)
def login(data: Credentials, service: Service):
    try:
        token = service.login(data.email, data.password)
    except InvalidCredentials:
        raise HTTPException(401, "E-mail ou senha incorretos") from None
    return TokenResponse(access_token=token, expires_in=get_settings().jwt_expire_minutes * 60)
