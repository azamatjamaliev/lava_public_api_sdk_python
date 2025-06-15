import pytest
from unittest.mock import Mock, patch
from lava_top_sdk import LavaClient, LavaClientConfig, LogLevel, APIError


@pytest.fixture
def client():
    config = LavaClientConfig(
        api_key="test_api_key",
        env="sandbox",
        logging_level=LogLevel.DEBUG,
    )
    return LavaClient(config)


@pytest.fixture
def mock_products_response():
    return {
        "items": [
            {
                "id": "prod_123",
                "title": "Test Product",
                "description": "A test product",
                "type": "COURSE",
                "offers": [
                    {
                        "id": "offer_456",
                        "name": "Basic Plan",
                        "description": "Basic access",
                        "prices": [
                            {
                                "amount": 1000.0,
                                "currency": "RUB",
                                "periodicity": "ONE_TIME",
                            }
                        ],
                    }
                ],
            }
        ],
        "nextPage": None,
    }


@pytest.fixture
def mock_product_response():
    return {
        "id": "prod_123",
        "title": "Test Product",
        "description": "A test product",
        "type": "COURSE",
        "offers": [
            {
                "id": "offer_456",
                "name": "Basic Plan",
                "description": "Basic access",
                "prices": [
                    {"amount": 1000.0, "currency": "RUB", "periodicity": "ONE_TIME"}
                ],
            }
        ],
    }


@pytest.fixture
def mock_donate_response():
    return {"url": "https://app.lava.top/alias?donate=open"}


class TestProductMethods:
    """Test product-related methods"""

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_products_success(self, mock_request, client, mock_products_response):
        """Test successful products retrieval"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_products_response
        mock_request.return_value = mock_response

        products = client.get_products()

        assert len(products) == 1
        assert products[0].id == "prod_123"
        assert products[0].title == "Test Product"
        assert products[0].type == "COURSE"
        assert len(products[0].offers) == 1

        # Verify request was made correctly
        mock_request.assert_called_once()
        args, kwargs = mock_request.call_args
        assert kwargs["method"] == "GET"
        assert "/api/v2/products" in kwargs["url"]

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_products_with_filters(
        self, mock_request, client, mock_products_response
    ):
        """Test products retrieval with filters"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_products_response
        mock_request.return_value = mock_response

        from lava_top_sdk.types_custom import FeedItemType, ProductType, FeedVisibility

        products = client.get_products(
            before_created_at="2023-01-01T00:00:00Z",
            content_categories=FeedItemType.PRODUCT,
            product_types=ProductType.COURSE,
            feed_visibility=FeedVisibility.ALL,
            show_all_subscription_periods=True,
        )

        assert len(products) == 1

        # Verify parameters were passed correctly
        args, kwargs = mock_request.call_args
        assert kwargs["params"]["feedVisibility"] == "ALL"
        assert kwargs["params"]["beforeCreatedAt"] == "2023-01-01T00:00:00Z"
        assert kwargs["params"]["contentCategories"] == "PRODUCT"
        assert kwargs["params"]["productTypes"] == "COURSE"
        assert kwargs["params"]["showAllSubscriptionPeriods"] == "true"

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_product_success(self, mock_request, client, mock_product_response):
        """Test successful product retrieval by ID"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_product_response
        mock_request.return_value = mock_response

        product = client.get_product("prod_123")

        assert product.id == "prod_123"
        assert product.title == "Test Product"
        assert product.type == "COURSE"

        # Verify request was made correctly
        mock_request.assert_called_once()
        args, kwargs = mock_request.call_args
        assert kwargs["method"] == "GET"
        assert "/api/v2/products/prod_123" in kwargs["url"]

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_product_not_found(self, mock_request, client):
        """Test product not found error"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = Exception("Not found")
        mock_request.return_value = mock_response

        with pytest.raises(APIError):
            client.get_product("nonexistent_product")

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_donations_url_success(
        self, mock_request, client, mock_donate_response
    ):
        """Test successful donations URL retrieval"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_donate_response
        mock_request.return_value = mock_response

        donate = client.get_donations_url()

        assert donate.url == "https://app.lava.top/alias?donate=open"

        # Verify request was made correctly
        mock_request.assert_called_once()
        args, kwargs = mock_request.call_args
        assert kwargs["method"] == "GET"
        assert "/api/v1/donate" in kwargs["url"]

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_get_sales_by_product_id_success(self, mock_request, client):
        """Test getting sales by product ID"""
        product_id = "product-123"
        mock_response = {
            "items": [
                {
                    "id": "sale-1",
                    "contractId": "contract-1",
                    "amount": 100,
                    "currency": "RUB",
                    "status": "completed",
                    "createdAt": "2024-01-01T00:00:00Z",
                }
            ],
            "total": 1,
            "page": 1,
            "perPage": 10,
        }

        with patch.object(client, "_make_request", return_value=mock_response):
            result = client.get_sales_by_product_id(product_id, page=1, per_page=10)

            assert result["total"] == 1
            assert len(result["items"]) == 1
            assert result["items"][0]["id"] == "sale-1"


class TestEdgeCases:
    """Test edge cases and error scenarios"""

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_empty_products_response(self, mock_request, client):
        """Test handling of empty products response"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"items": [], "nextPage": None}
        mock_request.return_value = mock_response

        products = client.get_products()
        assert len(products) == 0

    @patch("lava_top_sdk.client.requests.Session.request")
    def test_network_error_retry(self, mock_request, client):
        """Test network error retry logic"""
        # First two calls fail, third succeeds
        mock_request.side_effect = [
            Exception("Network error"),
            Exception("Network error"),
            Mock(status_code=200, json=lambda: {"items": []}),
        ]

        # Should succeed after retries
        products = client.get_products()
        assert len(products) == 0
        assert mock_request.call_count == 3

    def test_webhook_verification_no_secret(self, client):
        """Test webhook verification without secret key"""
        with pytest.raises(ValueError, match="Webhook secret is required"):
            client.verify_webhook_signature("payload", "signature")

    def test_subscription_validation_error(self, client):
        """Test subscription with invalid periodicity"""
        from lava_top_sdk.types_custom import Periodicity, Currency

        with pytest.raises(
            ValueError, match="Subscription cannot have ONE_TIME periodicity"
        ):
            client.create_subscription(
                email="test@example.com",
                offer_id="offer_123",
                currency=Currency.RUB,
                periodicity=Periodicity.ONE_TIME,
            )
