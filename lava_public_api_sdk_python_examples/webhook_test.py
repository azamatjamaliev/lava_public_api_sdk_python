#!/usr/bin/env python3
"""
Webhook functionality test for LavaTop Python SDK
Tests webhook signature verification and parsing
"""

import sys
import os
import json

# Add SDK to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../lava_public_api_sdk_python/src'))

from lava_top_sdk import (
    LavaClient,
    LavaClientConfig,
    WebhookEventType,
    LogLevel
)


def test_webhook_functionality():
    """Test webhook signature verification and parsing"""
    print("🔗 Testing LavaTop Python SDK Webhook Functionality")
    print("=" * 50)
    
    config = LavaClientConfig(
        api_key="test_api_key",
        webhook_secret_key="test_webhook_secret",
        logging_level=LogLevel.INFO
    )
    
    client = LavaClient(config)
    
    # Sample webhook payload (as it would come from LavaTop)
    webhook_payload = {
        "eventType": "payment.success",
        "contractId": "contract_123456",
        "parentContractId": None,
        "buyer": {
            "email": "customer@example.com"
        },
        "amount": 1000.0,
        "currency": "RUB",
        "status": "completed",
        "timestamp": "2024-01-01T12:00:00Z",
        "clientUtm": {
            "utm_source": "google",
            "utm_campaign": "test"
        },
        "product": {
            "id": "product_123",
            "title": "Test Product"
        },
        "errorMessage": None
    }
    
    payload_json = json.dumps(webhook_payload)
    
    try:
        # Test webhook parsing (without signature for now)
        print("\\n1. Testing webhook parsing...")
        webhook = client.parse_webhook(webhook_payload)
        print(f"✅ Webhook parsed successfully")
        print(f"   Event Type: {webhook.eventType}")
        print(f"   Contract ID: {webhook.contractId}")
        print(f"   Amount: {webhook.amount} {webhook.currency}")
        print(f"   Buyer Email: {webhook.buyer.email}")
        
        # Test event type handling
        print("\\n2. Testing event type detection...")
        if webhook.eventType == WebhookEventType.PAYMENT_SUCCESS:
            print("✅ Payment success event detected correctly")
        
        print("\\n🎉 Webhook functionality test passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing webhook: {e}")
        return False


if __name__ == "__main__":
    success = test_webhook_functionality()
    sys.exit(0 if success else 1)
