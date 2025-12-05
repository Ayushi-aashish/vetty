"""Tests for authentication endpoints and service."""

import pytest
from datetime import datetime, timedelta, timezone

import jwt

from src.app.services.auth import auth_service
from src.app.config import get_settings


class TestAuthService:
    """Test cases for the authentication service."""

    def test_authenticate_user_valid_credentials(self):
        """Test authentication with valid credentials."""
        assert auth_service.authenticate_user("demo", "demo123") is True
        assert auth_service.authenticate_user("admin", "admin123") is True

    def test_authenticate_user_invalid_password(self):
        """Test authentication with invalid password."""
        assert auth_service.authenticate_user("demo", "wrongpass") is False

    def test_authenticate_user_invalid_username(self):
        """Test authentication with non-existent username."""
        assert auth_service.authenticate_user("nonexistent", "demo123") is False

    def test_create_token_returns_valid_jwt(self):
        """Test that create_token returns a valid JWT."""
        token, expires_in = auth_service.create_token("demo")

        assert token is not None
        assert isinstance(token, str)
        assert expires_in > 0

        settings = get_settings()
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        assert payload["sub"] == "demo"

    def test_create_token_expiration(self):
        """Test that token has correct expiration time."""
        token, expires_in = auth_service.create_token("demo")

        settings = get_settings()
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )

        exp_time = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        now = datetime.now(timezone.utc)
        expected_exp = now + timedelta(minutes=settings.jwt_expiration_minutes)

        assert abs((exp_time - expected_exp).total_seconds()) < 5


class TestAuthEndpoint:
    """Test cases for the auth API endpoint."""

    def test_login_success(self, client):
        """Test successful login returns token."""
        response = client.post(
            "/auth/token",
            json={"username": "demo", "password": "demo123"},
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] > 0

    def test_login_invalid_credentials(self, client):
        """Test login with invalid credentials returns 401."""
        response = client.post(
            "/auth/token",
            json={"username": "demo", "password": "wrongpassword"},
        )

        assert response.status_code == 401
        assert "Invalid username or password" in response.json()["detail"]

    def test_login_missing_fields(self, client):
        """Test login with missing fields returns 422."""
        response = client.post("/auth/token", json={"username": "demo"})

        assert response.status_code == 422

    def test_login_empty_username(self, client):
        """Test login with empty username returns 422."""
        response = client.post(
            "/auth/token",
            json={"username": "", "password": "demo123"},
        )

        assert response.status_code == 422


class TestTokenVerification:
    """Test cases for token verification."""

    def test_verify_valid_token(self, client, auth_headers):
        """Test that valid token allows access to protected endpoint."""
        response = client.get("/coins/list", headers=auth_headers)

        assert response.status_code in [200, 503]

    def test_verify_missing_token(self, client):
        """Test that missing token returns 401."""
        response = client.get("/coins/list")

        assert response.status_code == 401

    def test_verify_invalid_token(self, client):
        """Test that invalid token returns 401."""
        headers = {"Authorization": "Bearer invalid_token_here"}
        response = client.get("/coins/list", headers=headers)

        assert response.status_code == 401

    def test_verify_expired_token(self, client):
        """Test that expired token returns 401."""
        settings = get_settings()

        expired_payload = {
            "sub": "demo",
            "exp": datetime.now(timezone.utc) - timedelta(hours=1),
            "iat": datetime.now(timezone.utc) - timedelta(hours=2),
        }
        expired_token = jwt.encode(
            expired_payload,
            settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm,
        )

        headers = {"Authorization": f"Bearer {expired_token}"}
        response = client.get("/coins/list", headers=headers)

        assert response.status_code == 401
        assert "expired" in response.json()["detail"].lower()
