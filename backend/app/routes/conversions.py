import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from app.clients.awesomeapi import ExternalAPIError, PairNotFound
from app.repositories.conversion_repository import ConversionRepository
from app.routes.dependencies import CurrentUser, DbSession
from app.routes.rates import get_rate_service
from app.schemas.conversion import ConversionPage, ConversionRequest, ConversionResponse
from app.schemas.error import ErrorResponse
from app.services.conversion_service import ConversionService
from app.services.rate_service import RateService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/conversions",
    tags=["Conversões"],
    responses={401: {"model": ErrorResponse, "description": "Token ausente ou inválido"}},
)


def get_conversion_service(
    db: DbSession, rates: Annotated[RateService, Depends(get_rate_service)]
) -> ConversionService:
    return ConversionService(ConversionRepository(db), rates)


Service = Annotated[ConversionService, Depends(get_conversion_service)]


@router.post(
    "",
    status_code=201,
    response_model=ConversionResponse,
    summary="Converte um valor com a cotação atual e salva",
    responses={404: {"model": ErrorResponse, "description": "Par de moedas não encontrado"}},
)
def create_conversion(data: ConversionRequest, user: CurrentUser, service: Service):
    try:
        return service.create(user.id, data)
    except PairNotFound:
        raise HTTPException(404, "Par de moedas não encontrado") from None
    except ExternalAPIError:
        logger.exception("Erro na AwesomeAPI")
        raise HTTPException(500, "Não foi possível consultar a API de cotações") from None


@router.get("", response_model=ConversionPage, summary="Lista as suas conversões")
def list_conversions(
    user: CurrentUser,
    service: Service,
    page: Annotated[int, Query(ge=1, le=1_000_000)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return service.list_page(user.id, page, limit)
