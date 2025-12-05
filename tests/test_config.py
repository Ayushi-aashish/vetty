"""Tests for application configuration."""

import pytest

from src.app.config import Settings, get_settings


class TestSettings:
    """Test cases for Settings."""

    def test_default_settings(self):
        """Test default settings values."""
        settings = Settings()

        assert settings.app_name == "Cryptocurrency Market API"
        assert settings.app_version == "1.0.0"
        assert settings.debug is False
        assert settings.jwt_algorithm == "HS256"
        assert settings.jwt_expiration_minutes == 60
        assert settings.default_page_size == 10
        assert settings.max_page_size == 100

    def test_coingecko_settings(self):
        """Test CoinGecko-related settings."""
        settings = Settings()

        assert "coingecko" in settings.coingecko_base_url.lower()
        assert settings.coingecko_timeout == 30


class TestGetSettings:
    """Test cases for get_settings function."""

    def test_get_settings_returns_settings(self):
        """Test get_settings returns Settings instance."""
        settings = get_settings()
        assert isinstance(settings, Settings)

    def test_get_settings_cached(self):
        """Test get_settings returns cached instance."""
        settings1 = get_settings()
        settings2 = get_settings()
        assert settings1 is settings2
