"""FastAPI dependencies for dependency injection."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.app.services.auth import auth_service

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> str:
    """Dependency to get the current authenticated user from JWT token."""
    return auth_service.verify_token(credentials)


async def validate_pagination(
    page_num: int = 1,
    per_page: int = 10,
) -> tuple[int, int]:
    """Validate and return pagination parameters."""
    if page_num < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="page_num must be greater than 0",
        )

    if per_page < 1 or per_page > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="per_page must be between 1 and 100",
        )

    return page_num, per_page
