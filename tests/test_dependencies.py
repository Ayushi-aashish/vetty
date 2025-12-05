"""Tests for FastAPI dependencies."""

import pytest
from fastapi import HTTPException

from src.app.dependencies import validate_pagination


class TestValidatePagination:
    """Test cases for pagination validation."""

    @pytest.mark.asyncio
    async def test_valid_pagination(self):
        """Test valid pagination parameters."""
        page_num, per_page = await validate_pagination(1, 10)
        assert page_num == 1
        assert per_page == 10

    @pytest.mark.asyncio
    async def test_custom_pagination(self):
        """Test custom pagination parameters."""
        page_num, per_page = await validate_pagination(5, 50)
        assert page_num == 5
        assert per_page == 50

    @pytest.mark.asyncio
    async def test_invalid_page_num(self):
        """Test invalid page number raises exception."""
        with pytest.raises(HTTPException) as exc_info:
            await validate_pagination(0, 10)

        assert exc_info.value.status_code == 400
        assert "page_num" in exc_info.value.detail.lower()

    @pytest.mark.asyncio
    async def test_invalid_per_page_too_low(self):
        """Test per_page too low raises exception."""
        with pytest.raises(HTTPException) as exc_info:
            await validate_pagination(1, 0)

        assert exc_info.value.status_code == 400
        assert "per_page" in exc_info.value.detail.lower()

    @pytest.mark.asyncio
    async def test_invalid_per_page_too_high(self):
        """Test per_page too high raises exception."""
        with pytest.raises(HTTPException) as exc_info:
            await validate_pagination(1, 101)

        assert exc_info.value.status_code == 400
        assert "per_page" in exc_info.value.detail.lower()

    @pytest.mark.asyncio
    async def test_max_per_page(self):
        """Test maximum allowed per_page value."""
        page_num, per_page = await validate_pagination(1, 100)
        assert per_page == 100
