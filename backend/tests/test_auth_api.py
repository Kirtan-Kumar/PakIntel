
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.api.deps import get_db
from app.core.database import Base
from app.models.user import User


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# ==========================================
# REGISTRATION TESTS
# ==========================================

def test_successful_registration(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": "test@example.com",
            "password": "StrongPassword@2027!",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == "test@example.com"
    assert data["role"] == "investigator"
    assert data["is_active"] is True
    assert "password" not in data
    assert "hashed_password" not in data


def test_duplicate_email_rejected(client):
    payload = {
        "full_name": "Test User",
        "email": "duplicate@example.com",
        "password": "StrongPassword@2027!",
    }

    first_response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    second_response = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_weak_password_rejected(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": "weak@example.com",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_role_injection_blocked(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Role Test",
            "email": "role@example.com",
            "password": "StrongPassword@2027!",
            "role": "super_admin",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "investigator"


# ==========================================
# LOGIN TESTS
# ==========================================

def test_successful_login(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Login Test User",
            "email": "login@example.com",
            "password": "StrongPassword@2027!",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "login@example.com",
            "password": "StrongPassword@2027!",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Login Test User",
            "email": "wrongpass@example.com",
            "password": "StrongPassword@2027!",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "wrongpass@example.com",
            "password": "WrongPassword@2027!",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["message"] == (
        "Incorrect email or password."
    )


def test_login_unknown_email(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "StrongPassword@2027!",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["message"] == (
        "Incorrect email or password."
    )


def test_login_inactive_account(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Inactive User",
            "email": "inactive@example.com",
            "password": "StrongPassword@2027!",
        },
    )

    # Deactivate the registered user
    override = app.dependency_overrides[get_db]
    db_generator = override()
    db = next(db_generator)

    try:
        user = db.scalar(
            select(User).where(
                User.email == "inactive@example.com"
            )
        )

        user.is_active = False
        db.commit()

    finally:
        db_generator.close()

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "inactive@example.com",
            "password": "StrongPassword@2027!",
        },
    )

    assert response.status_code == 403
    assert response.json()["error"]["message"] == (
        "Account is inactive."
    )
