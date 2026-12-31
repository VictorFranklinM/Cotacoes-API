from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from app.core.security import hash_password
from app.repositories.user_repository import UserRepository
from app.schemas.conversion import ConversionRequest
from app.services.auth_service import AuthService, EmailAlreadyRegistered, InvalidCredentials
from app.services.conversion_service import ConversionService
from app.services.rate_service import RateService

API_DATA = {
    "name": "Dólar/Real",
    "bid": "5.7164",
    "ask": "5.7194",
    "pctChange": "0.10",
    "timestamp": "1798664402",
}


# Os mocks fazem o papel do Moq: MagicMock(spec=...) imita a classe
def test_register_rejects_existing_email():
    users = MagicMock(spec=UserRepository)
    users.get_by_email.return_value = object()

    with pytest.raises(EmailAlreadyRegistered):
        AuthService(users).register("ana@example.com", "senha-segura-123")

    users.create.assert_not_called()


def test_login_rejects_wrong_password():
    users = MagicMock(spec=UserRepository)
    users.get_by_email.return_value = MagicMock(id=1, password_hash=hash_password("certa-123"))

    with pytest.raises(InvalidCredentials):
        AuthService(users).login("ana@example.com", "errada-123")


def test_rate_is_fetched_once_and_then_read_from_cache():
    client, cache = MagicMock(), MagicMock()
    client.get_last_quote.return_value = API_DATA
    cache.get.return_value = None
    service = RateService(client, cache, ttl_seconds=60)

    first = service.get_rate("usd-brl")
    key, saved, ttl = cache.set.call_args.args
    cache.get.return_value = saved
    second = service.get_rate("USD-BRL")

    assert (key, ttl) == ("rate:USD-BRL", 60)
    assert (first.cached, second.cached) == (False, True)
    client.get_last_quote.assert_called_once_with("USD-BRL")


@pytest.mark.parametrize(
    ("amount", "rate", "expected"),
    [("10.99", "5.7164", "62.82"), ("1.00", "1.005", "1.01")],
)
def test_conversion_result_has_two_decimal_places(usd_brl, amount, rate, expected):
    repository, rates = MagicMock(), MagicMock()
    rates.get_rate.return_value = usd_brl.model_copy(update={"buy": Decimal(rate)})
    data = ConversionRequest(from_currency="usd", to_currency="brl", amount=amount)

    ConversionService(repository, rates).create(user_id=1, data=data)

    saved = repository.create.call_args.args[0]
    assert saved.result == Decimal(expected)
    assert saved.user_id == 1


def test_pagination_calculates_offset_and_total_pages():
    repository = MagicMock()
    repository.count_by_user.return_value = 21
    repository.list_by_user.return_value = []

    page = ConversionService(repository, MagicMock()).list_page(user_id=1, page=3, limit=10)

    repository.list_by_user.assert_called_once_with(1, offset=20, limit=10)
    assert page.total_pages == 3
