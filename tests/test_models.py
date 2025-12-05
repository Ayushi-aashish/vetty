"""Tests for Pydantic models."""

import pytest
from pydantic import ValidationError

from src.app.models import (
    TokenRequest,
    TokenResponse,
    CoinBasic,
    CoinCategory,
    CoinMarket,
    MarketData,
    PaginatedResponse,
    HealthStatus,
    ErrorResponse,
)


class TestTokenModels:
    """Test cases for token-related models."""

    def test_token_request_valid(self):
        """Test valid TokenRequest creation."""
        request = TokenRequest(username="demo", password="demo123")
        assert request.username == "demo"
        assert request.password == "demo123"

    def test_token_request_empty_username(self):
        """Test TokenRequest with empty username."""
        with pytest.raises(ValidationError):
            TokenRequest(username="", password="demo123")

    def test_token_request_empty_password(self):
        """Test TokenRequest with empty password."""
        with pytest.raises(ValidationError):
            TokenRequest(username="demo", password="")

    def test_token_response_valid(self):
        """Test valid TokenResponse creation."""
        response = TokenResponse(
            access_token="test_token",
            token_type="bearer",
            expires_in=3600,
        )
        assert response.access_token == "test_token"
        assert response.token_type == "bearer"
        assert response.expires_in == 3600


class TestCoinModels:
    """Test cases for coin-related models."""

    def test_coin_basic(self):
        """Test CoinBasic model."""
        coin = CoinBasic(id="bitcoin", symbol="btc", name="Bitcoin")
        assert coin.id == "bitcoin"
        assert coin.symbol == "btc"
        assert coin.name == "Bitcoin"

    def test_coin_category(self):
        """Test CoinCategory model."""
        category = CoinCategory(category_id="layer-1", name="Layer 1")
        assert category.category_id == "layer-1"
        assert category.name == "Layer 1"

    def test_market_data(self):
        """Test MarketData model with all fields."""
        market = MarketData(
            current_price_inr=7500000,
            current_price_cad=85000,
            market_cap_inr=150000000000000,
            market_cap_cad=1700000000000,
            total_volume_inr=5000000000000,
            total_volume_cad=57000000000,
            price_change_24h=2.5,
        )
        assert market.current_price_inr == 7500000
        assert market.current_price_cad == 85000
        assert market.price_change_24h == 2.5

    def test_market_data_optional_fields(self):
        """Test MarketData model with optional fields."""
        market = MarketData()
        assert market.current_price_inr is None
        assert market.current_price_cad is None

    def test_coin_market(self):
        """Test CoinMarket model."""
        market_data = MarketData(current_price_inr=7500000)
        coin = CoinMarket(
            id="bitcoin",
            symbol="btc",
            name="Bitcoin",
            image="https://example.com/btc.png",
            market_data=market_data,
        )
        assert coin.id == "bitcoin"
        assert coin.image == "https://example.com/btc.png"
        assert coin.market_data.current_price_inr == 7500000


class TestPaginatedResponse:
    """Test cases for PaginatedResponse model."""

    def test_paginated_response(self):
        """Test PaginatedResponse model."""
        response = PaginatedResponse(
            data=[{"id": "bitcoin"}],
            page=1,
            per_page=10,
            total_items=100,
            total_pages=10,
        )
        assert len(response.data) == 1
        assert response.page == 1
        assert response.total_pages == 10


class TestHealthStatus:
    """Test cases for HealthStatus model."""

    def test_health_status(self):
        """Test HealthStatus model."""
        status = HealthStatus(
            status="healthy",
            version="1.0.0",
            services={"coingecko": {"status": "healthy"}},
        )
        assert status.status == "healthy"
        assert status.version == "1.0.0"
        assert "coingecko" in status.services


class TestErrorResponse:
    """Test cases for ErrorResponse model."""

    def test_error_response(self):
        """Test ErrorResponse model."""
        error = ErrorResponse(
            detail="Something went wrong",
            error_code="ERR_001",
        )
        assert error.detail == "Something went wrong"
        assert error.error_code == "ERR_001"

    def test_error_response_optional_code(self):
        """Test ErrorResponse with optional error_code."""
        error = ErrorResponse(detail="Something went wrong")
        assert error.detail == "Something went wrong"
        assert error.error_code is None
