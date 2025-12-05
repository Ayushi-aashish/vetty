"""Tests for cryptocurrency coins endpoints."""

import pytest
from unittest.mock import AsyncMock, patch

from src.app.models import CoinBasic, CoinCategory, CoinMarket, MarketData


class TestListCoins:
    """Test cases for the list coins endpoint."""

    def test_list_coins_requires_auth(self, client):
        """Test that list coins endpoint requires authentication."""
        response = client.get("/coins/list")
        assert response.status_code == 401

    def test_list_coins_success(self, client, auth_headers):
        """Test successful listing of coins."""
        mock_coins = [
            CoinBasic(id="bitcoin", symbol="btc", name="Bitcoin"),
            CoinBasic(id="ethereum", symbol="eth", name="Ethereum"),
        ]

        with patch("src.app.routes.coins.coingecko_service") as mock_service:
            mock_service.get_all_coins = AsyncMock(return_value=mock_coins)

            response = client.get("/coins/list", headers=auth_headers)

            assert response.status_code == 200
            data = response.json()
            assert "data" in data
            assert data["page"] == 1
            assert data["per_page"] == 10

    def test_list_coins_pagination(self, client, auth_headers):
        """Test pagination parameters."""
        mock_coins = [
            CoinBasic(id=f"coin{i}", symbol=f"c{i}", name=f"Coin {i}")
            for i in range(25)
        ]

        with patch("src.app.routes.coins.coingecko_service") as mock_service:
            mock_service.get_all_coins = AsyncMock(return_value=mock_coins)

            response = client.get(
                "/coins/list?page_num=2&per_page=5",
                headers=auth_headers,
            )

            assert response.status_code == 200
            data = response.json()
            assert data["page"] == 2
            assert data["per_page"] == 5
            assert len(data["data"]) == 5
            assert data["total_pages"] == 5

    def test_list_coins_invalid_page(self, client, auth_headers):
        """Test invalid page number returns error."""
        response = client.get("/coins/list?page_num=0", headers=auth_headers)
        assert response.status_code == 400

    def test_list_coins_invalid_per_page(self, client, auth_headers):
        """Test invalid per_page returns error."""
        response = client.get("/coins/list?per_page=200", headers=auth_headers)
        assert response.status_code == 400


class TestListCategories:
    """Test cases for the list categories endpoint."""

    def test_list_categories_requires_auth(self, client):
        """Test that list categories endpoint requires authentication."""
        response = client.get("/coins/categories")
        assert response.status_code == 401

    def test_list_categories_success(self, client, auth_headers):
        """Test successful listing of categories."""
        mock_categories = [
            CoinCategory(category_id="layer-1", name="Layer 1"),
            CoinCategory(category_id="defi", name="DeFi"),
        ]

        with patch("src.app.routes.coins.coingecko_service") as mock_service:
            mock_service.get_categories = AsyncMock(return_value=mock_categories)

            response = client.get("/coins/categories", headers=auth_headers)

            assert response.status_code == 200
            data = response.json()
            assert "data" in data
            assert len(data["data"]) == 2


class TestMarketData:
    """Test cases for the market data endpoint."""

    def test_market_data_requires_auth(self, client):
        """Test that market data endpoint requires authentication."""
        response = client.get("/coins/market?ids=bitcoin")
        assert response.status_code == 401

    def test_market_data_requires_ids_or_category(self, client, auth_headers):
        """Test that market data requires ids or category."""
        response = client.get("/coins/market", headers=auth_headers)
        assert response.status_code == 400
        assert "ids" in response.json()["detail"].lower()

    def test_market_data_by_ids(self, client, auth_headers):
        """Test getting market data by coin IDs."""
        mock_coins = [
            CoinMarket(
                id="bitcoin",
                symbol="btc",
                name="Bitcoin",
                image="https://example.com/btc.png",
                market_data=MarketData(
                    current_price_inr=7500000,
                    current_price_cad=85000,
                    market_cap_inr=150000000000000,
                    market_cap_cad=1700000000000,
                    total_volume_inr=5000000000000,
                    total_volume_cad=57000000000,
                    price_change_24h=2.5,
                ),
            ),
        ]

        with patch("src.app.routes.coins.coingecko_service") as mock_service:
            mock_service.get_coins_by_ids = AsyncMock(return_value=mock_coins)

            response = client.get(
                "/coins/market?ids=bitcoin",
                headers=auth_headers,
            )

            assert response.status_code == 200
            data = response.json()
            assert len(data["data"]) == 1
            assert data["data"][0]["id"] == "bitcoin"
            assert "market_data" in data["data"][0]

    def test_market_data_by_category(self, client, auth_headers):
        """Test getting market data by category."""
        mock_coins = [
            CoinMarket(
                id="bitcoin",
                symbol="btc",
                name="Bitcoin",
                market_data=MarketData(
                    current_price_inr=7500000,
                    current_price_cad=85000,
                ),
            ),
        ]

        with patch("src.app.routes.coins.coingecko_service") as mock_service:
            mock_service.get_coins_by_category = AsyncMock(return_value=mock_coins)

            response = client.get(
                "/coins/market?category=layer-1",
                headers=auth_headers,
            )

            assert response.status_code == 200
            data = response.json()
            assert "data" in data

    def test_market_data_multiple_ids(self, client, auth_headers):
        """Test getting market data for multiple coin IDs."""
        mock_coins = [
            CoinMarket(
                id="bitcoin",
                symbol="btc",
                name="Bitcoin",
                market_data=MarketData(),
            ),
            CoinMarket(
                id="ethereum",
                symbol="eth",
                name="Ethereum",
                market_data=MarketData(),
            ),
        ]

        with patch("src.app.routes.coins.coingecko_service") as mock_service:
            mock_service.get_coins_by_ids = AsyncMock(return_value=mock_coins)

            response = client.get(
                "/coins/market?ids=bitcoin,ethereum",
                headers=auth_headers,
            )

            assert response.status_code == 200
            data = response.json()
            assert len(data["data"]) == 2
