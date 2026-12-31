from datetime import datetime
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import AfterValidator

BRASILIA = ZoneInfo("America/Sao_Paulo")

# O banco guarda o instante com fuso; a conversão para Brasília acontece na resposta
BrasiliaDatetime = Annotated[datetime, AfterValidator(lambda value: value.astimezone(BRASILIA))]
