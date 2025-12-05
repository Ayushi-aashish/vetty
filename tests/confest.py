"""Pytest configuration and fixtures."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from src.app.main import app
from src.app.services.auth import auth_service


@pytest.fixture
def client():
    """Create a test client for the FastAPI application."""
    return TestClient(app)


@pytest.fixture
def auth_token():
    """Generate a valid auth token for testing."""
    token, _ = auth_service.create_token("demo")
    return token


@pytest.fixture
def auth_headers(auth_token):
    """Create authorization headers with a valid token."""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
def mock_coins_list():
    """Mock response for coins list."""
    return [
        {"id": "bitcoin", "symbol": "btc", "name": "Bitcoin"},
        {"id": "ethereum", "symbol": "eth", "name": "Ethereum"},
        {"id": "cardano", "symbol": "ada", "name": "Cardano"},
    ]


@pytest.fixture
def mock_categories_list():
    """Mock response for categories list."""
    return [
        {"category_id": "layer-1", "name": "Layer 1 (L1)"},
        {"category_id": "defi", "name": "Decentralized Finance (DeFi)"},
        {"category_id": "nft", "name": "NFT"},
    ]


@pytest.fixture
def mock_market_data():
    """Mock response for market data."""
    return [
        {
            "id": "bitcoin",
            "symbol": "btc",
            "name": "Bitcoin",
            "image": "https://example.com/btc.png",
            "current_price": 7500000,
            "market_cap": 150000000000000,
            "total_volume": 5000000000000,
            "price_change_percentage_24h": 2.5,
        },
        {
            "id": "ethereum",
            "symbol": "eth",
            "name": "Ethereum",
            "image": "https://example.com/eth.png",
            "current_price": 350000,
            "market_cap": 42000000000000,
            "total_volume": 2000000000000,
            "price_change_percentage_24h": -1.2,
        },
    ]


@pytest.fixture
def mock_coingecko_service(mock_coins_list, mock_categories_list, mock_market_data):
    """Create a mock CoinGecko service."""
    with patch("src.app.routes.coins.coingecko_service") as mock_service:
        mock_service.get_all_coins = AsyncMock(
            return_value=[
                type("CoinBasic", (), coin)() for coin in mock_coins_list
            ]
        )
        mock_service.get_categories = AsyncMock(
            return_value=[
                type("CoinCategory", (), cat)() for cat in mock_categories_list
            ]
        )
        yield mock_service
