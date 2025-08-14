"""
Example demonstrating the WebhookServer usage

This example shows how to use the WebhookServer class to easily
set up a webhook handling server, similar to the Node.js implementation.
"""

from lava_top_sdk import (
    LavaClient,
    LavaClientConfig,
    WebhookServer,
    LogLevel,
    PurchaseWebhookLog,
)


def handle_payment_success(webhook: PurchaseWebhookLog):
    """Handle successful payment"""
    print(f"💰 Payment successful!")
    print(f"   Contract ID: {webhook.contractId}")
    print(f"   Amount: {webhook.amount} {webhook.currency}")
    print(f"   Customer: {webhook.buyer.email}")
    print(f"   Product: {webhook.product}")


def handle_payment_failed(webhook: PurchaseWebhookLog):
    """Handle failed payment"""
    print(f"❌ Payment failed!")
    print(f"   Contract ID: {webhook.contractId}")
    print(f"   Customer: {webhook.buyer.email}")
    print(f"   Error: {webhook.errorMessage}")


def handle_subscription_success(webhook: PurchaseWebhookLog):
    """Handle successful subscription payment"""
    print(f"🔄 Subscription payment successful!")
    print(f"   Contract ID: {webhook.contractId}")
    print(f"   Parent Contract: {webhook.parentContractId}")
    print(f"   Amount: {webhook.amount} {webhook.currency}")


def handle_subscription_cancelled(webhook: PurchaseWebhookLog):
    """Handle subscription cancellation"""
    print(f"🚫 Subscription cancelled!")
    print(f"   Contract ID: {webhook.contractId}")
    print(f"   Customer: {webhook.buyer.email}")


def main():
    """Main function demonstrating WebhookServer usage"""
    print("=== LavaTop WebhookServer Example ===\n")

    # Initialize client
    config = LavaClientConfig(
        api_key="your-api-key",
        env="sandbox",
        webhook_secret_key="your-webhook-secret",
        logging_level=LogLevel.DEBUG,
    )

    client = LavaClient(config)

    # Create webhook server with event handlers
    server = WebhookServer(
        client=client,
        port=3000,
        host="localhost",
        on_payment_success=handle_payment_success,
        on_payment_failed=handle_payment_failed,
        on_subscription_recurring_payment_success=handle_subscription_success,
        on_subscription_cancelled=handle_subscription_cancelled,
    )

    print("Starting webhook server on http://localhost:3000/webhook")
    print("Press Ctrl+C to stop the server\n")

    try:
        # Start the server (this will block until stopped)
        server.start()
    except KeyboardInterrupt:
        print("\nShutting down webhook server...")
        server.stop()
        print("Webhook server stopped.")


if __name__ == "__main__":
    main()
