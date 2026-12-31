import logging
from functools import lru_cache

from redis import Redis, RedisError

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class Cache:
    """Cache no Redis. Se o Redis falhar, a API continua funcionando sem cache."""

    def __init__(self, client: Redis):
        self.client = client

    def get(self, key: str) -> str | None:
        try:
            return self.client.get(key)
        except RedisError:
            logger.warning("Redis indisponível para leitura", exc_info=True)
            return None

    def set(self, key: str, value: str, ttl_seconds: int) -> None:
        try:
            self.client.set(key, value, ex=ttl_seconds)
        except RedisError:
            logger.warning("Redis indisponível para escrita", exc_info=True)


@lru_cache
def get_cache() -> Cache:
    settings = get_settings()
    return Cache(
        Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
    )
