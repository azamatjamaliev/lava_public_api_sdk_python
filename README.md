# Lava.top API Python Client Library

A Python client library for interacting with the Lava API. This library provides a simple and intuitive interface for creating and managing payments, products, and handling webhooks.

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

You can configure the client in two ways:

1. Using environment variables:
```bash
export LAVA_API_KEY="your_api_key"
export LAVA_API_URL="https://api.lava.com"
```

2. Using a configuration file (config.json):
```json
{
    "api_key": "your_api_key",
    "api_url": "https://api.lava.com",
    "webhook": {
        "url": "https://your-domain.com/webhook",
        "secret": "your_webhook_secret",
        "events": ["payment.completed", "payment.failed"]
    }
}
```

## Basic Usage

```python
from src import LavaClient, PaymentCreateRequest, Product, PaymentMethod

# Initialize client
client = LavaClient()

# Create a product
product = Product(
    id="prod_123",
    name="Premium Subscription",
    description="Monthly premium subscription",
    price=29.99,
    currency="USD"
)

# Create a payment
payment_request = PaymentCreateRequest(
    amount=29.99,
    currency="USD",
    payment_method=PaymentMethod.CARD,
    products=[product],
    metadata={"customer_id": "cust_123"}
)

# Create payment
payment = client.create_payment(payment_request)
print(f"Created payment: {payment.id}")

# Get payment details
payment_details = client.get_payment(payment.id)
print(f"Payment status: {payment_details.status}")

# List recent payments
payments = client.list_payments(limit=5)
print(f"Recent payments: {len(payments)}")
```

## Webhook Server

The library includes a webhook server implementation using FastAPI:

```python
from src import LavaClient, WebhookServer, WebhookEvent

# Initialize client
client = LavaClient()

# Create webhook server
server = WebhookServer(client)

# Register event handlers
@server.on("payment.completed")
def handle_payment_completed(event: WebhookEvent):
    print(f"Payment completed: {event.data['payment_id']}")
    # Add your business logic here

@server.on("payment.failed")
def handle_payment_failed(event: WebhookEvent):
    print(f"Payment failed: {event.data['payment_id']}")
    # Add your business logic here

# Start server
server.run(host="localhost", port=8000)
```

## Available Methods

### Payments

- `create_payment(request: PaymentCreateRequest) -> Payment`
- `get_payment(payment_id: str) -> Payment`
- `update_payment(payment_id: str, request: PaymentUpdateRequest) -> Payment`
- `list_payments(status: Optional[PaymentStatus] = None, limit: int = 10, offset: int = 0) -> List[Payment]`

### Products

- `get_products() -> List[Product]`
- `create_product(product: Product) -> Product`
- `update_product(product_id: str, product: Product) -> Product`
- `delete_product(product_id: str) -> None`

### Webhooks

- `verify_webhook_signature(payload: str, signature: str) -> bool`

## Running Tests

```bash
pytest tests/
```

## Examples

Check the `examples/` directory for more usage examples:

- `basic_usage.py`: Basic client usage
- `webhook_server.py`: Webhook server implementation

## License

MIT