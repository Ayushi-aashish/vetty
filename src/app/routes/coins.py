"""Cryptocurrency coins routes."""

import math
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
import httpx

from src.app.dependencies import get_current_user, validate_pagination
from src.app.models import PaginatedResponse
from src.app.services.coingecko import coingecko_service

router = APIRouter(prefix="/coins", tags=["Coins"])


@router.get(
    "/list",
    response_model=PaginatedResponse,
    summary="List all coins",
    description="Get a paginated list of all available coins with their IDs.",
    responses={
        200: {"description": "List of coins"},
        401: {"description": "Not authenticated"},
        503: {"description": "CoinGecko API unavailable"},
    },
)
async def list_coins(
    pagination: tuple[int, int] = Depends(validate_pagination),
    _: str = Depends(get_current_user),
) -> PaginatedResponse:
    """List all coins with pagination."""
    page_num, per_page = pagination

    try:
        all_coins = await coingecko_service.get_all_coins()
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"CoinGecko API error: {e.response.status_code}",
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to connect to CoinGecko API",
        )

    total_items = len(all_coins)
    total_pages = math.ceil(total_items / per_page)

    start_idx = (page_num - 1) * per_page
    end_idx = start_idx + per_page
    paginated_coins = all_coins[start_idx:end_idx]

    return PaginatedResponse(
        data=[coin.model_dump() for coin in paginated_coins],
        page=page_num,
        per_page=per_page,
        total_items=total_items,
        total_pages=total_pages,
    )


@router.get(
    "/categories",
    response_model=PaginatedResponse,
    summary="List coin categories",
    description="Get a paginated list of all coin categories.",
    responses={
        200: {"description": "List of categories"},
        401: {"description": "Not authenticated"},
        503: {"description": "CoinGecko API unavailable"},
    },
)
async def list_categories(
    pagination: tuple[int, int] = Depends(validate_pagination),
    _: str = Depends(get_current_user),
) -> PaginatedResponse:
    """List all coin categories with pagination."""
    page_num, per_page = pagination

    try:
        all_categories = await coingecko_service.get_categories()
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"CoinGecko API error: {e.response.status_code}",
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to connect to CoinGecko API",
        )

    total_items = len(all_categories)
    total_pages = math.ceil(total_items / per_page)

    start_idx = (page_num - 1) * per_page
    end_idx = start_idx + per_page
    paginated_categories = all_categories[start_idx:end_idx]

    return PaginatedResponse(
        data=[cat.model_dump() for cat in paginated_categories],
        page=page_num,
        per_page=per_page,
        total_items=total_items,
        total_pages=total_pages,
    )


@router.get(
    "/market",
    response_model=PaginatedResponse,
    summary="Get coins with market data",
    description=(
        "Get specific coins by ID or category with market data in INR and CAD. "
        "At least one of 'ids' or 'category' must be provided."
    ),
    responses={
        200: {"description": "List of coins with market data"},
        400: {"description": "Invalid parameters"},
        401: {"description": "Not authenticated"},
        503: {"description": "CoinGecko API unavailable"},
    },
)
async def get_market_data(
    ids: Optional[str] = Query(
        None,
        description="Comma-separated list of coin IDs (e.g., 'bitcoin,ethereum')",
    ),
    category: Optional[str] = Query(
        None,
        description="Category ID to filter coins",
    ),
    pagination: tuple[int, int] = Depends(validate_pagination),
    _: str = Depends(get_current_user),
) -> PaginatedResponse:
    """Get coins with market data in INR and CAD."""
    page_num, per_page = pagination

    if not ids and not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one of 'ids' or 'category' must be provided",
        )

    try:
        if ids:
            coin_ids = [cid.strip() for cid in ids.split(",") if cid.strip()]
            coins = await coingecko_service.get_coins_by_ids(
                coin_ids, page_num, per_page
            )
            total_items = len(coin_ids)
        else:
            coins = await coingecko_service.get_coins_by_category(
                str(category), page_num, per_page
            )
            total_items = len(coins) if page_num == 1 else per_page * page_num

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"CoinGecko API error: {e.response.status_code}",
        )
    except httpx.RequestError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Unable to connect to CoinGecko API",
        )

    total_pages = math.ceil(total_items / per_page) if total_items > 0 else 1

    return PaginatedResponse(
        data=[coin.model_dump() for coin in coins],
        page=page_num,
        per_page=per_page,
        total_items=total_items,
        total_pages=total_pages,
    )
