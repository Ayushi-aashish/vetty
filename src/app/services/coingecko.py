"""CoinGecko API client service."""

from typing import Any, Optional
import httpx

from src.app.config import get_settings
from src.app.models import (
    CoinBasic,
    CoinCategory,
    CoinMarket,
    MarketData,
)


class CoinGeckoService:
    """Service for interacting with CoinGecko API."""

    def __init__(self):
        """Initialize the CoinGecko service."""
        self.settings = get_settings()
        self.base_url = self.settings.coingecko_base_url
        self.timeout = self.settings.coingecko_timeout

    async def _make_request(
        self, endpoint: str, params: Optional[dict] = None
    ) -> Any:
        """Make an async HTTP request to CoinGecko API."""
        url = f"{self.base_url}{endpoint}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()

    async def check_health(self) -> bool:
        """Check if CoinGecko API is available."""
        try:
            await self._make_request("/ping")
            return True
        except Exception:
            return False

    async def get_all_coins(self) -> list[CoinBasic]:
        """Fetch list of all coins with basic info."""
        data = await self._make_request("/coins/list")
        return [
            CoinBasic(id=coin["id"], symbol=coin["symbol"], name=coin["name"])
            for coin in data
        ]

    async def get_categories(self) -> list[CoinCategory]:
        """Fetch list of all coin categories."""
        data = await self._make_request("/coins/categories/list")
        return [
            CoinCategory(category_id=cat["category_id"], name=cat["name"])
            for cat in data
        ]

    async def get_coins_by_ids(
        self,
        coin_ids: list[str],
        page: int = 1,
        per_page: int = 10,
    ) -> list[CoinMarket]:
        """Fetch coins by IDs with market data in INR and CAD."""
        if not coin_ids:
            return []

        params = {
            "vs_currencies": "inr,cad",
            "ids": ",".join(coin_ids),
            "order": "market_cap_desc",
            "per_page": per_page,
            "page": page,
            "sparkline": "false",
            "price_change_percentage": "24h",
        }

        data = await self._make_request("/coins/markets", params)
        return self._parse_market_data(data)

    async def get_coins_by_category(
        self,
        category: str,
        page: int = 1,
        per_page: int = 10,
    ) -> list[CoinMarket]:
        """Fetch coins by category with market data in INR and CAD."""
        coins_inr = await self._fetch_category_coins(category, "inr", page, per_page)
        coins_cad = await self._fetch_category_coins(category, "cad", page, per_page)

        return self._merge_currency_data(coins_inr, coins_cad)

    async def _fetch_category_coins(
        self, category: str, currency: str, page: int, per_page: int
    ) -> list[dict]:
        """Fetch coins for a specific category and currency."""
        params = {
            "vs_currency": currency,
            "category": category,
            "order": "market_cap_desc",
            "per_page": per_page,
            "page": page,
            "sparkline": "false",
            "price_change_percentage": "24h",
        }
        return await self._make_request("/coins/markets", params)

    def _parse_market_data(self, data: list[dict]) -> list[CoinMarket]:
        """Parse market data from CoinGecko response."""
        coins = []
        for coin in data:
            market_data = MarketData(
                current_price_inr=coin.get("current_price"),
                current_price_cad=None,
                market_cap_inr=coin.get("market_cap"),
                market_cap_cad=None,
                total_volume_inr=coin.get("total_volume"),
                total_volume_cad=None,
                price_change_24h=coin.get("price_change_percentage_24h"),
            )
            coins.append(
                CoinMarket(
                    id=coin["id"],
                    symbol=coin["symbol"],
                    name=coin["name"],
                    image=coin.get("image"),
                    market_data=market_data,
                )
            )
        return coins

    def _merge_currency_data(
        self, coins_inr: list[dict], coins_cad: list[dict]
    ) -> list[CoinMarket]:
        """Merge INR and CAD data into single coin objects."""
        cad_map = {coin["id"]: coin for coin in coins_cad}

        coins = []
        for coin in coins_inr:
            cad_coin = cad_map.get(coin["id"], {})
            market_data = MarketData(
                current_price_inr=coin.get("current_price"),
                current_price_cad=cad_coin.get("current_price"),
                market_cap_inr=coin.get("market_cap"),
                market_cap_cad=cad_coin.get("market_cap"),
                total_volume_inr=coin.get("total_volume"),
                total_volume_cad=cad_coin.get("total_volume"),
                price_change_24h=coin.get("price_change_percentage_24h"),
            )
            coins.append(
                CoinMarket(
                    id=coin["id"],
                    symbol=coin["symbol"],
                    name=coin["name"],
                    image=coin.get("image"),
                    market_data=market_data,
                )
            )
        return coins


coingecko_service = CoinGeckoService()
