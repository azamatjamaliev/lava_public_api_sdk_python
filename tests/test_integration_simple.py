"""
Simplified integration tests for LavaTop Python SDK
Uses simple HTTP mock server (no external dependencies)
"""

import pytest
import subprocess
import sys
import time
import urllib.request
from lava_top_sdk import (
    LavaClient,
    LavaClientConfig,
    Currency,
    PaymentMethod,
    Periodicity,
    Language,
    LogLevel,
    APIError,
)


def is_server_running(url: str, timeout: int = 5) -> bool:
    """Check if server is running"""
    try:
        response = urllib.request.urlopen(f"{url}/health", timeout=timeout)
        return response.status == 200
    except:
        return False


@pytest.fixture(scope="session")
def mock_server():
    """Start simple mock server for tests"""
    server_url = "http://127.0.0.1:8888"

    # Check if server is already running
    if is_server_running(server_url):
        print(f"✅ Mock server already running at {server_url}")
        yield server_url
        return

    # Start server
    process = None
    try:
        print("🚀 Starting mock server...")
        process = subprocess.Popen(
            [
                sys.executable,
                "simple_mock_server.py",
                "--host",
                "127.0.0.1",
                "--port",
                "8888",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        # Wait for server to start
        for i in range(30):  # Wait up to 30 seconds
            if is_server_running(server_url):
                print(f"✅ Mock server started at {server_url}")
                break
            time.sleep(1)
        else:
            if process.poll() is not None:
                stdout, stderr = process.communicate()
                print(f"❌ Server process exited: {stderr.decode()}")
            raise Exception("Mock server failed to start within 30 seconds")

        yield server_url

    finally:
        if process:
            print("🛑 Stopping mock server...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


@pytest.fixture
def test_client(mock_server):
    """Create test client configured for mock server"""
    config = LavaClientConfig(
        api_key="test_api_key",
        env="sandbox",
        base_url=mock_server,
        webhook_secret_key="test_webhook_secret",
        logging_level=LogLevel.INFO,
        timeout=10,
        max_retries=1,
    )

    return LavaClient(config)


# Core API Tests


def test_get_products_simple(test_client):
    """Test getting products from mock server"""
    products = test_client.get_products()

    assert isinstance(products, list)
    assert len(products) > 0

    product = products[0]
    assert hasattr(product, "id")
    assert hasattr(product, "title")
    assert hasattr(product, "type")
    assert product.id == "836b9fc5-7ae9-4a27-9642-592bc44072b7"
    assert product.title == "Test Digital Product"


def test_get_product_by_id_simple(test_client):
    """Test getting specific product by ID"""
    product_id = "836b9fc5-7ae9-4a27-9642-592bc44072b7"

    product = test_client.get_product(product_id)

    assert product.id == product_id
    assert product.title == "Test Digital Product"


def test_get_product_not_found_simple(test_client):
    """Test getting non-existent product"""
    with pytest.raises(APIError):
        test_client.get_product("non-existent-id")


def test_create_one_time_payment_simple(test_client):
    """Test creating one-time payment"""
    payment = test_client.create_one_time_payment(
        email="test@example.com",
        offer_id="offer-uuid-1",
        currency=Currency.RUB,
        payment_method=PaymentMethod.BANK131,
    )

    assert payment.id is not None
    assert payment.status.value == "new"
    assert payment.amountTotal.currency == Currency.RUB
    assert payment.amountTotal.amount == 1000.0
    assert payment.paymentUrl.startswith("https://payment.lava.top/pay/")


def test_create_subscription_simple(test_client):
    """Test creating subscription"""
    subscription = test_client.create_subscription(
        email="subscriber@example.com",
        offer_id="offer-uuid-1",
        currency=Currency.RUB,
        periodicity=Periodicity.MONTHLY,
        payment_method=PaymentMethod.BANK131,
    )

    assert subscription.id is not None
    assert subscription.status.value == "new"
    assert subscription.amountTotal.currency == Currency.RUB


def test_get_invoice_simple(test_client):
    """Test getting invoice details"""
    # First create a payment to get an invoice ID
    payment = test_client.create_one_time_payment(
        email="test@example.com", offer_id="offer-uuid-1", currency=Currency.RUB
    )

    # Get invoice details
    invoice = test_client.get_invoice(payment.id)

    assert invoice.id == payment.id
    assert hasattr(invoice, "receipt")
    assert hasattr(invoice, "buyer")
    assert hasattr(invoice, "product")


def test_cancel_subscription_simple(test_client):
    """Test cancelling subscription"""
    # Use test subscription ID from mock server
    contract_id = "sub-test-123"
    email = "test@example.com"

    # Should not raise any exception
    test_client.cancel_subscription(contract_id, email)


def test_get_donations_url_simple(test_client):
    """Test getting donations URL"""
    donate_response = test_client.get_donations_url()

    assert hasattr(donate_response, "url")
    assert donate_response.url == "https://app.lava.top/alias?donate=open"


def test_unauthorized_request_simple(mock_server):
    """Test request with invalid API key"""
    config = LavaClientConfig(
        api_key="invalid_key", env="sandbox", base_url=mock_server, max_retries=1
    )

    client = LavaClient(config)

    with pytest.raises(APIError):
        client.get_products()


def test_webhook_functionality_simple(test_client):
    """Test webhook signature verification and parsing"""
    payload = '{"eventType":"payment.success","contractId":"test123"}'
    secret = "test_webhook_secret"

    # Generate valid signature
    import hmac
    import hashlib

    signature = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()

    # Test valid signature
    assert test_client.verify_webhook_signature(payload, signature, secret) == True

    # Test invalid signature
    assert (
        test_client.verify_webhook_signature(payload, "invalid_signature", secret)
        == False
    )

    # Test parsing
    webhook_payload = {
        "eventType": "payment.success",
        "product": {"id": "prod123", "title": "Test Product"},
        "contractId": "contract123",
        "parentContractId": None,
        "buyer": {"email": "buyer@example.com"},
        "amount": 1000.0,
        "currency": "RUB",
        "status": "completed",
        "timestamp": "2025-06-15T20:30:00Z",
        "clientUtm": {
            "utm_source": "test",
            "utm_medium": "api",
            "utm_campaign": "test_campaign",
            "utm_term": None,
            "utm_content": None,
        },
        "errorMessage": None,
    }

    webhook = test_client.parse_webhook(webhook_payload)
    assert webhook.eventType.value == "payment.success"
    assert webhook.contractId == "contract123"


if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v", "-s"])
