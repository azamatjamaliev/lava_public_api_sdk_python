import pytest
from src.client import LavaClient
from src.types_custom import Product, ProductType, FeedItemType, PaymentCreateRequest, PaymentMethod
import os
import json
import tempfile

@pytest.fixture
def real_client():
    # Load configuration from config.json
    with open("config.json", "r") as f:
        config = json.load(f)
    
    # Create a temporary config file with the correct format
    with tempfile.NamedTemporaryFile(mode="w+", suffix=".json", delete=False) as tmp:
        config_data = {
            "api_key": config["apiKey"],
            "api_url": config["baseURL"],
            "webhook": {
                "url": "https://example.com/webhook",
                "secret": config["webhookSecretKey"],
                "events": ["payment.completed", "payment.failed"]
            },
            "timeout": config["timeout"]
        }
        json.dump(config_data, tmp)
        tmp.flush()
        
        # Create a real client instance with the configuration
        client = LavaClient(config_path=tmp.name)
        
        # Clean up the temporary file after the test
        os.unlink(tmp.name)
        
        return client

def test_get_products_integration(real_client):
    products = real_client.get_products()
    assert isinstance(products, list)
    if products:
        product = products[0]
        assert hasattr(product, 'id')
        assert hasattr(product, 'title')
        assert hasattr(product, 'type')
        assert isinstance(product.type, ProductType)
        if product.offers:
            offer = product.offers[0]
            assert hasattr(offer, 'id')
            assert hasattr(offer, 'prices')
            if offer.prices:
                price = offer.prices[0]
                assert hasattr(price, 'amount')
                assert hasattr(price, 'currency')

def test_create_and_get_payment_integration(real_client):
    # Get products first
    products = real_client.get_products()
    assert len(products) > 0, "No products available for testing"
    
    # Use the first product for testing
    product = products[0]
    assert product.offers is not None and len(product.offers) > 0, "Product has no offers"
    
    # Create a payment with the first offer
    offer = product.offers[0]
    assert offer.prices is not None and len(offer.prices) > 0, "Offer has no prices"
    
    # Use the first price
    price = offer.prices[0]
    
    # Use a test email
    test_email = "azamat@bipstream.online"
    
    # Use periodicity if available
    periodicity = price.periodicity if hasattr(price, 'periodicity') else None
    
    # Use a supported payment method for the currency
    payment_method = PaymentMethod.CARD
    
    # Create a payment
    payment_init = real_client.create_payment(
        PaymentCreateRequest(
            offer_id=offer.id,
            email=test_email,
            amount=price.amount,
            currency=price.currency,
            payment_method=payment_method,
            products=[product],
            metadata={"periodicity": periodicity}
        )
    )
    
    assert payment_init.id is not None
    assert payment_init.status is not None
    assert payment_init.amountTotal is not None
    assert payment_init.paymentUrl.startswith("https://")

def test_list_payments_integration(real_client):
    payments = real_client.list_payments(limit=3)
    assert isinstance(payments, list)
    if payments:
        payment = payments[0]
        assert hasattr(payment, 'id')
        assert hasattr(payment, 'type')
        assert hasattr(payment, 'datetime')
        assert hasattr(payment, 'status')
        assert hasattr(payment, 'receipt')
        assert hasattr(payment.receipt, 'amount')
        assert hasattr(payment.receipt, 'currency')
        assert hasattr(payment.buyer, 'email')
        assert hasattr(payment.product, 'name')
        assert hasattr(payment.product, 'offer') 