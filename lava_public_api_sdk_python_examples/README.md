# LavaTop Python SDK Examples & Test Server

This directory contains examples and a test server for the LavaTop Python SDK.

## 📁 Structure

```
lava_public_api_sdk_python_examples/
├── README.md                    # This file
├── requirements.txt             # Dependencies for examples and test server
├── test_server.py              # Mock LavaTop API server for testing
├── examples/                   # Usage examples
│   ├── basic_client_usage.py   # Basic SDK usage
│   ├── webhook_handling.py     # Webhook examples
│   ├── subscription_flow.py    # Complete subscription flow
│   └── integration_test.py     # End-to-end integration test
└── docker/                     # Docker setup
    ├── Dockerfile              # Docker image for test server
    └── docker-compose.yml      # Complete testing environment
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start Test Server

```bash
python test_server.py --host 127.0.0.1 --port 8888
```

### 3. Run Examples

```bash
# Basic usage example
python examples/basic_client_usage.py

# Integration test with test server
python examples/integration_test.py
```

## 🧪 Test Server

The test server mocks the LavaTop API for development and testing:

- **URL**: `http://127.0.0.1:8888`
- **API Key**: `test_api_key`
- **Endpoints**: All major LavaTop API endpoints

### Available Endpoints

- `GET /api/v2/products` - Get products list
- `GET /api/v2/products/{id}` - Get product by ID
- `POST /api/v2/invoice` - Create invoice
- `GET /api/v1/invoices/{id}` - Get invoice details
- `DELETE /api/v1/subscriptions` - Cancel subscription
- `GET /api/v1/donate` - Get donations URL
- `GET /health` - Health check

### Test Data

The server includes pre-configured test products and offers for testing various scenarios.

## 🐳 Docker

Run the complete testing environment with Docker:

```bash
docker-compose up
```

This will start:
- Test server on port 8888
- Example client applications
- Web interface for testing

## 📝 Examples

### Basic Client Usage

```python
from lava_top_sdk import LavaClient, LavaClientConfig, Currency

config = LavaClientConfig(
    api_key="test_api_key",
    base_url="http://127.0.0.1:8888",
    env="sandbox"
)

client = LavaClient(config)

# Get products
products = client.get_products()
print(f"Found {len(products)} products")

# Create payment
payment = client.create_one_time_payment(
    email="test@example.com",
    offer_id="offer-uuid-1",
    currency=Currency.RUB
)
print(f"Payment URL: {payment.paymentUrl}")
```

### Webhook Handling

```python
from fastapi import FastAPI, Request

app = FastAPI()

@app.post("/webhook")
async def handle_webhook(request: Request):
    body = await request.body()
    signature = request.headers.get("signature")
    
    # Verify and parse webhook
    if client.verify_webhook_signature(body.decode(), signature):
        webhook = client.parse_webhook(await request.json())
        print(f"Webhook event: {webhook.eventType}")
    
    return {"status": "ok"}
```

## 🔧 Configuration

### Environment Variables

```bash
export LAVA_API_KEY="test_api_key"
export LAVA_BASE_URL="http://127.0.0.1:8888"
export LAVA_ENV="sandbox"
```

### Config File (config.json)

```json
{
  "api_key": "test_api_key",
  "base_url": "http://127.0.0.1:8888",
  "env": "sandbox",
  "webhook_secret_key": "test_webhook_secret",
  "timeout": 30
}
```

## 🧪 Testing

Run integration tests against the test server:

```bash
# Start test server first
python test_server.py &

# Run integration tests
python examples/integration_test.py
```

## 📚 More Information

- [LavaTop API Documentation](https://gate.lava.top/docs)
- [Python SDK Documentation](../lava_public_api_sdk_python/README.md)
- [LavaTop Official Website](https://lava.top)

1. Set environment variables:
```bash
export LAVA_API_KEY="your-real-api-key"
export LAVA_BASE_URL="https://gate.lava.top"  # or sandbox URL
```

2. Run examples:
```bash
python examples/real_api_test.py
```
