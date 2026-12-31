from datetime import UTC, datetime

from app.clients.awesomeapi import AwesomeAPIClient, ExternalAPIError
from app.core.cache import Cache
from app.schemas.rate import Rate, RateResponse


class RateService:
    def __init__(self, client: AwesomeAPIClient, cache: Cache, ttl_seconds: int):
        self.client = client
        self.cache = cache
        self.ttl_seconds = ttl_seconds

    def get_rate(self, pair: str) -> RateResponse:
        pair = pair.upper()
        key = f"rate:{pair}"

        saved = self.cache.get(key)
        if saved:
            return RateResponse(**Rate.model_validate_json(saved).model_dump(), cached=True)

        rate = self._to_rate(pair, self.client.get_last_quote(pair))
        self.cache.set(key, rate.model_dump_json(), self.ttl_seconds)
        return RateResponse(**rate.model_dump(), cached=False)

    @staticmethod
    def _to_rate(pair: str, data: dict) -> Rate:
        """Converte o JSON da AwesomeAPI para o formato usado."""
        try:
            return Rate(
                pair=pair,
                name=data["name"],
                buy=data["bid"],
                sell=data["ask"],
                variation_percent=data["pctChange"],
                quoted_at=datetime.fromtimestamp(int(data["timestamp"]), UTC),
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ExternalAPIError(f"Resposta inesperada para {pair}: {exc!r}") from exc
