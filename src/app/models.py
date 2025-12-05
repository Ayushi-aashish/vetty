"""Pydantic models for API request/response schemas."""

from typing import Optional
from pydantic import BaseModel, Field


class TokenRequest(BaseModel):
    """Request model for token generation."""

    username: str = Field(..., min_length=1, description="Username for authentication")
    password: str = Field(..., min_length=1, description="Password for authentication")


class TokenResponse(BaseModel):
    """Response model for token generation."""

    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")


class CoinBasic(BaseModel):
    """Basic coin information."""

    id: str = Field(..., description="Coin unique identifier")
    symbol: str = Field(..., description="Coin symbol (e.g., btc)")
    name: str = Field(..., description="Coin full name")


class CoinCategory(BaseModel):
    """Coin category information."""

    category_id: str = Field(..., description="Category unique identifier")
    name: str = Field(..., description="Category name")


class MarketData(BaseModel):
    """Market data for a coin in INR and CAD."""

    current_price_inr: Optional[float] = Field(None, description="Current price in INR")
    current_price_cad: Optional[float] = Field(None, description="Current price in CAD")
    market_cap_inr: Optional[float] = Field(None, description="Market cap in INR")
    market_cap_cad: Optional[float] = Field(None, description="Market cap in CAD")
    total_volume_inr: Optional[float] = Field(None, description="24h volume in INR")
    total_volume_cad: Optional[float] = Field(None, description="24h volume in CAD")
    price_change_24h: Optional[float] = Field(None, description="24h price change %")


class CoinMarket(BaseModel):
    """Coin with market data."""

    id: str = Field(..., description="Coin unique identifier")
    symbol: str = Field(..., description="Coin symbol")
    name: str = Field(..., description="Coin full name")
    image: Optional[str] = Field(None, description="Coin image URL")
    market_data: MarketData = Field(..., description="Market data in INR and CAD")


class PaginatedResponse(BaseModel):
    """Generic paginated response wrapper."""

    data: list = Field(..., description="List of items")
    page: int = Field(..., description="Current page number")
    per_page: int = Field(..., description="Items per page")
    total_items: int = Field(..., description="Total number of items")
    total_pages: int = Field(..., description="Total number of pages")


class HealthStatus(BaseModel):
    """Health check response."""

    status: str = Field(..., description="Overall health status")
    version: str = Field(..., description="API version")
    services: dict = Field(..., description="Status of dependent services")


class ErrorResponse(BaseModel):
    """Error response model."""

    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code")
