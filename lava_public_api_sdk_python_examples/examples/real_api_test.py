"""
Real API Test for LavaTop Python SDK

This script tests the SDK against the real LavaTop API.
Use this for testing with actual API credentials.
"""

import os
import sys

# Add the Python SDK to path
sdk_path = os.path.join(os.path.dirname(__file__), '../../lava_public_api_sdk_python/src')
sys.path.insert(0, sdk_path)

from client import LavaClient, LavaClientConfig
from types_custom import Currency, PaymentMethod, Periodicity, Language, LogLevel


def main():
    """Test against real API"""
    print("🌐 LavaTop Python SDK - Real API Test")
    print("=" * 50)
    
    # Get credentials from environment
    api_key = os.getenv('LAVA_API_KEY')
    base_url = os.getenv('LAVA_BASE_URL', 'https://gate.lava.top')
    env = 'production' if 'gate.lava.top' in base_url else 'sandbox'
    
    if not api_key:
        print("❌ LAVA_API_KEY environment variable is required")
        print("   export LAVA_API_KEY='your-real-api-key'")
        sys.exit(1)
    
    print(f"🔗 Testing against: {base_url}")
    print(f"🔑 Using API key: {api_key[:8]}...")
    
    # Configure client
    config = LavaClientConfig(
        api_key=api_key,
        env=env,
        base_url=base_url,
        logging_level=LogLevel.DEBUG
    )
    
    client = LavaClient(config)
    
    # Test 1: Get products (safe read-only operation)
    print("\n1️⃣  Testing products retrieval...")
    try:
        products = client.get_products()
        print(f"   ✅ Retrieved {len(products)} products")
        
        if products:
            product = products[0]
            print(f"   📦 First product: {product.title}")
            print(f"   🆔 ID: {product.id}")
            
            # Test get specific product
            print(f"\n   📋 Getting details for product: {product.id}")
            detailed_product = client.get_product(product.id)
            print(f"   ✅ Product details retrieved: {detailed_product.title}")
            
    except Exception as e:
        print(f"   ❌ Failed to get products: {e}")
    
    # Test 2: Get donations URL
    print("\n2️⃣  Testing donations URL...")
    try:
        donate = client.get_donations_url()
        print(f"   ✅ Donations URL: {donate.url}")
        
    except Exception as e:
        print(f"   ❌ Failed to get donations URL: {e}")
    
    print("\n" + "=" * 50)
    print("⚠️  Note: Payment/subscription tests skipped for safety")
    print("   Run integration tests against mock server for full testing")
    print("\n✅ Real API connectivity test completed")


if __name__ == "__main__":
    main()
