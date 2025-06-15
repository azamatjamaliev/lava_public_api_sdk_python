#!/usr/bin/env python3
"""
Basic client usage example for LavaTop Python SDK
Demonstrates core functionality with test server
"""

import sys
import os

# Add parent directory to path to import SDK
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../lava_public_api_sdk_python/src'))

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


def main():
    print("🚀 LavaTop Python SDK - Basic Usage Example")
    print("=" * 50)
    
    # Configure client for test server
    config = LavaClientConfig(
        api_key="test_api_key",
        base_url="http://127.0.0.1:8888",
        env="sandbox",
        webhook_secret_key="test_webhook_secret",
        logging_level=LogLevel.INFO
    )
    
    client = LavaClient(config)
    
    try:
        # 1. Get products
        print("\\n1. Fetching products...")
        products = client.get_products()
        print(f"✅ Found {len(products)} products")
        
        if products:
            product = products[0]
            print(f"   📦 Product: {product.title} (ID: {product.id})")
            
            if product.offers:
                offer = product.offers[0]
                print(f"   💰 Offer: {offer.name} (ID: {offer.id})")
                
                if offer.prices:
                    price = offer.prices[0]
                    print(f"   💵 Price: {price.amount} {price.currency.value}")
                    
                    # 2. Create one-time payment
                    print("\\n2. Creating one-time payment...")
                    payment = client.create_one_time_payment(
                        email="test@example.com",
                        offer_id=offer.id,
                        currency=price.currency,
                        payment_method=PaymentMethod.BANK131,
                        buyer_language=Language.RU,
                        utm_source="test",
                        utm_campaign="basic_example"
                    )
                    
                    print(f"✅ Payment created: {payment.id}")
                    print(f"   🔗 Payment URL: {payment.paymentUrl}")
                    print(f"   💰 Amount: {payment.amountTotal.amount} {payment.amountTotal.currency.value}")
                    
                    # 3. Get invoice details
                    print("\\n3. Fetching invoice details...")
                    invoice = client.get_invoice(payment.id)
                    print(f"✅ Invoice retrieved: {invoice.id}")
                    print(f"   📧 Buyer: {invoice.buyer.email}")
                    print(f"   💳 Card: {invoice.buyer.cardMask}")
                    print(f"   📦 Product: {invoice.product.name}")
                    
                    # 4. Create subscription
                    print("\\n4. Creating subscription...")
                    subscription = client.create_subscription(
                        email="subscriber@example.com",
                        offer_id=offer.id,
                        currency=price.currency,
                        periodicity=Periodicity.MONTHLY,
                        payment_method=PaymentMethod.BANK131,
                        buyer_language=Language.RU
                    )
                    
                    print(f"✅ Subscription created: {subscription.id}")
                    print(f"   🔗 Payment URL: {subscription.paymentUrl}")
        
        # 5. Get specific product
        print("\\n5. Getting specific product...")
        specific_product = client.get_product("836b9fc5-7ae9-4a27-9642-592bc44072b7")
        print(f"✅ Product retrieved: {specific_product.title}")
        
        # 6. Cancel subscription
        print("\\n6. Cancelling test subscription...")
        client.cancel_subscription("sub-test-123", "test@example.com")
        print("✅ Subscription cancelled successfully")
        
        # 7. Get donations URL
        print("\\n7. Getting donations URL...")
        donate_response = client.get_donations_url()
        print(f"✅ Donations URL: {donate_response.url}")
        
        # 8. Test webhook functionality
        print("\\n8. Testing webhook functionality...")
        payload = '{"eventType":"payment.success","contractId":"test123"}'
        secret = "test_webhook_secret"
        
        import hmac
        import hashlib
        signature = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
        
        is_valid = client.verify_webhook_signature(payload, signature, secret)
        print(f"✅ Webhook signature verification: {'Valid' if is_valid else 'Invalid'}")
        
        webhook_data = {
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
                "utm_content": None
            },
            "errorMessage": None
        }
        
        webhook = client.parse_webhook(webhook_data)
        print(f"✅ Webhook parsed: {webhook.eventType.value} for contract {webhook.contractId}")
        
        print("\\n" + "=" * 50)
        print("🎉 All operations completed successfully!")
        print("💡 Test server is working correctly with the Python SDK")
        
    except APIError as e:
        print(f"❌ API Error: {e.message}")
        if e.details:
            print(f"   Details: {e.details}")
        return 1
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
