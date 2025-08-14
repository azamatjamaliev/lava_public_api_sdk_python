#!/usr/bin/env python3
"""
Test runner for LavaTop Python SDK with mock server
This script starts the mock server and runs various tests
"""

import sys
import os
import subprocess
import time
import requests
import threading
from typing import Optional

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


class TestRunner:
    def __init__(self):
        self.server_process: Optional[subprocess.Popen] = None
        self.server_url = "http://127.0.0.1:8888"
        
    def start_server(self):
        """Start mock server in background"""
        print("🚀 Starting mock LavaTop API server...")
        
        self.server_process = subprocess.Popen([
            sys.executable, 
            "test_server.py", 
            "--host", "127.0.0.1", 
            "--port", "8888"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for server to start
        for _ in range(10):
            try:
                response = requests.get(f"{self.server_url}/health", timeout=1)
                if response.status_code == 200:
                    print("✅ Mock server started successfully")
                    return True
            except:
                time.sleep(1)
        
        print("❌ Failed to start mock server")
        return False
    
    def stop_server(self):
        """Stop mock server"""
        if self.server_process:
            print("🛑 Stopping mock server...")
            self.server_process.terminate()
            self.server_process.wait(timeout=5)
            self.server_process = None
    
    def test_sdk_functionality(self):
        """Test main SDK functionality"""
        print("\n🧪 Testing LavaTop Python SDK functionality")
        print("=" * 50)
        
        # Configure client
        config = LavaClientConfig(
            api_key="test_api_key",
            base_url=self.server_url,
            env="sandbox",
            webhook_secret_key="test_webhook_secret",
            logging_level=LogLevel.DEBUG
        )
        
        client = LavaClient(config)
        
        try:
            # Test 1: Get products
            print("\n1. Testing get_products()...")
            products = client.get_products()
            print(f"✅ Found {len(products)} products")
            
            if not products:
                print("❌ No products found")
                return False
                
            product = products[0]
            print(f"   📦 Product: {product.title} (ID: {product.id})")
            
            # Test 2: Get specific product
            print("\n2. Testing get_product()...")
            product_detail = client.get_product(product.id)
            print(f"✅ Product details: {product_detail.title}")
            
            # Test 3: Create one-time payment
            if product.offers:
                offer = product.offers[0]
                print(f"\n3. Testing create_one_time_payment() with offer {offer.id}...")
                
                payment = client.create_one_time_payment(
                    email="test@example.com",
                    offer_id=offer.id,
                    currency=Currency.RUB,
                    payment_method=PaymentMethod.BANK131,
                    buyer_language=Language.RU
                )
                print(f"✅ Payment created: {payment.id}")
                print(f"   💳 Payment URL: {payment.paymentUrl}")
                
                # Test 4: Get invoice details
                print(f"\n4. Testing get_invoice()...")
                invoice = client.get_invoice(payment.id)
                print(f"✅ Invoice status: {invoice.status}")
                
                # Test 5: Create subscription
                print(f"\n5. Testing create_subscription()...")
                subscription = client.create_subscription(
                    email="subscriber@example.com",
                    offer_id=offer.id,
                    currency=Currency.RUB,
                    periodicity=Periodicity.MONTHLY,
                    payment_method=PaymentMethod.BANK131
                )
                print(f"✅ Subscription created: {subscription.id}")
                
                # Test 6: Cancel subscription (will fail in mock, but should not crash)
                print(f"\n6. Testing cancel_subscription()...")
                try:
                    client.cancel_subscription(
                        contract_id=subscription.id,
                        email="subscriber@example.com"
                    )
                    print("✅ Subscription cancelled")
                except APIError as e:
                    print(f"⚠️  Expected error: {e.message}")
            
            # Test 7: Get donations URL
            print(f"\n7. Testing get_donations_url()...")
            donations = client.get_donations_url()
            print(f"✅ Donations URL: {donations.url}")
            
            # Test 8: Webhook verification
            print(f"\n8. Testing webhook signature verification...")
            test_payload = '{"test": "data"}'
            test_signature = "test_signature"
            
            is_valid = client.verify_webhook_signature(test_payload, test_signature)
            print(f"✅ Webhook verification result: {is_valid}")
            
            print(f"\n🎉 All tests completed successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Test failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        try:
            if not self.start_server():
                return False
                
            time.sleep(2)  # Give server time to fully start
            
            success = self.test_sdk_functionality()
            
            return success
            
        finally:
            self.stop_server()


def main():
    print("🧪 LavaTop Python SDK Test Runner")
    print("=" * 50)
    
    runner = TestRunner()
    success = runner.run_all_tests()
    
    if success:
        print("\n✅ All tests passed!")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
