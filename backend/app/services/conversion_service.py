from decimal import ROUND_HALF_UP, Decimal
from math import ceil

from app.models import Conversion
from app.repositories.conversion_repository import ConversionRepository
from app.schemas.conversion import ConversionPage, ConversionRequest, ConversionResponse
from app.services.rate_service import RateService


class ConversionService:
    def __init__(self, conversions: ConversionRepository, rates: RateService):
        self.conversions = conversions
        self.rates = rates

    def create(self, user_id: int, data: ConversionRequest) -> Conversion:
        rate = self.rates.get_rate(f"{data.from_currency}-{data.to_currency}")
        # arredonda para 2 casas; meio centavo sobe (0.005 -> 0.01)
        result = (data.amount * rate.buy).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return self.conversions.create(
            Conversion(
                user_id=user_id,
                from_currency=data.from_currency,
                to_currency=data.to_currency,
                amount=data.amount,
                rate=rate.buy,
                result=result,
                quoted_at=rate.quoted_at,
            )
        )

    def list_page(self, user_id: int, page: int, limit: int) -> ConversionPage:
        total = self.conversions.count_by_user(user_id)
        items = self.conversions.list_by_user(user_id, offset=(page - 1) * limit, limit=limit)
        return ConversionPage(
            items=[ConversionResponse.model_validate(item) for item in items],
            page=page,
            limit=limit,
            total=total,
            total_pages=ceil(total / limit),
        )
