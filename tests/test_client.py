import pytest
from unittest.mock import Mock, patch
from datetime import datetime
from src import (
    LavaClient, PaymentCreateRequest, PaymentUpdateRequest,
    Product, PaymentStatus, PaymentMethod, Payment, WebhookConfig
)
import tempfile
import json
import hmac
import hashlib

@pytest.fixture
def mock_response():
    return {
        "id": "pay_123",
        "amount": 29.99,
        "currency": "USD",
        "status": "completed",
        "payment_method": "card",
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
        "products": [
            {
                "id": "prod_123",
                "name": "Test Product",
                "price": 29.99,
                "currency": "USD"
            }
        ]
    }

@pytest.fixture
def client():
    with patch('src.client.Configuration') as mock_config:
        mock_config.return_value.get_api_key.return_value = "test_key"
        mock_config.return_value.get_api_url.return_value = "http://api.test"
        yield LavaClient()

def test_create_payment(client, mock_response):
    with patch('requests.Session.request') as mock_request:
        mock_request.return_value.json.return_value = mock_response
        mock_request.return_value.raise_for_status = Mock()
        
        request = PaymentCreateRequest(
            amount=29.99,
            currency="USD",
            payment_method=PaymentMethod.CARD,
            products=[
                Product(
                    id="prod_123",
                    name="Test Product",
                    price=29.99,
                    currency="USD"
                )
            ]
        )
        
        payment = client.create_payment(request)
        assert payment.id == "pay_123"
        assert payment.status == PaymentStatus.COMPLETED
        assert payment.payment_method == PaymentMethod.CARD

def test_get_payment(client, mock_response):
    with patch('requests.Session.request') as mock_request:
        mock_request.return_value.json.return_value = mock_response
        mock_request.return_value.raise_for_status = Mock()
        
        payment = client.get_payment("pay_123")
        assert payment.id == "pay_123"
        assert payment.status == PaymentStatus.COMPLETED

def test_update_payment(client, mock_response):
    with patch('requests.Session.request') as mock_request:
        mock_request.return_value.json.return_value = mock_response
        mock_request.return_value.raise_for_status = Mock()
        
        request = PaymentUpdateRequest(
            status=PaymentStatus.COMPLETED,
            metadata={"updated": True}
        )
        
        payment = client.update_payment("pay_123", request)
        assert payment.id == "pay_123"
        assert payment.status == PaymentStatus.COMPLETED

def test_list_payments(client, mock_response):
    with patch('requests.Session.request') as mock_request:
        mock_request.return_value.json.return_value = {"data": [mock_response]}
        mock_request.return_value.raise_for_status = Mock()
        
        payments = client.list_payments(status=PaymentStatus.COMPLETED)
        assert len(payments) == 1
        assert payments[0].id == "pay_123"
        assert payments[0].status == PaymentStatus.COMPLETED

def test_verify_webhook_signature():
    # Создаем временный конфиг-файл
    webhook_secret = "test_secret"
    config = {
        "api_key": "test_key",
        "api_url": "http://api.test",
        "webhook": {
            "url": "https://example.com/webhook",
            "secret": webhook_secret,
            "events": ["payment.completed"]
        }
    }
    with tempfile.NamedTemporaryFile(mode="w+", suffix=".json") as tmp:
        json.dump(config, tmp)
        tmp.flush()
        client = LavaClient(config_path=tmp.name)
        payload = '{"type":"payment.completed","data":{"payment_id":"pay_123"}}'
        # Корректная сигнатура
        correct_signature = hmac.new(webhook_secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
        assert client.verify_webhook_signature(payload, correct_signature) is True
        # Некорректная сигнатура
        assert client.verify_webhook_signature(payload, "wrong_signature") is False 