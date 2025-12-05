"""Tests for health check and version endpoints."""

import pytest
from unittest.mock import AsyncMock, patch

from src.app import __version__


class TestHealthEndpoint:
    """Test cases for the health check endpoint."""

    def test_health_check_success(self, client):
        """Test health check when all services are healthy."""
        with patch("src.app.routes.health.coingecko_service") as mock_service:
            mock_service.check_health = AsyncMock(return_value=True)

            response = client.get("/health")

            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert data["version"] == __version__
            assert "services" in data
            assert data["services"]["coingecko"]["status"] == "healthy"

    def test_health_check_degraded(self, client):
        """Test health check when CoinGecko is unavailable."""
        with patch("src.app.routes.health.coingecko_service") as mock_service:
            mock_service.check_health = AsyncMock(return_value=False)

            response = client.get("/health")

            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "degraded"
            assert data["services"]["coingecko"]["status"] == "unhealthy"

    def test_health_check_no_auth_required(self, client):
        """Test that health check does not require authentication."""
        with patch("src.app.routes.health.coingecko_service") as mock_service:
            mock_service.check_health = AsyncMock(return_value=True)

            response = client.get("/health")

            assert response.status_code == 200


class TestVersionEndpoint:
    """Test cases for the version endpoint."""

    def test_version_endpoint(self, client):
        """Test version endpoint returns correct info."""
        response = client.get("/version")

        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert data["version"] == __version__
        assert data["api_version"] == "v1"

    def test_version_no_auth_required(self, client):
        """Test that version endpoint does not require authentication."""
        response = client.get("/version")
        assert response.status_code == 200


class TestRootEndpoint:
    """Test cases for the root endpoint."""

    def test_root_endpoint(self, client):
        """Test root endpoint returns welcome message."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "documentation" in data
        assert data["documentation"] == "/docs"
