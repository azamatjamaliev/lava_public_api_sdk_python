"""
Webhook handling example for LavaTop Python SDK

This example demonstrates webhook handling with proper signature verification
and event processing as required by the technical specification.
"""

from fastapi import FastAPI, Request, HTTPException
from typing import Dict, Any
import uvicorn

from lava_top_sdk import (
    LavaClient,
    LavaClientConfig,
    WebhookEventType,
    PurchaseWebhookLog,
    LogLevel,
)

app = FastAPI(title="LavaTop Webhook Handler")

# Initialize client
config = LavaClientConfig(
    api_key="your-api-key",
    webhook_secret_key="your-webhook-secret",
    env="sandbox",
    logging_level=LogLevel.DEBUG,
)

client = LavaClient(config)


@app.post("/webhook")
async def handle_webhook(request: Request):
    """
    Handle LavaTop webhooks with signature verification

    Example implementation as per TZ requirements:
    - Signature verification
    - Event type handling
    - Proper logging
    """
    try:
        # Get raw body and signature
        body = await request.body()
        signature = request.headers.get("signature", "")

        # Verify webhook signature
        if not client.verify_webhook_signature(body.decode(), signature):
            raise HTTPException(status_code=400, detail="Invalid signature")

        # Parse webhook data
        webhook_data = await request.json()
        webhook = client.parse_webhook(webhook_data)

        # Handle different event types
        if webhook.eventType == WebhookEventType.PAYMENT_SUCCESS:
            await handle_payment_success(webhook)

        elif webhook.eventType == WebhookEventType.PAYMENT_FAILED:
            await handle_payment_failed(webhook)

        elif (
            webhook.eventType == WebhookEventType.SUBSCRIPTION_RECURRING_PAYMENT_SUCCESS
        ):
            await handle_subscription_payment_success(webhook)

        elif (
            webhook.eventType == WebhookEventType.SUBSCRIPTION_RECURRING_PAYMENT_FAILED
        ):
            await handle_subscription_payment_failed(webhook)

        elif webhook.eventType == WebhookEventType.SUBSCRIPTION_CANCELLED:
            await handle_subscription_cancelled(webhook)

        else:
            print(f"Unknown event type: {webhook.eventType}")

        return {"status": "ok"}

    except Exception as e:
        print(f"Error processing webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


async def handle_payment_success(webhook: PurchaseWebhookLog):
    """Handle successful payment"""
    print(f"💰 Payment successful!")
    print(f"   Contract ID: {webhook.contractId}")
    print(f"   Amount: {webhook.amount} {webhook.currency}")
    print(f"   Customer: {webhook.buyer.email}")
    print(f"   Product: {webhook.product}")

    # Add your business logic here:
    # - Update user access
    # - Send confirmation email
    # - Update database
    # - etc.


async def handle_payment_failed(webhook: PurchaseWebhookLog):
    """Handle failed payment"""
    print(f"❌ Payment failed!")
    print(f"   Contract ID: {webhook.contractId}")
    print(f"   Customer: {webhook.buyer.email}")
    print(f"   Error: {webhook.errorMessage}")

    # Add your business logic here:
    # - Notify customer
    # - Log for analysis
    # - Retry logic
    # - etc.


async def handle_subscription_payment_success(webhook: PurchaseWebhookLog):
    """Handle successful subscription payment"""
    print(f"🔄 Subscription payment successful!")
    print(f"   Contract ID: {webhook.contractId}")
    print(f"   Parent Contract: {webhook.parentContractId}")
    print(f"   Amount: {webhook.amount} {webhook.currency}")
    print(f"   Customer: {webhook.buyer.email}")

    # Add your business logic here:
    # - Extend subscription
    # - Update billing
    # - Send receipt
    # - etc.


async def handle_subscription_payment_failed(webhook: PurchaseWebhookLog):
    """Handle failed subscription payment"""
    print(f"⚠️ Subscription payment failed!")
    print(f"   Contract ID: {webhook.contractId}")
    print(f"   Parent Contract: {webhook.parentContractId}")
    print(f"   Customer: {webhook.buyer.email}")
    print(f"   Error: {webhook.errorMessage}")

    # Add your business logic here:
    # - Pause subscription
    # - Notify customer
    # - Retry billing
    # - etc.


async def handle_subscription_cancelled(webhook: PurchaseWebhookLog):
    """Handle subscription cancellation"""
    print(f"🚫 Subscription cancelled!")
    print(f"   Contract ID: {webhook.contractId}")
    print(f"   Customer: {webhook.buyer.email}")

    # Add your business logic here:
    # - Revoke access
    # - Send confirmation
    # - Update database
    # - etc.


# Example with Express.js style as shown in TZ
def express_style_example():
    """
    Example in Express.js style as shown in technical specification:

    // TypeScript (Express.js пример)
    app.post('/webhook', (req, res) => {
        const isValid = LavaClient.verifyWebhook(req.body, req.headers['signature']);
        if (!isValid) return res.status(400).send('Invalid signature');
        const event = req.body.event;
        if (event === 'payment.success') {console.log('Платеж успешен:', req.body.data);}
        res.status(200).end();
    });
    """

    @app.post("/webhook-simple")
    async def webhook_simple(request: Request):
        body = await request.body()
        signature = request.headers.get("signature", "")

        # Verify signature
        is_valid = client.verify_webhook_signature(body.decode(), signature)
        if not is_valid:
            raise HTTPException(status_code=400, detail="Invalid signature")

        # Parse event
        webhook_data = await request.json()
        event_type = webhook_data.get("eventType")

        if event_type == "payment.success":
            print("Платеж успешен:", webhook_data)

        return {"status": "ok"}


if __name__ == "__main__":
    print("🚀 Starting LavaTop webhook server...")
    print("📡 Listening on http://localhost:8000/webhook")
    print(
        "🔧 Configure your webhook URL in LavaTop dashboard to: http://your-domain.com/webhook"
    )

    uvicorn.run(app, host="0.0.0.0", port=8000)
