import httpx


class PairNotFound(Exception):
    pass


class ExternalAPIError(Exception):
    pass


class AwesomeAPIClient:
    def __init__(self, base_url: str, timeout_seconds: float = 5.0):
        self.base_url = base_url
        self.timeout_seconds = timeout_seconds

    def get_last_quote(self, pair: str) -> dict:
        """Busca a última cotação de um par no formato USD-BRL."""
        try:
            response = httpx.get(f"{self.base_url}/json/last/{pair}", timeout=self.timeout_seconds)
            if response.status_code == 404:
                raise PairNotFound(pair)
            response.raise_for_status()
            return response.json()[pair.replace("-", "")]
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            raise ExternalAPIError(f"Falha ao consultar {pair}: {exc!r}") from exc
