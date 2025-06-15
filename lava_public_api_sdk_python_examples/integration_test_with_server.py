#!/usr/bin/env python3
"""
Integration test for LavaTop Python SDK with mock server
Tests all main SDK functionality against running mock server
"""

import sys
import os

# Add SDK to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../lava_public_api_sdk_python/src'))

from lava_top_sdk import (
    LavaClient,
    LavaClientConfig,
    Currency,
    PaymentMethod,
    Periodicity,
    Language,
    LogLevel,
    APIError
)


def test_with_mock_server():
    """Test SDK against mock server running on localhost:8888"""
    print("🧪 Testing LavaTop Python SDK with Mock Server")
    print("=" * 50)
    
    # Configure client to use local mock server
    config = LavaClientConfig(
        api_key="test_api_key",
        base_url="http://127.0.0.1:8888",
        env="sandbox",
        webhook_secret_key="test_webhook_secret",
        logging_level=LogLevel.INFO
    )
    
    client = LavaClient(config)
    
    try:
        # 1. Test getting products
        print("\\n1. Testing get_products()...")
        products = client.get_products()
        print(f"✅ Found {len(products)} products")
        
        # 2. Test creating one-time payment
        print("\\n2. Testing create_one_time_payment()...")
        payment = client.create_one_time_payment(
            email="customer@example.com",
            offer_id="test-offer-id",
            currency=Currency.RUB,
            payment_method=PaymentMethod.BANK131,
            buyer_language=Language.RU
        )
        print(f"✅ Payment created: {payment.id}")
        print(f"   Payment URL: {payment.paymentUrl}")
        
        # 3. Test creating subscription
        print("\\n3. Testing create_subscription()...")
        subscription = client.create_subscription(
            email="subscriber@example.com",
            offer_id="test-offer-id",
            currency=Currency.RUB,
            periodicity=Periodicity.MONTHLY,
            payment_method=PaymentMethod.BANK131
        )
        print(f"✅ Subscription created: {subscription.id}")
        
        # 4. Test getting invoice details
        print("\\n4. Testing get_invoice()...")
        invoice = client.get_invoice(payment.id)
        print(f"✅ Invoice retrieved: {invoice.id}")
        print(f"   Status: {invoice.status}")
        
        # 5. Test getting specific product
        if products and len(products) > 0:
            print("\\n5. Testing get_product()...")
            product = client.get_product(products[0].id)
            print(f"✅ Product retrieved: {product.title}")
        
        # 6. Test getting donations URL
        print("\\n6. Testing get_donations_url()...")
        donations = client.get_donations_url()
        print(f"✅ Donations URL: {donations.url}")
        
        print("\\n🎉 All tests passed! SDK works correctly with mock server.")
        return True
        
    except APIError as e:
        print(f"❌ API Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    success = test_with_mock_server()
    sys.exit(0 if success else 1)
