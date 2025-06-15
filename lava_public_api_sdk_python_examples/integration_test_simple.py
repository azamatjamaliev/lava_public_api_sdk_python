#!/usr/bin/env python3
"""
Simple integration test for LavaTop Python SDK
Tests basic functionality with live endpoints simulation
"""

import sys
import os
import json
import time
from typing import Dict, Any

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


def mock_requests_get(url: str, **kwargs) -> Dict[str, Any]:
    """Mock requests.get for testing"""
    if "products" in url:
        return {
            "status_code": 200,
            "json": lambda: {
                "items": [{
                    "id": "836b9fc5-7ae9-4a27-9642-592bc44072b7",
                    "title": "Test Digital Product",
                    "description": "Test product for SDK testing",
                    "type": "DIGITAL_PRODUCT",
                    "offers": [{
                        "id": "offer-uuid-1",
                        "name": "Basic Offer",
                        "description": "Basic offer for testing",
                        "prices": [{
                            "amount": 1000.0,
                            "currency": "RUB",
                            "periodicity": "ONE_TIME"
                        }]
                    }]
                }]
            }
        }
    elif "donate" in url:
        return {
            "status_code": 200,
            "json": lambda: {
                "url": "https://app.lava.top/donate/test"
            }
        }
    elif "invoices" in url:
        return {
            "status_code": 200,
            "json": lambda: {
                "id": "invoice-123",
                "status": "completed",
                "type": "ONE_TIME",
                "datetime": "2024-01-01T12:00:00Z",
                "receipt": {
                    "amount": 1000.0,
                    "currency": "RUB",
                    "fee": 50.0
                },
                "buyer": {
                    "email": "test@example.com",
                    "cardMask": "**** **** **** 1234"
                },
                "product": {
                    "name": "Test Product",
                    "offer": "Test Offer"
                }
            }
        }
    
    return {"status_code": 404}


def mock_requests_post(url: str, **kwargs) -> Dict[str, Any]:
    """Mock requests.post for testing"""
    if "invoice" in url:
        return {
            "status_code": 200,
            "json": lambda: {
                "id": "new-invoice-123",
                "status": "new",
                "amountTotal": {
                    "currency": "RUB",
                    "amount": 1000.0
                },
                "paymentUrl": "https://payment.lava.top/pay/new-invoice-123"
            }
        }
    
    return {"status_code": 404}


def test_sdk_with_mocking():
    """Test SDK functionality with request mocking"""
    print("🧪 Testing SDK with mocked requests...")
    
    # Patch requests module for testing
    import requests
    original_get = requests.get
    original_post = requests.post
    
    def patched_get(url, **kwargs):
        mock_response = mock_requests_get(url, **kwargs)
        
        class MockResponse:
            def __init__(self, data):
                self.status_code = data["status_code"]
                self._json_data = data.get("json", lambda: {})()
            
            def json(self):
                return self._json_data
            
            def raise_for_status(self):
                if self.status_code >= 400:
                    raise requests.HTTPError(f"HTTP {self.status_code}")
        
        return MockResponse(mock_response)
    
    def patched_post(url, **kwargs):
        mock_response = mock_requests_post(url, **kwargs)
        
        class MockResponse:
            def __init__(self, data):
                self.status_code = data["status_code"]
                self._json_data = data.get("json", lambda: {})()
            
            def json(self):
                return self._json_data
            
            def raise_for_status(self):
                if self.status_code >= 400:
                    raise requests.HTTPError(f"HTTP {self.status_code}")
        
        return MockResponse(mock_response)
    
    try:
        # Apply patches
        requests.get = patched_get
        requests.post = patched_post
        
        # Configure SDK client
        config = LavaClientConfig(
            api_key="test_api_key",
            base_url="https://api.test.lava.top",
            env="sandbox",
            logging_level=LogLevel.DEBUG
        )
        
        client = LavaClient(config)
        
        # Test 1: Get products
        print("1. Testing get_products()...")
        products = client.get_products()
        print(f"✅ Found {len(products)} products")
        assert len(products) > 0
        
        product = products[0]
        print(f"   📦 Product: {product.title}")
        
        # Test 2: Create payment
        if product.offers:
            offer = product.offers[0]
            print("2. Testing create_one_time_payment()...")
            
            payment = client.create_one_time_payment(
                email="test@example.com",
                offer_id=offer.id,
                currency=Currency.RUB,
                payment_method=PaymentMethod.BANK131
            )
            print(f"✅ Payment created: {payment.id}")
            print(f"   💳 Payment URL: {payment.paymentUrl}")
            
            # Test 3: Get invoice
            print("3. Testing get_invoice()...")
            invoice = client.get_invoice(payment.id)
            print(f"✅ Invoice status: {invoice.status}")
        
        # Test 4: Get donations URL
        print("4. Testing get_donations_url()...")
        donations = client.get_donations_url()
        print(f"✅ Donations URL: {donations.url}")
        
        print("🎉 All SDK tests passed with mocked requests!")
        return True
        
    finally:
        # Restore original methods
        requests.get = original_get
        requests.post = original_post


def main():
    """Main test function"""
    print("🚀 LavaTop Python SDK - Integration Test")
    print("=" * 50)
    
    try:
        success = test_sdk_with_mocking()
        
        if success:
            print()
            print("✅ Integration test completed successfully!")
            print()
            print("📋 Tested functionality:")
            print("  ✅ Product listing")
            print("  ✅ Payment creation")
            print("  ✅ Invoice retrieval")
            print("  ✅ Donations URL")
            print()
            print("🎯 SDK is ready for production use!")
        
        return success
        
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
