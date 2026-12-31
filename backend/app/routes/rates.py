import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path

from app.clients.awesomeapi import AwesomeAPIClient, ExternalAPIError, PairNotFound
from app.core.cache import Cache, get_cache
from app.core.config import get_settings
from app.routes.dependencies import get_current_user
from app.schemas.error import ErrorResponse
from app.schemas.rate import RateResponse
from app.services.rate_service import RateService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/rates",
    tags=["Cotações"],
    dependencies=[Depends(get_current_user)],  # todas as rotas daqui exigem token
)


def get_rate_service(cache: Annotated[Cache, Depends(get_cache)]) -> RateService:
    settings = get_settings()
    client = AwesomeAPIClient(settings.awesomeapi_url)
    return RateService(client, cache, settings.rate_cache_ttl_seconds)


Pair = Annotated[
    str,
    Path(
        pattern=r"^[A-Za-z]{3,5}-[A-Za-z]{3,5}$", description="Par de moedas", examples=["USD-BRL"]
    ),
]


@router.get(
    "/{pair}",
    response_model=RateResponse,
    summary="Cotação atual de um par de moedas",
    responses={
        401: {"model": ErrorResponse, "description": "Token ausente ou inválido"},
        404: {"model": ErrorResponse, "description": "Par de moedas não encontrado"},
    },
)
def get_rate(pair: Pair, service: Annotated[RateService, Depends(get_rate_service)]):
    try:
        return service.get_rate(pair)
    except PairNotFound:
        raise HTTPException(404, "Par de moedas não encontrado") from None
    except ExternalAPIError:
        logger.exception("Erro na AwesomeAPI")
        raise HTTPException(500, "Não foi possível consultar a API de cotações") from None
