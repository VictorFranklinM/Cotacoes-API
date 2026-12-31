from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.types import BrasiliaDatetime


class Rate(BaseModel):
    pair: str = Field(examples=["USD-BRL"])
    name: str = Field(examples=["Dólar Americano/Real Brasileiro"])
    buy: Decimal = Field(description="Preço de compra (bid)", examples=["5.4321"])
    sell: Decimal = Field(description="Preço de venda (ask)", examples=["5.4351"])
    variation_percent: Decimal = Field(examples=["0.25"])
    quoted_at: BrasiliaDatetime = Field(description="Momento da cotação (horário de Brasília)")


class RateResponse(Rate):
    cached: bool = Field(description="Indica se a resposta veio do cache")
