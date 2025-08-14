#!/usr/bin/env python3
"""
Webhook handling example for LavaTop Python SDK
Demonstrates how to create a webhook server and handle events
"""

import sys
import os

# Add parent directory to path to import SDK
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../lava_public_api_sdk_python/src'))

from lava_top_sdk import (
    LavaClient,
    LavaClientConfig,
    WebhookEventType,
    LogLevel
)

# Try to import FastAPI (optional)
try:
    from fastapi import FastAPI, Request, HTTPException
    from fastapi.responses import JSONResponse
    import uvicorn
    FASTAPI_AVAILABLE = True
except ImportError:
    FASTAPI_AVAILABLE = False
    print("⚠️  FastAPI not available. Install with: pip install fastapi uvicorn")

import json
import threading
import time


class WebhookHandler:
    """Simple webhook handler for LavaTop events"""
    
    def __init__(self, client: LavaClient):
        self.client = client
        self.events_received = []
    
    def handle_webhook(self, payload: str, signature: str) -> dict:
        """Handle incoming webhook"""
        # Verify signature
        if not self.client.verify_webhook_signature(payload, signature):
            raise ValueError("Invalid webhook signature")
        
        # Parse webhook data
        webhook_data = json.loads(payload)
        webhook = self.client.parse_webhook(webhook_data)
        
        # Store event
        self.events_received.append(webhook)
        
        # Handle different event types
        if webhook.eventType == WebhookEventType.PAYMENT_SUCCESS:
            self._handle_payment_success(webhook)
        elif webhook.eventType == WebhookEventType.PAYMENT_FAILED:
            self._handle_payment_failed(webhook)
        elif webhook.eventType == WebhookEventType.SUBSCRIPTION_CANCELLED:
            self._handle_subscription_cancelled(webhook)
        elif webhook.eventType == WebhookEventType.SUBSCRIPTION_RECURRING_PAYMENT_SUCCESS:
            self._handle_subscription_recurring_success(webhook)
        elif webhook.eventType == WebhookEventType.SUBSCRIPTION_RECURRING_PAYMENT_FAILED:
            self._handle_subscription_recurring_failed(webhook)
        
        return {"status": "ok", "event_type": webhook.eventType.value}
    
    def _handle_payment_success(self, webhook):
        """Handle successful payment"""
        print(f"✅ Payment successful!")
        print(f"   Contract ID: {webhook.contractId}")
        print(f"   Buyer: {webhook.buyer.email}")
        print(f"   Amount: {webhook.amount} {webhook.currency.value}")
        print(f"   Product: {webhook.product['title']}")
        
        # Add your business logic here
        # - Send confirmation email
        # - Grant access to digital product
        # - Update user account
        # - Log transaction
    
    def _handle_payment_failed(self, webhook):
        """Handle failed payment"""
        print(f"❌ Payment failed!")
        print(f"   Contract ID: {webhook.contractId}")
        print(f"   Buyer: {webhook.buyer.email}")
        print(f"   Error: {webhook.errorMessage}")
        
        # Add your business logic here
        # - Send failure notification
        # - Log failed transaction
        # - Retry payment flow
    
    def _handle_subscription_cancelled(self, webhook):
        """Handle subscription cancellation"""
        print(f"🚫 Subscription cancelled!")
        print(f"   Contract ID: {webhook.contractId}")
        print(f"   Buyer: {webhook.buyer.email}")
        
        # Add your business logic here
        # - Revoke access
        # - Send cancellation confirmation
        # - Update subscription status
    
    def _handle_subscription_recurring_success(self, webhook):
        """Handle successful recurring payment"""
        print(f"🔄 Recurring payment successful!")
        print(f"   Contract ID: {webhook.contractId}")
        print(f"   Parent Contract: {webhook.parentContractId}")
        print(f"   Amount: {webhook.amount} {webhook.currency.value}")
        
        # Add your business logic here
        # - Extend subscription period
        # - Send receipt
        # - Update billing records
    
    def _handle_subscription_recurring_failed(self, webhook):
        """Handle failed recurring payment"""
        print(f"🔄❌ Recurring payment failed!")
        print(f"   Contract ID: {webhook.contractId}")
        print(f"   Parent Contract: {webhook.parentContractId}")
        print(f"   Error: {webhook.errorMessage}")
        
        # Add your business logic here
        # - Send payment failure notice
        # - Attempt payment retry
        # - Grace period handling


def create_fastapi_webhook_server(webhook_handler: WebhookHandler) -> FastAPI:
    """Create FastAPI webhook server"""
    app = FastAPI(title="LavaTop Webhook Server", version="1.0.0")
    
    @app.post("/webhook")
    async def handle_webhook(request: Request):
        """Webhook endpoint"""
        try:
            # Get request body and signature
            body = await request.body()
            signature = request.headers.get("signature", "")
            
            # Handle webhook
            result = webhook_handler.handle_webhook(body.decode(), signature)
            
            return JSONResponse(content=result, status_code=200)
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")
    
    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {"status": "healthy", "events_received": len(webhook_handler.events_received)}
    
    @app.get("/events")
    async def get_events():
        """Get received events"""
        return {
            "total_events": len(webhook_handler.events_received),
            "events": [
                {
                    "event_type": event.eventType.value,
                    "contract_id": event.contractId,
                    "amount": event.amount,
                    "timestamp": event.timestamp
                }
                for event in webhook_handler.events_received
            ]
        }
    
    return app


def simulate_webhook_events(webhook_handler: WebhookHandler):
    """Simulate webhook events for demonstration"""
    print("\\n📡 Simulating webhook events...")
    
    # Simulate payment success
    payload_success = json.dumps({
        "eventType": "payment.success",
        "product": {
            "id": "prod123",
            "title": "Test Digital Product"
        },
        "contractId": "contract123",
        "parentContractId": None,
        "buyer": {
            "email": "customer@example.com"
        },
        "amount": 1000.0,
        "currency": "RUB",
        "status": "completed",
        "timestamp": "2025-06-15T20:30:00Z",
        "clientUtm": {
            "utm_source": "website",
            "utm_medium": "organic",
            "utm_campaign": "product_launch",
            "utm_term": None,
            "utm_content": None
        },
        "errorMessage": None
    })
    
    # Generate signature
    import hmac
    import hashlib
    secret = "test_webhook_secret"
    signature = hmac.new(secret.encode(), payload_success.encode(), hashlib.sha256).hexdigest()
    
    # Handle webhook
    result = webhook_handler.handle_webhook(payload_success, signature)
    print(f"✅ Webhook handled: {result}")
    
    time.sleep(1)
    
    # Simulate payment failure
    payload_failed = json.dumps({
        "eventType": "payment.failed",
        "product": {
            "id": "prod123", 
            "title": "Test Digital Product"
        },
        "contractId": "contract124",
        "parentContractId": None,
        "buyer": {
            "email": "customer2@example.com"
        },
        "amount": 1000.0,
        "currency": "RUB",
        "status": "failed",
        "timestamp": "2025-06-15T20:31:00Z",
        "clientUtm": {
            "utm_source": "website",
            "utm_medium": "organic", 
            "utm_campaign": "product_launch",
            "utm_term": None,
            "utm_content": None
        },
        "errorMessage": "Insufficient funds"
    })
    
    signature = hmac.new(secret.encode(), payload_failed.encode(), hashlib.sha256).hexdigest()
    result = webhook_handler.handle_webhook(payload_failed, signature)
    print(f"✅ Webhook handled: {result}")
    
    time.sleep(1)
    
    # Simulate subscription cancellation
    payload_cancelled = json.dumps({
        "eventType": "subscription.cancelled",
        "product": {
            "id": "sub123",
            "title": "Monthly Subscription"
        },
        "contractId": "contract125",
        "parentContractId": "contract120",
        "buyer": {
            "email": "subscriber@example.com"
        },
        "amount": 500.0,
        "currency": "RUB",
        "status": "subscription-cancelled",
        "timestamp": "2025-06-15T20:32:00Z",
        "clientUtm": {
            "utm_source": "email",
            "utm_medium": "newsletter",
            "utm_campaign": "retention",
            "utm_term": None,
            "utm_content": None
        },
        "errorMessage": None
    })
    
    signature = hmac.new(secret.encode(), payload_cancelled.encode(), hashlib.sha256).hexdigest()
    result = webhook_handler.handle_webhook(payload_cancelled, signature)
    print(f"✅ Webhook handled: {result}")


def main():
    print("🔗 LavaTop Python SDK - Webhook Handling Example")
    print("=" * 50)
    
    # Configure client
    config = LavaClientConfig(
        api_key="test_api_key",
        base_url="http://127.0.0.1:8888",
        env="sandbox",
        webhook_secret_key="test_webhook_secret",
        logging_level=LogLevel.INFO
    )
    
    client = LavaClient(config)
    webhook_handler = WebhookHandler(client)
    
    print("📋 Testing webhook functionality...")
    
    # Simulate webhook events
    simulate_webhook_events(webhook_handler)
    
    print(f"\\n📊 Total events processed: {len(webhook_handler.events_received)}")
    
    # Start FastAPI server if available
    if FASTAPI_AVAILABLE:
        print("\\n🚀 Starting FastAPI webhook server...")
        print("💡 Server will run at http://127.0.0.1:8080")
        print("📡 Webhook endpoint: POST http://127.0.0.1:8080/webhook")
        print("💊 Health check: GET http://127.0.0.1:8080/health")
        print("📋 Events list: GET http://127.0.0.1:8080/events")
        print("\\n⚠️  Press Ctrl+C to stop the server")
        
        try:
            app = create_fastapi_webhook_server(webhook_handler)
            uvicorn.run(app, host="127.0.0.1", port=8080, log_level="info")
        except KeyboardInterrupt:
            print("\\n🛑 Server stopped")
    else:
        print("\\n💡 Install FastAPI to run the webhook server:")
        print("   pip install fastapi uvicorn")
    
    return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
