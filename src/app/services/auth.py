"""JWT Authentication service."""

from datetime import datetime, timedelta, timezone
from typing import Optional

import jwt
from fastapi import HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from src.app.config import get_settings


class AuthService:
    """Service for JWT token generation and validation."""

    DEMO_USERS = {
        "demo": "demo123",
        "admin": "admin123",
    }

    def __init__(self):
        """Initialize the auth service."""
        self.settings = get_settings()

    def authenticate_user(self, username: str, password: str) -> bool:
        """Authenticate user with username and password."""
        stored_password = self.DEMO_USERS.get(username)
        if stored_password is None:
            return False
        return stored_password == password

    def create_token(self, username: str) -> tuple[str, int]:
        """Create a JWT token for the authenticated user."""
        expires_delta = timedelta(minutes=self.settings.jwt_expiration_minutes)
        expire = datetime.now(timezone.utc) + expires_delta

        payload = {
            "sub": username,
            "exp": expire,
            "iat": datetime.now(timezone.utc),
        }

        token = jwt.encode(
            payload,
            self.settings.jwt_secret_key,
            algorithm=self.settings.jwt_algorithm,
        )

        return token, int(expires_delta.total_seconds())

    def verify_token(self, credentials: HTTPAuthorizationCredentials) -> str:
        """Verify JWT token and return the username."""
        token = credentials.credentials

        try:
            payload = jwt.decode(
                token,
                self.settings.jwt_secret_key,
                algorithms=[self.settings.jwt_algorithm],
            )
            username: Optional[str] = payload.get("sub")

            if username is None:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid token: missing subject",
                    headers={"WWW-Authenticate": "Bearer"},
                )

            return username

        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.InvalidTokenError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid token: {str(e)}",
                headers={"WWW-Authenticate": "Bearer"},
            )


auth_service = AuthService()
