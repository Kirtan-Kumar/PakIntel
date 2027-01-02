from datetime import datetime, timedelta, timezone

import jwt

from app.core.security_config import security_settings
from app.services.jwt_service import (
    create_access_token,
    create_refresh_token,
    decode_token,
)


def test_access_token_creation():
    token = create_access_token("user-1")

    payload = decode_token(token)

    assert payload is not None
    assert payload["sub"] == "user-1"
    assert payload["type"] == "access"


def test_refresh_token_creation():
    token = create_refresh_token("user-1")

    payload = decode_token(token)

    assert payload is not None
    assert payload["sub"] == "user-1"
    assert payload["type"] == "refresh"
    assert "jti" in payload


def test_refresh_tokens_are_unique():
    token_one = create_refresh_token("user-1")
    token_two = create_refresh_token("user-1")

    assert token_one != token_two


def test_invalid_token_rejected():
    assert decode_token("invalid.token.value") is None


def test_expired_token_rejected():
    now = datetime.now(timezone.utc)

    expired_token = jwt.encode(
        {
            "sub": "user-1",
            "type": "access",
            "iat": now - timedelta(minutes=20),
            "exp": now - timedelta(minutes=10),
        },
        security_settings.JWT_SECRET_KEY,
        algorithm=security_settings.JWT_ALGORITHM,
    )

    assert decode_token(expired_token) is None


def test_token_signed_with_wrong_secret_rejected():
    token = jwt.encode(
        {
            "sub": "user-1",
            "type": "access",
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
        },
        "wrong-secret-key-that-is-at-least-32-bytes-long",
        algorithm=security_settings.JWT_ALGORITHM,
    )

    assert decode_token(token) is None