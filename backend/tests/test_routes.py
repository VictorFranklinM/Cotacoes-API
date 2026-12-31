from unittest.mock import MagicMock

import pytest

from app.clients.awesomeapi import ExternalAPIError, PairNotFound
from app.main import app
from app.routes.dependencies import get_current_user
from app.routes.rates import get_rate_service
from app.schemas.rate import RateResponse


@pytest.fixture
def rates():
    """Simula um usuário logado e troca o serviço de cotações por um mock."""
    service = MagicMock()
    app.dependency_overrides[get_current_user] = lambda: MagicMock(id=1)
    app.dependency_overrides[get_rate_service] = lambda: service
    return service


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/rates/USD-BRL"),
        ("GET", "/conversions"),
        ("POST", "/conversions"),
        ("GET", "/users/me"),
    ],
)
def test_protected_routes_require_token(client, method, path):
    response = client.request(method, path)

    assert response.status_code == 401
    assert "error" in response.json()


def test_returns_rate(client, rates, usd_brl):
    rates.get_rate.return_value = usd_brl

    response = client.get("/rates/USD-BRL")

    assert response.status_code == 200
    assert response.json()["buy"] == "5.7164"


@pytest.mark.parametrize(
    ("error", "status_code"),
    [(PairNotFound(), 404), (ExternalAPIError(), 500)],
)
def test_external_errors_become_http_errors(client, rates, error, status_code):
    rates.get_rate.side_effect = error

    response = client.get("/rates/USD-BRL")

    assert response.status_code == status_code
    assert "error" in response.json()


@pytest.mark.parametrize(
    "body",
    [
        {"email": "joão@example.com", "password": "senha-segura-123"},
        {"email": "ana@example.com", "password": "senha-com-ç-123"},
        {"email": "ana@example.com", "password": "curta"},
        {"email": "ana@example.com", "password": "a" * 73},
    ],
)
def test_register_validation(client, body):
    response = client.post("/auth/register", json=body)

    assert response.status_code == 422
    assert "error" in response.json()


@pytest.mark.parametrize("amount", [0, -1, "10.999"])
def test_conversion_rejects_invalid_amount(client, rates, amount):
    body = {"from_currency": "USD", "to_currency": "BRL", "amount": amount}

    response = client.post("/conversions", json=body)

    assert response.status_code == 422


def test_datetimes_are_returned_in_brasilia_time(client, rates, usd_brl):
    rates.get_rate.return_value = RateResponse(**usd_brl.model_dump())

    response = client.get("/rates/USD-BRL")

    # a fixture usa 21:00 UTC, que são 18:00 em Brasília
    assert response.json()["quoted_at"] == "2026-12-30T18:00:00-03:00"
