# Cryptocurrency Market API

A REST API for fetching cryptocurrency market data from CoinGecko. Built with FastAPI and Python 3.11.

## Features

- **List All Coins**: Get a complete list of available cryptocurrencies with their IDs
- **List Categories**: Browse all coin categories
- **Market Data**: Get real-time market data in INR (Indian Rupee) and CAD (Canadian Dollar)
- **JWT Authentication**: Secure API endpoints with token-based authentication
- **Pagination**: All list endpoints support pagination with `page_num` and `per_page` parameters
- **Swagger Documentation**: Interactive API documentation at `/docs`
- **Health Monitoring**: Health check and version endpoints

## Quick Start

### Prerequisites

- Python 3.11+
- pip or uv package manager

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd vetty
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
export SESSION_SECRET="your-secret-key-here"
```

4. Run the application:
```bash
uvicorn src.app.main:app --host 0.0.0.0 --port 5000 --reload
```

5. Open your browser and navigate to:
   - API Documentation: http://localhost:5000/docs
   - ReDoc: http://localhost:5000/redoc
   - Health Check: http://localhost:5000/health

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/token` | Generate JWT access token |

### Coins

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/coins/list` | List all coins with pagination |
| GET | `/coins/categories` | List all coin categories |
| GET | `/coins/market` | Get market data by coin IDs or category |

### Health & Info

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check status |
| GET | `/version` | API version information |

## Authentication

All coin endpoints require JWT authentication.

### Demo Credentials

| Username | Password |
|----------|----------|
| demo | demo123 |
| admin | admin123 |

### Getting a Token

```bash
curl -X POST "http://localhost:5000/auth/token" \
  -H "Content-Type: application/json" \
  -d '{"username": "demo", "password": "demo123"}'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### Using the Token

```bash
curl -X GET "http://localhost:5000/coins/list" \
  -H "Authorization: Bearer <your_token>"
```

## Pagination

All list endpoints support pagination:

- `page_num`: Page number (default: 1)
- `per_page`: Items per page (default: 10, max: 100)

Example:
```bash
curl -X GET "http://localhost:5000/coins/list?page_num=2&per_page=20" \
  -H "Authorization: Bearer <your_token>"
```

## Market Data

Get market data for specific coins or by category:

### By Coin IDs
```bash
curl -X GET "http://localhost:5000/coins/market?ids=bitcoin,ethereum" \
  -H "Authorization: Bearer <your_token>"
```

### By Category
```bash
curl -X GET "http://localhost:5000/coins/market?category=layer-1" \
  -H "Authorization: Bearer <your_token>"
```

## Running with Docker

### Build and Run

```bash
docker build -t crypto-api .
docker run -p 5000:5000 -e SESSION_SECRET=your-secret crypto-api
```

### Using Docker Compose

```bash
docker-compose up -d
```

## Development

### Running Tests

```bash
pytest --cov=src --cov-report=term-missing
```

### Code Formatting

```bash
black src tests
```

### Linting

```bash
flake8 src tests
```

### Project Structure

```
.
├── src/
│   └── app/
│       ├── __init__.py          # App version
│       ├── main.py              # FastAPI application
│       ├── config.py            # Configuration management
│       ├── models.py            # Pydantic models
│       ├── dependencies.py      # FastAPI dependencies
│       ├── routes/
│       │   ├── auth.py          # Authentication endpoints
│       │   ├── coins.py         # Coin endpoints
│       │   └── health.py        # Health check endpoints
│       └── services/
│           ├── auth.py          # JWT authentication service
│           └── coingecko.py     # CoinGecko API client
├── tests/                        # Unit tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── setup.cfg                     # Linting configuration
└── README.md
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| SESSION_SECRET | JWT secret key | dev-secret-key |
| DEBUG | Debug mode | false |

## API Response Format

### Paginated Response
```json
{
  "data": [...],
  "page": 1,
  "per_page": 10,
  "total_items": 100,
  "total_pages": 10
}
```

### Market Data Response
```json
{
  "id": "bitcoin",
  "symbol": "btc",
  "name": "Bitcoin",
  "image": "https://...",
  "market_data": {
    "current_price_inr": 7500000,
    "current_price_cad": 85000,
    "market_cap_inr": 150000000000000,
    "market_cap_cad": 1700000000000,
    "total_volume_inr": 5000000000000,
    "total_volume_cad": 57000000000,
    "price_change_24h": 2.5
  }
}
```

## License

MIT License
