import pytest

from app.services.security import (
    hash_password,
    verify_password,
    password_needs_rehash,
)


def test_password_is_hashed():
    password = "PakIntel@Secure2027"

    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")


def test_password_verification_success():
    password = "PakIntel@Secure2027"

    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_password_verification_failure():
    hashed = hash_password("CorrectPassword@123")

    assert verify_password("WrongPassword@123", hashed) is False


def test_different_hashes_for_same_password():
    password = "PakIntel@Secure2027"

    hash_one = hash_password(password)
    hash_two = hash_password(password)

    assert hash_one != hash_two
    assert verify_password(password, hash_one)
    assert verify_password(password, hash_two)


def test_empty_password_rejected():
    with pytest.raises(ValueError):
        hash_password("")


def test_invalid_hash_rejected():
    assert verify_password("password", "invalid-hash") is False


def test_password_needs_rehash():
    hashed = hash_password("PakIntel@Secure2027")

    assert password_needs_rehash(hashed) is False