from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_serializer,
    field_validator,
    model_validator,
)

from app.schemas.types import BrasiliaDatetime

CURRENCY_PATTERN = r"^[A-Za-z]{3,5}$"


class ConversionRequest(BaseModel):
    from_currency: str = Field(pattern=CURRENCY_PATTERN, examples=["USD"])
    to_currency: str = Field(pattern=CURRENCY_PATTERN, examples=["BRL"])
    amount: Decimal = Field(
        gt=0, le=Decimal("1000000000000"), decimal_places=2, examples=["100.00"]
    )

    @field_validator("from_currency", "to_currency")
    @classmethod
    def uppercase(cls, value: str) -> str:
        return value.upper()

    @model_validator(mode="after")
    def different_currencies(self):
        if self.from_currency == self.to_currency:
            raise ValueError("As moedas de origem e destino devem ser diferentes")
        return self


class ConversionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    from_currency: str
    to_currency: str
    amount: Decimal = Field(description="Valor na moeda de origem")
    rate: Decimal = Field(description="Preço de compra usado no cálculo")
    result: Decimal = Field(description="Valor na moeda de destino")
    quoted_at: BrasiliaDatetime = Field(description="Horário da cotação (Brasília)")
    created_at: BrasiliaDatetime = Field(description="Quando foi salva (Brasília)")

    @field_serializer("rate")
    def trim_zeros(self, value: Decimal) -> str:
        return format(value.normalize(), "f")  # 5.716400000000 -> 5.7164


class ConversionPage(BaseModel):
    items: list[ConversionResponse]
    page: int
    limit: int
    total: int
    total_pages: int
