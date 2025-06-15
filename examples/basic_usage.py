"""
Basic usage example for LavaTop Python SDK

This example demonstrates:
1. Client initialization with env support (sandbox/production)
2. Creating one-time payment
3. Creating subscription
4. Cancelling subscription
5. Getting invoice details
6. Fetching products
"""

from lava_top_sdk import (
    LavaClient,
    LavaClientConfig,
    Currency,
    PaymentMethod,
    Periodicity,
    Language,
    LogLevel,
    LogFormat,
)


def main():
    # Initialize client with modern configuration (as per TZ requirements)
    config = LavaClientConfig(
        api_key="your-api-key",
        env="sandbox",  # or 'production' as per TZ
        webhook_secret_key="your-webhook-secret",
        logging_level=LogLevel.DEBUG,
        logging_format=LogFormat.JSON,
    )

    client = LavaClient(config)

    print("=== LavaTop Python SDK Example ===\n")

    # 1. Create one-time payment (разовый платеж)
    print("1. Creating one-time payment...")
    try:
        payment = client.create_one_time_payment(
            email="customer@example.com",
            offer_id="836b9fc5-7ae9-4a27-9642-592bc44072b7",  # Replace with real offer ID
            currency=Currency.RUB,
            payment_method=PaymentMethod.BANK131,
            buyer_language=Language.RU,
            utm_source="google",
            utm_medium="cpc",
            utm_campaign="summer_sale",
        )
        print(f"✅ Payment created: {payment.id}")
        print(f"   Payment URL: {payment.paymentUrl}")
        print(
            f"   Amount: {payment.amountTotal.amount} {payment.amountTotal.currency}\n"
        )

        # Get payment details
        print("Getting payment details...")
        payment_details = client.get_invoice(payment.id)
        print(f"✅ Payment status: {payment_details.status}\n")

    except Exception as e:
        print(f"❌ Error creating payment: {e}\n")

    # 2. Create subscription (подписка)
    print("2. Creating subscription...")
    try:
        subscription = client.create_subscription(
            email="subscriber@example.com",
            offer_id="836b9fc5-7ae9-4a27-9642-592bc44072b7",  # Replace with real offer ID
            currency=Currency.RUB,
            periodicity=Periodicity.MONTHLY,
            payment_method=PaymentMethod.BANK131,
            buyer_language=Language.RU,
        )
        print(f"✅ Subscription created: {subscription.id}")
        print(f"   Payment URL: {subscription.paymentUrl}\n")

        # Cancel subscription (отмена подписки)
        print("3. Cancelling subscription...")
        client.cancel_subscription(
            contract_id=subscription.id, email="subscriber@example.com"
        )
        print("✅ Subscription cancelled successfully\n")

    except Exception as e:
        print(f"❌ Error with subscription: {e}\n")

    # 4. Get products list
    print("4. Fetching products...")
    try:
        products = client.get_products()
        print(f"✅ Found {len(products)} products")

        if products:
            product = products[0]
            print(f"   First product: {product.title}")
            print(f"   Product ID: {product.id}")
            if product.offers:
                print(f"   Offers: {len(product.offers)}")
        print()

    except Exception as e:
        print(f"❌ Error fetching products: {e}\n")

    # 5. Get donations URL
    print("5. Getting donations URL...")
    try:
        donations = client.get_donations_url()
        print(f"✅ Donations URL: {donations.url}\n")

    except Exception as e:
        print(f"❌ Error getting donations URL: {e}\n")


if __name__ == "__main__":
    main()
