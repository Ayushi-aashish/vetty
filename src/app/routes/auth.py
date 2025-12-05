"""Authentication routes."""

from fastapi import APIRouter, HTTPException, status

from src.app.models import TokenRequest, TokenResponse
from src.app.services.auth import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/token",
    response_model=TokenResponse,
    summary="Generate access token",
    description="Authenticate with username and password to receive a JWT token.",
    responses={
        200: {"description": "Successfully authenticated"},
        401: {"description": "Invalid credentials"},
    },
)
async def login(request: TokenRequest) -> TokenResponse:
    """Generate JWT access token for authenticated user."""
    if not auth_service.authenticate_user(request.username, request.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token, expires_in = auth_service.create_token(request.username)

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        expires_in=expires_in,
    )
