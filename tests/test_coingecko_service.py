"""Tests for CoinGecko service."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock

import httpx

from src.app.services.coingecko import CoinGeckoService, coingecko_service
from src.app.models import CoinBasic, CoinCategory, CoinMarket


class TestCoinGeckoService:
    """Test cases for the CoinGecko service."""

    @pytest.fixture
    def service(self):
        """Create a CoinGecko service instance."""
        return CoinGeckoService()

    @pytest.mark.asyncio
    async def test_check_health_success(self, service):
        """Test health check returns True when API is available."""
        with patch.object(service, "_make_request", new_callable=AsyncMock) as mock:
            mock.return_value = {"gecko_says": "(V3) To the Moon!"}

            result = await service.check_health()

            assert result is True
            mock.assert_called_once_with("/ping")

    @pytest.mark.asyncio
    async def test_check_health_failure(self, service):
        """Test health check returns False when API is unavailable."""
        with patch.object(service, "_make_request", new_callable=AsyncMock) as mock:
            mock.side_effect = httpx.RequestError("Connection failed")

            result = await service.check_health()

            assert result is False

    @pytest.mark.asyncio
    async def test_get_all_coins(self, service):
        """Test fetching all coins."""
        mock_response = [
            {"id": "bitcoin", "symbol": "btc", "name": "Bitcoin"},
            {"id": "ethereum", "symbol": "eth", "name": "Ethereum"},
        ]

        with patch.object(service, "_make_request", new_callable=AsyncMock) as mock:
            mock.return_value = mock_response

            result = await service.get_all_coins()

            assert len(result) == 2
            assert isinstance(result[0], CoinBasic)
            assert result[0].id == "bitcoin"
            assert result[1].symbol == "eth"

    @pytest.mark.asyncio
    async def test_get_categories(self, service):
        """Test fetching all categories."""
        mock_response = [
            {"category_id": "layer-1", "name": "Layer 1"},
            {"category_id": "defi", "name": "DeFi"},
        ]

        with patch.object(service, "_make_request", new_callable=AsyncMock) as mock:
            mock.return_value = mock_response

            result = await service.get_categories()

            assert len(result) == 2
            assert isinstance(result[0], CoinCategory)
            assert result[0].category_id == "layer-1"
            assert result[1].name == "DeFi"

    @pytest.mark.asyncio
    async def test_get_coins_by_ids_empty_list(self, service):
        """Test getting coins with empty ID list returns empty list."""
        result = await service.get_coins_by_ids([])
        assert result == []

    @pytest.mark.asyncio
    async def test_get_coins_by_ids(self, service):
        """Test fetching coins by IDs with market data."""
        mock_response = [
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
        ]

        with patch.object(service, "_make_request", new_callable=AsyncMock) as mock:
            mock.return_value = mock_response

            result = await service.get_coins_by_ids(["bitcoin"])

            assert len(result) == 1
            assert isinstance(result[0], CoinMarket)
            assert result[0].id == "bitcoin"
            assert result[0].market_data.current_price_inr == 7500000

    @pytest.mark.asyncio
    async def test_get_coins_by_category(self, service):
        """Test fetching coins by category."""
        mock_inr_response = [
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
        ]
        mock_cad_response = [
            {
                "id": "bitcoin",
                "symbol": "btc",
                "name": "Bitcoin",
                "image": "https://example.com/btc.png",
                "current_price": 85000,
                "market_cap": 1700000000000,
                "total_volume": 57000000000,
                "price_change_percentage_24h": 2.5,
            },
        ]

        with patch.object(service, "_fetch_category_coins", new_callable=AsyncMock) as mock:
            mock.side_effect = [mock_inr_response, mock_cad_response]

            result = await service.get_coins_by_category("layer-1")

            assert len(result) == 1
            assert result[0].id == "bitcoin"
            assert result[0].market_data.current_price_inr == 7500000
            assert result[0].market_data.current_price_cad == 85000

    def test_parse_market_data(self, service):
        """Test parsing market data from API response."""
        data = [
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
        ]

        result = service._parse_market_data(data)

        assert len(result) == 1
        assert result[0].id == "bitcoin"
        assert result[0].market_data.current_price_inr == 7500000
        assert result[0].market_data.price_change_24h == 2.5

    def test_merge_currency_data(self, service):
        """Test merging INR and CAD data."""
        coins_inr = [
            {
                "id": "bitcoin",
                "symbol": "btc",
                "name": "Bitcoin",
                "current_price": 7500000,
                "market_cap": 150000000000000,
                "total_volume": 5000000000000,
                "price_change_percentage_24h": 2.5,
            },
        ]
        coins_cad = [
            {
                "id": "bitcoin",
                "current_price": 85000,
                "market_cap": 1700000000000,
                "total_volume": 57000000000,
            },
        ]

        result = service._merge_currency_data(coins_inr, coins_cad)

        assert len(result) == 1
        assert result[0].market_data.current_price_inr == 7500000
        assert result[0].market_data.current_price_cad == 85000
        assert result[0].market_data.market_cap_inr == 150000000000000
        assert result[0].market_data.market_cap_cad == 1700000000000


class TestCoinGeckoServiceSingleton:
    """Test the singleton instance."""

    def test_singleton_exists(self):
        """Test that singleton instance exists."""
        assert coingecko_service is not None
        assert isinstance(coingecko_service, CoinGeckoService)
