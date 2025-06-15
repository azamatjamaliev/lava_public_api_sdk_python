"""
Tests for WebhookServer functionality
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import json
import threading
import time
import requests

from lava_top_sdk import (
    LavaClient,
    LavaClientConfig,
    WebhookServer,
    LogLevel,
    PurchaseWebhookLog,
    WebhookEventType,
    Currency,
)


class TestWebhookServer(unittest.TestCase):
    """Test WebhookServer functionality"""

    def setUp(self):
        """Set up test environment"""
        self.config = LavaClientConfig(
            api_key="test-api-key",
            webhook_secret_key="test-webhook-secret",
            env="sandbox",
            logging_level=LogLevel.DEBUG,
        )
        self.client = LavaClient(self.config)
        
        # Mock webhook data
        self.mock_webhook_data = {
            "eventType": "payment.success",
            "product": {"id": "test-product-id", "title": "Test Product"},
            "contractId": "test-contract-id",
            "parentContractId": None,
            "buyer": {"email": "test@example.com"},
            "amount": 100.0,
            "currency": "RUB",
            "status": "completed",
            "timestamp": "2024-04-16T10:00:00Z",
            "clientUtm": {
                "utm_source": "test",
                "utm_medium": "test",
                "utm_campaign": "test",
                "utm_term": None,
                "utm_content": None,
            },
            "errorMessage": None,
        }

    def test_webhook_server_initialization(self):
        """Test WebhookServer initialization"""
        server = WebhookServer(client=self.client, port=3001)
        
        self.assertEqual(server.client, self.client)
        self.assertEqual(server.port, 3001)
        self.assertEqual(server.host, "localhost")
        self.assertIsNotNone(server.logger)

    def test_webhook_server_with_handlers(self):
        """Test WebhookServer with event handlers"""
        payment_success_handler = Mock()
        payment_failed_handler = Mock()
        
        server = WebhookServer(
            client=self.client,
            port=3002,
            on_payment_success=payment_success_handler,
            on_payment_failed=payment_failed_handler,
        )
        
        self.assertEqual(server.on_payment_success, payment_success_handler)
        self.assertEqual(server.on_payment_failed, payment_failed_handler)

    @patch("lava_top_sdk.client.LavaClient.verify_webhook_signature")
    @patch("lava_top_sdk.client.LavaClient.parse_webhook")
    def test_webhook_handling(self, mock_parse_webhook, mock_verify_signature):
        """Test webhook handling functionality"""
        # Setup mocks
        mock_verify_signature.return_value = True
        mock_webhook = PurchaseWebhookLog(**self.mock_webhook_data)
        mock_parse_webhook.return_value = mock_webhook
        
        payment_success_handler = Mock()
        
        server = WebhookServer(
            client=self.client,
            port=3003,
            on_payment_success=payment_success_handler,
        )
        
        # Test webhook handling
        signature = "test-signature"
        body = json.dumps(self.mock_webhook_data)
        
        server.handle_webhook(signature, body)
        
        # Verify calls
        mock_verify_signature.assert_called_once_with(body, signature)
        mock_parse_webhook.assert_called_once_with(self.mock_webhook_data)
        payment_success_handler.assert_called_once_with(mock_webhook)

    @patch("lava_top_sdk.client.LavaClient.verify_webhook_signature")
    def test_webhook_invalid_signature(self, mock_verify_signature):
        """Test webhook handling with invalid signature"""
        mock_verify_signature.return_value = False
        
        server = WebhookServer(client=self.client, port=3004)
        
        with self.assertRaises(ValueError) as context:
            server.handle_webhook("invalid-signature", json.dumps(self.mock_webhook_data))
        
        self.assertIn("Invalid webhook signature", str(context.exception))

    @patch("lava_top_sdk.client.LavaClient.verify_webhook_signature")
    @patch("lava_top_sdk.client.LavaClient.parse_webhook")
    def test_webhook_event_dispatch(self, mock_parse_webhook, mock_verify_signature):
        """Test webhook event dispatching to different handlers"""
        mock_verify_signature.return_value = True
        
        # Create different webhook events
        payment_success_data = self.mock_webhook_data.copy()
        payment_success_data["eventType"] = "payment.success"
        
        payment_failed_data = self.mock_webhook_data.copy()
        payment_failed_data["eventType"] = "payment.failed"
        payment_failed_data["errorMessage"] = "Payment failed"
        
        subscription_cancelled_data = self.mock_webhook_data.copy()
        subscription_cancelled_data["eventType"] = "subscription.cancelled"
        
        # Setup handlers
        payment_success_handler = Mock()
        payment_failed_handler = Mock()
        subscription_cancelled_handler = Mock()
        
        server = WebhookServer(
            client=self.client,
            port=3005,
            on_payment_success=payment_success_handler,
            on_payment_failed=payment_failed_handler,
            on_subscription_cancelled=subscription_cancelled_handler,
        )
        
        # Test payment success
        mock_parse_webhook.return_value = PurchaseWebhookLog(**payment_success_data)
        server.handle_webhook("sig", json.dumps(payment_success_data))
        payment_success_handler.assert_called_once()
        
        # Test payment failed
        mock_parse_webhook.return_value = PurchaseWebhookLog(**payment_failed_data)
        server.handle_webhook("sig", json.dumps(payment_failed_data))
        payment_failed_handler.assert_called_once()
        
        # Test subscription cancelled
        mock_parse_webhook.return_value = PurchaseWebhookLog(**subscription_cancelled_data)
        server.handle_webhook("sig", json.dumps(subscription_cancelled_data))
        subscription_cancelled_handler.assert_called_once()

    def test_webhook_server_start_stop(self):
        """Test webhook server start and stop functionality"""
        server = WebhookServer(client=self.client, port=3006)
        
        # Mock the HTTPServer
        with patch("lava_top_sdk.server.HTTPServer") as mock_http_server:
            mock_server_instance = Mock()
            mock_http_server.return_value = mock_server_instance
            
            # Test start in a separate thread to avoid blocking
            def start_server():
                server.start()
            
            thread = threading.Thread(target=start_server)
            thread.daemon = True
            thread.start()
            
            # Give it a moment to start
            time.sleep(0.1)
            
            # Test stop
            server.stop()
            
            # Verify server methods were called
            mock_server_instance.serve_forever.assert_called_once()
            mock_server_instance.shutdown.assert_called_once()
            mock_server_instance.server_close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
