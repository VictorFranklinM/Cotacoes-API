from datetime import UTC, datetime, timedelta

import jwt

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_password_is_hashed_and_verified():
    password_hash = hash_password("senha-segura-123")

    assert password_hash != "senha-segura-123"
    assert verify_password("senha-segura-123", password_hash)
    assert not verify_password("outra-senha", password_hash)


def test_token_returns_the_user_id():
    assert decode_access_token(create_access_token(7)) == 7


def test_expired_token_is_rejected():
    payload = {"sub": "7", "exp": datetime.now(UTC) - timedelta(minutes=1)}
    token = jwt.encode(payload, get_settings().jwt_secret, algorithm="HS256")

    assert decode_access_token(token) is None


def test_token_signed_with_another_secret_is_rejected():
    payload = {"sub": "7", "exp": datetime.now(UTC) + timedelta(minutes=1)}
    token = jwt.encode(payload, "outro-segredo-com-mais-de-32-caracteres", algorithm="HS256")

    assert decode_access_token(token) is None
