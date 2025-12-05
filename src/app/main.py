"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.app import __version__
from src.app.config import get_settings
from src.app.routes import auth, coins, health

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="""
## Cryptocurrency Market API

A REST API for fetching cryptocurrency market data from CoinGecko.

### Features
- **List all coins**: Get a complete list of available cryptocurrencies
- **List categories**: Browse coin categories
- **Market data**: Get real-time market data in INR and CAD

### Authentication
All endpoints (except health check) require JWT authentication.

1. Get a token: `POST /auth/token` with username and password
2. Use the token: Add `Authorization: Bearer <token>` header to requests

### Demo Credentials
- Username: `demo` / Password: `demo123`
- Username: `admin` / Password: `admin123`

### Pagination
All list endpoints support pagination:
- `page_num`: Page number (default: 1)
- `per_page`: Items per page (default: 10, max: 100)
    """,
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(coins.router)


@app.get("/", include_in_schema=False)
async def root():
    """Root endpoint redirecting to documentation."""
    return {
        "message": "Welcome to Cryptocurrency Market API",
        "version": __version__,
        "documentation": "/docs",
        "health": "/health",
    }
