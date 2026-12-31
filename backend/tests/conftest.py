"""Configuração dos testes: não precisam de banco, Redis nem internet."""

import os
from datetime import UTC, datetime
from decimal import Decimal

# Precisa vir antes de importar a aplicação
os.environ.update(
    POSTGRES_USER="teste",
    POSTGRES_PASSWORD="teste",
    POSTGRES_DB="teste",
    JWT_SECRET="segredo-exclusivo-para-testes-com-32-caracteres",
    JWT_EXPIRE_MINUTES="60",
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.schemas.rate import RateResponse  # noqa: E402


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def usd_brl():
    return RateResponse(
        pair="USD-BRL",
        name="Dólar Americano/Real Brasileiro",
        buy=Decimal("5.7164"),
        sell=Decimal("5.7194"),
        variation_percent=Decimal("0.10"),
        quoted_at=datetime(2026, 12, 30, 21, 0, tzinfo=UTC),
        cached=False,
    )
