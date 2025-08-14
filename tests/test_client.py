import pytest
import requests
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
import json

from lava_top_sdk import (
    LavaClient,
    LavaClientConfig,
    InvoiceRequestDto,
    InvoicePaymentParamsResponse,
    Currency,
    PaymentMethod,
    Periodicity,
    Language,
    LogLevel,
    APIError,
    SubscriptionNotFoundError,
    SubscriptionValidationError,
    WebhookEventType,
    PurchaseWebhookLog,
)


@pytest.fixture
def client_config():
    return LavaClientConfig(
        api_key="test_api_key",
        env="sandbox",
        webhook_secret_key="test_webhook_secret",
        logging_level=LogLevel.DEBUG,
    )


@pytest.fixture
def client(client_config):
    return LavaClient(client_config)


@pytest.fixture
def mock_invoice_response():
    return {
        "id": "inv_123456",
        "status": "new",
        "amountTotal": {"currency": "RUB", "amount": 1000.0},
        "paymentUrl": "https://payment.lava.top/pay/inv_123456",
    }


@pytest.fixture
def mock_webhook_payload():
    return {
        "eventType": "payment.success",
        "product": {"id": "prod_123", "title": "Test Product"},
        "contractId": "contract_123",
        "parentContractId": None,
        "buyer": {"email": "test@example.com"},
        "amount": 1000.0,
        "currency": "RUB",
        "status": "completed",
        "timestamp": "2024-01-01T00:00:00Z",
        "clientUtm": None,
        "errorMessage": None,
    }


class TestLavaClient:
    """Test LavaClient functionality"""

    def test_client_initialization(self, client_config):
        """Test client initialization with config"""
        client = LavaClient(client_config)
        assert client.api_key == "test_api_key"
        assert client.env == "sandbox"
        assert client.base_url == "https://gate.sandbox.lava.top"

    def test_client_initialization_production(self):
        """Test client initialization with production env"""
        config = LavaClientConfig(api_key="test_api_key", env="production")
        client = LavaClient(config)
        assert client.base_url == "https://gate.lava.top"

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_create_one_time_payment_success(
        self, mock_request, client, mock_invoice_response
    ):
        """Test successful one-time payment creation"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_invoice_response
        mock_response.raise_for_status = Mock()
        mock_request.return_value = mock_response

        result = client.create_one_time_payment(
            email="test@example.com",
            offer_id="offer_123",
            currency=Currency.RUB,
            payment_method=PaymentMethod.BANK131,
        )

        assert isinstance(result, InvoicePaymentParamsResponse)
        assert result.id == "inv_123456"
        assert result.paymentUrl == "https://payment.lava.top/pay/inv_123456"

        # Verify request was made correctly
        mock_request.assert_called_once()
        call_args = mock_request.call_args
        assert call_args[1]["method"] == "POST"
        assert "/api/v2/invoice" in call_args[1]["url"]

        # Check request data
        request_data = call_args[1]["json"]
        assert request_data["email"] == "test@example.com"
        assert request_data["offerId"] == "offer_123"
        assert request_data["currency"] == "RUB"
        assert request_data["periodicity"] == "ONE_TIME"
        assert request_data["paymentMethod"] == "BANK131"

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_create_subscription_success(
        self, mock_request, client, mock_invoice_response
    ):
        """Test successful subscription creation"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_invoice_response
        mock_response.raise_for_status = Mock()
        mock_request.return_value = mock_response

        result = client.create_subscription(
            email="test@example.com",
            offer_id="offer_123",
            currency=Currency.RUB,
            periodicity=Periodicity.MONTHLY,
            payment_method=PaymentMethod.BANK131,
            utm_source="google",
            utm_campaign="test_campaign",
        )

        assert isinstance(result, InvoicePaymentParamsResponse)
        assert result.id == "inv_123456"

        # Check UTM parameters were included
        request_data = mock_request.call_args[1]["json"]
        assert request_data["clientUtm"]["utm_source"] == "google"
        assert request_data["clientUtm"]["utm_campaign"] == "test_campaign"
        assert request_data["periodicity"] == "MONTHLY"

    def test_create_subscription_invalid_periodicity(self, client):
        """Test subscription creation with invalid periodicity"""
        with pytest.raises(
            ValueError, match="Subscription cannot have ONE_TIME periodicity"
        ):
            client.create_subscription(
                email="test@example.com",
                offer_id="offer_123",
                currency=Currency.RUB,
                periodicity=Periodicity.ONE_TIME,
            )

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_cancel_subscription_success(self, mock_request, client):
        """Test successful subscription cancellation"""
        mock_response = Mock()
        mock_response.status_code = 204
        mock_response.json.return_value = {}
        mock_request.return_value = mock_response

        # Should not raise any exception
        client.cancel_subscription(contract_id="contract_123", email="test@example.com")

        # Verify request was made correctly
        mock_request.assert_called_once()
        call_args = mock_request.call_args
        assert call_args[1]["method"] == "DELETE"
        assert "/api/v1/subscriptions" in call_args[1]["url"]
        assert call_args[1]["params"]["contractId"] == "contract_123"
        assert call_args[1]["params"]["email"] == "test@example.com"

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_invoice_success(self, mock_request, client):
        """Test getting invoice details"""
        mock_invoice_details = {
            "id": "inv_123456",
            "type": "ONE_TIME",
            "datetime": "2024-01-01T00:00:00Z",
            "status": "completed",
            "receipt": {"amount": 1000.0, "currency": "RUB", "fee": 50.0},
            "buyer": {"email": "test@example.com", "cardMask": "**** 1234"},
            "product": {"name": "Test Product", "offer": "Test Offer"},
        }

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_invoice_details
        mock_response.raise_for_status = Mock()
        mock_request.return_value = mock_response

        result = client.get_invoice("inv_123456")

        assert result.id == "inv_123456"
        assert result.buyer.email == "test@example.com"
        assert result.receipt.amount == 1000.0

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_api_error_handling(self, mock_request, client):
        """Test API error handling"""
        # Mock a failed response scenario
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.headers = {"content-type": "application/json"}
        mock_response.json.return_value = {
            "error": "Invalid offer ID",
            "details": {"offerId": "Offer not found"},
            "timestamp": "2024-01-01T00:00:00Z",
        }
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            "400 Client Error"
        )
        mock_request.return_value = mock_response

        # Test that the client handles errors correctly
        with pytest.raises(APIError):
            client.create_one_time_payment(
                email="test@example.com",
                offer_id="invalid_offer",
                currency=Currency.RUB,
            )

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_retry_logic(self, mock_request, client):
        """Test retry logic on temporary failures"""
        # Test that retry logic is implemented (simplified test)
        # First call fails, but we'll just check the method exists and handles errors
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.headers = {"content-type": "application/json"}
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            "500 Server Error"
        )
        mock_request.return_value = mock_response

        with pytest.raises(APIError):
            client._make_request("GET", "/test")

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_product_success(self, mock_request, client):
        """Test get product by ID"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "id": "product-123",
            "title": "Test Product",
            "description": "Test description",
            "type": "DIGITAL_PRODUCT",
            "offers": [],
        }
        mock_request.return_value = mock_response

        product = client.get_product("product-123")

        assert product.id == "product-123"
        assert product.title == "Test Product"
        # Verify the URL endpoint was called correctly
        args, kwargs = mock_request.call_args
        assert kwargs["method"] == "GET"
        assert "/api/v2/products/product-123" in kwargs["url"]

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_products_success(self, mock_request, client):
        """Test get products list"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "items": [
                {
                    "id": "product-1",
                    "title": "Product 1",
                    "type": "DIGITAL_PRODUCT",
                    "offers": [],
                }
            ]
        }
        mock_request.return_value = mock_response

        products = client.get_products()

        assert len(products) == 1
        assert products[0].id == "product-1"
        mock_request.assert_called_once()

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_donations_url_success(self, mock_request, client):
        """Test get donations URL"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "url": "https://app.lava.top/alias?donate=open"
        }
        mock_request.return_value = mock_response

        donate_response = client.get_donations_url()

        assert donate_response.url == "https://app.lava.top/alias?donate=open"
        # Verify the URL endpoint was called correctly
        args, kwargs = mock_request.call_args
        assert kwargs["method"] == "GET"
        assert "/api/v1/donate" in kwargs["url"]


class TestWebhookHandling:
    """Test webhook signature verification and parsing"""

    def test_webhook_signature_verification_success(self, client):
        """Test successful webhook signature verification"""
        payload = '{"test": "data"}'

        # Generate expected signature
        import hmac
        import hashlib

        expected_signature = hmac.new(
            "test_webhook_secret".encode(), payload.encode(), hashlib.sha256
        ).hexdigest()

        result = client.verify_webhook_signature(payload, expected_signature)
        assert result is True

    def test_webhook_signature_verification_failure(self, client):
        """Test webhook signature verification failure"""
        payload = '{"test": "data"}'
        invalid_signature = "invalid_signature"

        result = client.verify_webhook_signature(payload, invalid_signature)
        assert result is False

    def test_webhook_parsing(self, client, mock_webhook_payload):
        """Test webhook payload parsing"""
        webhook = client.parse_webhook(mock_webhook_payload)

        assert isinstance(webhook, PurchaseWebhookLog)
        assert webhook.eventType == WebhookEventType.PAYMENT_SUCCESS
        assert webhook.contractId == "contract_123"
        assert webhook.buyer.email == "test@example.com"
        assert webhook.amount == 1000.0
        assert webhook.currency == Currency.RUB


class TestConfiguration:
    """Test different configuration methods"""

    def test_config_from_parameters(self):
        """Test configuration from parameters"""
        config = LavaClientConfig(api_key="test_key", env="sandbox", timeout=60)

        client = LavaClient(config)
        assert client.api_key == "test_key"
        assert client.env == "sandbox"
        assert client.timeout == 60

    @patch.dict(
        "os.environ", {"LAVA_API_KEY": "env_test_key", "LAVA_ENV": "production"}
    )
    def test_config_from_env_vars(self):
        """Test configuration from environment variables"""
        from lava_top_sdk.config import Configuration

        config = Configuration()
        assert config.get_api_key() == "env_test_key"
        assert config.get_env() == "production"

    def test_missing_api_key_error(self):
        """Test error when API key is missing"""
        with pytest.raises(ValueError, match="API key cannot be empty"):
            LavaClientConfig(api_key="")


if __name__ == "__main__":
    pytest.main([__file__])
