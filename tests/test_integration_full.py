"""
Integration tests for LavaTop Python SDK
Tests SDK against a mock server to ensure full functionality
"""

import pytest
import threading
import time
import requests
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


class TestMockServer:
    """Simple mock server for testing without external dependencies"""

    @staticmethod
    def is_server_running(url: str, timeout: int = 5) -> bool:
        """Check if server is running"""
        try:
            response = requests.get(f"{url}/health", timeout=timeout)
            return response.status_code == 200
        except:
            return False


@pytest.fixture(scope="session")
def mock_server_url():
    """Mock server URL for testing"""
    return "http://localhost:8888"


@pytest.fixture(scope="session")
def test_client(mock_server_url):
    """Create test client configured for mock server"""
    config = LavaClientConfig(
        api_key="test_api_key",
        env="sandbox",
        base_url=mock_server_url,
        webhook_secret_key="test_webhook_secret",
        logging_level=LogLevel.DEBUG,
        timeout=10,
        max_retries=1,
    )

    return LavaClient(config)


@pytest.fixture(scope="session", autouse=True)
def mock_server(mock_server_url):
    """Start mock server for tests"""
    # Check if server is already running
    if TestMockServer.is_server_running(mock_server_url):
        print(f"Mock server already running at {mock_server_url}")
        yield
        return

    # Try to start server
    try:
        import subprocess
        import sys

        port = mock_server_url.split(":")[-1]
        process = subprocess.Popen(
            [sys.executable, "test_server.py", "--host", "127.0.0.1", "--port", port],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        # Wait for server to start
        for _ in range(30):  # Wait up to 30 seconds
            if TestMockServer.is_server_running(mock_server_url):
                print(f"Mock server started at {mock_server_url}")
                break
            time.sleep(1)
        else:
            raise Exception("Mock server failed to start")

        yield

        # Cleanup
        process.terminate()
        process.wait()

    except Exception as e:
        pytest.skip(f"Cannot start mock server: {e}")


# Integration Tests


def test_get_products_integration(test_client):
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

    # Check offers
    assert product.offers is not None
    assert len(product.offers) > 0

    offer = product.offers[0]
    assert hasattr(offer, "id")
    assert hasattr(offer, "prices")
    assert len(offer.prices) > 0

    price = offer.prices[0]
    assert hasattr(price, "amount")
    assert hasattr(price, "currency")
    assert price.amount == 1000.0
    assert price.currency == Currency.RUB


def test_get_product_by_id_integration(test_client):
    """Test getting specific product by ID"""
    product_id = "836b9fc5-7ae9-4a27-9642-592bc44072b7"

    product = test_client.get_product(product_id)

    assert product.id == product_id
    assert product.title == "Test Digital Product"
    assert product.type.value == "DIGITAL_PRODUCT"


def test_get_product_not_found_integration(test_client):
    """Test getting non-existent product"""
    with pytest.raises(APIError) as exc_info:
        test_client.get_product("non-existent-id")

    # Should get 404 error
    assert "Request failed" in str(exc_info.value)


def test_create_one_time_payment_integration(test_client):
    """Test creating one-time payment"""
    payment = test_client.create_one_time_payment(
        email="test@example.com",
        offer_id="offer-uuid-1",
        currency=Currency.RUB,
        payment_method=PaymentMethod.BANK131,
        buyer_language=Language.RU,
        utm_source="test",
        utm_campaign="integration_test",
    )

    assert payment.id is not None
    assert payment.status.value == "new"
    assert payment.amountTotal.currency == Currency.RUB
    assert payment.amountTotal.amount == 1000.0
    assert payment.paymentUrl.startswith("https://payment.lava.top/pay/")


def test_create_subscription_integration(test_client):
    """Test creating subscription"""
    subscription = test_client.create_subscription(
        email="subscriber@example.com",
        offer_id="offer-uuid-1",
        currency=Currency.RUB,
        periodicity=Periodicity.MONTHLY,
        payment_method=PaymentMethod.BANK131,
        buyer_language=Language.RU,
    )

    assert subscription.id is not None
    assert subscription.status.value == "new"
    assert subscription.amountTotal.currency == Currency.RUB
    assert subscription.paymentUrl is not None


def test_get_invoice_integration(test_client):
    """Test getting invoice details"""
    # First create a payment to get an invoice ID
    payment = test_client.create_one_time_payment(
        email="test@example.com", offer_id="offer-uuid-1", currency=Currency.RUB
    )

    # Get invoice details
    invoice = test_client.get_invoice(payment.id)

    assert invoice.id == payment.id
    assert hasattr(invoice, "type")
    assert hasattr(invoice, "datetime")
    assert hasattr(invoice, "receipt")
    assert hasattr(invoice, "buyer")
    assert hasattr(invoice, "product")

    # Check receipt details
    assert invoice.receipt.amount == 1000.0
    assert invoice.receipt.currency == Currency.RUB
    assert invoice.receipt.fee == 50.0

    # Check buyer details
    assert invoice.buyer.email == "test@example.com"
    assert invoice.buyer.cardMask == "**** **** **** 1234"

    # Check product details
    assert invoice.product.name == "Test Product"
    assert invoice.product.offer == "Test Offer"


def test_cancel_subscription_integration(test_client):
    """Test cancelling subscription"""
    # Use test subscription ID from mock server
    contract_id = "sub-test-123"
    email = "test@example.com"

    # Should not raise any exception
    test_client.cancel_subscription(contract_id, email)


def test_cancel_nonexistent_subscription_integration(test_client):
    """Test cancelling non-existent subscription"""
    with pytest.raises(APIError) as exc_info:
        test_client.cancel_subscription("non-existent-id", "test@example.com")

    assert "Request failed" in str(exc_info.value)


def test_get_donations_url_integration(test_client):
    """Test getting donations URL"""
    donate_response = test_client.get_donations_url()

    assert hasattr(donate_response, "url")
    assert donate_response.url == "https://app.lava.top/alias?donate=open"


def test_unauthorized_request_integration():
    """Test request with invalid API key"""
    config = LavaClientConfig(
        api_key="invalid_key",
        env="sandbox",
        base_url="http://localhost:8888",
        max_retries=1,
    )

    client = LavaClient(config)

    with pytest.raises(APIError) as exc_info:
        client.get_products()

    assert "Request failed" in str(exc_info.value)


def test_webhook_signature_verification(test_client):
    """Test webhook signature verification"""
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


def test_webhook_parsing(test_client):
    """Test webhook payload parsing"""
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
    assert webhook.buyer.email == "buyer@example.com"
    assert webhook.amount == 1000.0
    assert webhook.currency == Currency.RUB


# Performance and Error Handling Tests


def test_request_timeout_handling(mock_server_url):
    """Test request timeout handling"""
    config = LavaClientConfig(
        api_key="test_api_key",
        env="sandbox",
        base_url=mock_server_url,
        timeout=0.001,  # Very short timeout
        max_retries=1,
    )

    client = LavaClient(config)

    with pytest.raises(APIError):
        client.get_products()


def test_retry_logic_integration(mock_server_url):
    """Test retry logic with temporary server unavailability"""
    config = LavaClientConfig(
        api_key="test_api_key",
        env="sandbox",
        base_url="http://localhost:9999",  # Non-existent server
        max_retries=2,
        timeout=1,
    )

    client = LavaClient(config)

    start_time = time.time()
    with pytest.raises(APIError):
        client.get_products()
    end_time = time.time()

    # Should have tried multiple times with exponential backoff
    # 2 retries = initial + 1s wait + retry + 2s wait + retry = ~3+ seconds
    assert end_time - start_time >= 3.0


if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v", "-s"])
