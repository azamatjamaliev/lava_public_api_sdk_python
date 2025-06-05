from src import LavaClient, WebhookServer, WebhookEvent

def main():
    # Initialize client
    client = LavaClient()
    
    # Create webhook server
    server = WebhookServer(client)
    
    # Register event handlers
    @server.on("payment.completed")
    def handle_payment_completed(event: WebhookEvent):
        print(f"Payment completed: {event.data['payment_id']}")
        # Add your business logic here
    
    @server.on("payment.failed")
    def handle_payment_failed(event: WebhookEvent):
        print(f"Payment failed: {event.data['payment_id']}")
        # Add your business logic here
    
    # Start server
    print("Starting webhook server on http://localhost:8000")
    server.run(host="localhost", port=8000)

if __name__ == "__main__":
    main() 