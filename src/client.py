import json
import time
from typing import Optional, Dict, Any, List
import requests
from .types import (
    Payment, PaymentCreateRequest, PaymentUpdateRequest,
    Product, PaymentStatus, PaymentMethod, ProductsResponse, FeedItemType, PaymentInitResponse
)
from .config import Configuration
from .logger import Logger

class LavaClient:
    def __init__(self, config_path: Optional[str] = None):
        self.config = Configuration(config_path)
        self.logger = Logger()
        self.session = requests.Session()
        self.session.headers.update({
            "X-Api-Key": self.config.get_api_key(),
            "Content-Type": "application/json"
        })
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        url = f"{self.config.get_api_url()}{endpoint}"
        max_retries = self.config.get_max_retries()
        timeout = self.config.get_timeout()
        
        for attempt in range(max_retries):
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    json=data,
                    params=params,
                    timeout=timeout
                )
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                # Log response content for 400 errors
                if hasattr(e, 'response') and e.response is not None:
                    try:
                        error_content = e.response.json()
                        self.logger.error(f"API error response: {error_content}")
                    except Exception:
                        self.logger.error(f"API error response (non-JSON): {e.response.text}")
                if attempt == max_retries - 1:
                    self.logger.error(f"Request failed after {max_retries} attempts: {str(e)}")
                    raise
                time.sleep(2 ** attempt)  # Exponential backoff
    
    def create_payment(
        self,
        offer_id: str,
        currency: str,
        payment_method: str,
        email: str,
        periodicity: str = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> PaymentInitResponse:
        """Create a new payment."""
        data = {
            "offerId": offer_id,
            "currency": currency,
            "paymentMethod": payment_method,
            "email": email
        }
        if periodicity:
            data["periodicity"] = periodicity
        if metadata:
            data["metadata"] = metadata
        response = self._make_request("POST", "/api/v2/invoice", data=data)
        print("Raw create_payment response:", response)
        return PaymentInitResponse(**response)
    
    def get_payment(self, payment_id: str) -> Payment:
        """Get payment details by ID."""
        response = self._make_request("GET", f"/payments/{payment_id}")
        return Payment(**response)
    
    def update_payment(self, payment_id: str, request: PaymentUpdateRequest) -> Payment:
        """Update payment status or metadata."""
        data = request.model_dump(exclude_unset=True)
        response = self._make_request("PATCH", f"/payments/{payment_id}", data=data)
        return Payment(**response)
    
    def list_payments(
        self,
        status: Optional[PaymentStatus] = None,
        limit: int = 10,
        offset: int = 0
    ) -> List[Payment]:
        """List payments with optional filtering."""
        params = {
            "limit": limit,
            "offset": offset
        }
        if status:
            params["status"] = status.value
            
        response = self._make_request("GET", "/api/v1/invoices", params=params)
        return [Payment(**payment) for payment in response["items"]]
    
    def get_products(self) -> List[Product]:
        """Get list of available products."""
        response = self._make_request("GET", "/api/v2/products", params={"contentCategories": "PRODUCT", "feedVisibility": "ONLY_VISIBLE", "showAllSubscriptionPeriods": "false"})
        products_response = ProductsResponse(**response)
        return products_response.items
    
    def create_product(self, product: Product) -> Product:
        """Create a new product."""
        data = product.model_dump()
        response = self._make_request("POST", "/products", data=data)
        return Product(**response)
    
    def update_product(self, product_id: str, product: Product) -> Product:
        """Update an existing product."""
        data = product.model_dump()
        response = self._make_request("PUT", f"/products/{product_id}", data=data)
        return Product(**response)
    
    def delete_product(self, product_id: str) -> None:
        """Delete a product."""
        self._make_request("DELETE", f"/products/{product_id}")
    
    def verify_webhook_signature(self, payload: str, signature: str) -> bool:
        """Verify webhook signature."""
        if not self.config.get_webhook_config():
            raise ValueError("Webhook configuration is not set")
            
        import hmac
        import hashlib
        
        secret = self.config.get_webhook_config().secret.encode()
        expected_signature = hmac.new(
            secret,
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected_signature) 