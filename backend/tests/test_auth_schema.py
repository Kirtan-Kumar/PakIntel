import pytest
from pydantic import ValidationError

from app.schemas.auth import UserRegister


def test_valid_registration():
    user = UserRegister(
        full_name="Test User",
        email="test@example.com",
        password="StrongPassword@2027",
    )

    assert user.full_name == "Test User"
    assert user.email == "test@example.com"


def test_short_password_rejected():
    with pytest.raises(ValidationError):
        UserRegister(
            full_name="Test User",
            email="test@example.com",
            password="short",
        )


def test_invalid_email_rejected():
    with pytest.raises(ValidationError):
        UserRegister(
            full_name="Test User",
            email="invalid-email",
            password="StrongPassword@2027",
        )


def test_short_name_rejected():
    with pytest.raises(ValidationError):
        UserRegister(
            full_name="A",
            email="test@example.com",
            password="StrongPassword@2027",
        )


def test_long_password_rejected():
    with pytest.raises(ValidationError):
        UserRegister(
            full_name="Test User",
            email="test@example.com",
            password="A" * 129,
        )