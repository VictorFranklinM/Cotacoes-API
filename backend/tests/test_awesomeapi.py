from unittest.mock import patch

import httpx
import pytest

from app.clients.awesomeapi import AwesomeAPIClient, ExternalAPIError, PairNotFound


def response(status_code, json):
    return httpx.Response(status_code, json=json, request=httpx.Request("GET", "http://teste"))


def get_quote():
    return AwesomeAPIClient("http://teste").get_last_quote("USD-BRL")


@patch("app.clients.awesomeapi.httpx.get")
def test_returns_the_quote(get):
    get.return_value = response(200, {"USDBRL": {"bid": "5.7"}})

    assert get_quote() == {"bid": "5.7"}


@patch("app.clients.awesomeapi.httpx.get")
def test_unknown_pair(get):
    get.return_value = response(404, {})

    with pytest.raises(PairNotFound):
        get_quote()


@pytest.mark.parametrize("status_code", [429, 500])
@patch("app.clients.awesomeapi.httpx.get")
def test_external_failure(get, status_code):
    get.return_value = response(status_code, {})

    with pytest.raises(ExternalAPIError):
        get_quote()


@patch("app.clients.awesomeapi.httpx.get", side_effect=httpx.ConnectTimeout("tempo esgotado"))
def test_timeout(get):
    with pytest.raises(ExternalAPIError):
        get_quote()
