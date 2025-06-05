from src import LavaClient, PaymentCreateRequest, Product, PaymentMethod

def main():
    # Initialize client
    client = LavaClient()
    
    # Create a product
    product = Product(
        id="prod_123",
        name="Premium Subscription",
        description="Monthly premium subscription",
        price=29.99,
        currency="USD"
    )
    
    # Create a payment
    payment_request = PaymentCreateRequest(
        amount=29.99,
        currency="USD",
        payment_method=PaymentMethod.CARD,
        products=[product],
        metadata={"customer_id": "cust_123"}
    )
    
    # Create payment
    payment = client.create_payment(payment_request)
    print(f"Created payment: {payment.id}")
    
    # Get payment details
    payment_details = client.get_payment(payment.id)
    print(f"Payment status: {payment_details.status}")
    
    # List recent payments
    payments = client.list_payments(limit=5)
    print(f"Recent payments: {len(payments)}")

if __name__ == "__main__":
    main() 