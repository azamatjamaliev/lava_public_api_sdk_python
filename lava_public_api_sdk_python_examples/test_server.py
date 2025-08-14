#!/usr/bin/env python3
"""
Simple HTTP mock server for LavaTop SDK testing
Uses only standard library - no additional dependencies required
"""

import json
import uuid
import http.server
import socketserver
import urllib.parse
from datetime import datetime
from typing import Dict, Any
import threading
import time


class MockLavaTopHandler(http.server.BaseHTTPRequestHandler):
    """HTTP request handler for mock LavaTop API"""
    
    # Mock data storage (class level to persist across requests)
    products = []
    invoices = {}
    subscriptions = {}
    
    @classmethod
    def init_test_data(cls):
        """Initialize test data"""
        if not cls.products:  # Only initialize once
            test_product = {
                "id": "836b9fc5-7ae9-4a27-9642-592bc44072b7",
                "title": "Test Digital Product",
                "description": "Test product for SDK integration testing",
                "type": "DIGITAL_PRODUCT",
                "offers": [
                    {
                        "id": "offer-uuid-1",
                        "name": "Basic Offer",
                        "description": "Basic offer for testing",
                        "prices": [
                            {
                                "amount": 1000.0,
                                "currency": "RUB",
                                "periodicity": "ONE_TIME"
                            },
                            {
                                "amount": 500.0,
                                "currency": "RUB", 
                                "periodicity": "MONTHLY"
                            }
                        ],
                        "recurrent": None
                    }
                ]
            }
            cls.products.append(test_product)
            
            # Test subscription
            cls.subscriptions["sub-test-123"] = {
                "id": "sub-test-123",
                "status": "active",
                "email": "test@example.com",
                "created_at": datetime.now().isoformat()
            }
    
    def do_GET(self):
        """Handle GET requests"""
        self.init_test_data()
        
        # Parse URL and query parameters
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        query_params = urllib.parse.parse_qs(parsed_url.query)
        
        # Check API key
        api_key = self.headers.get("X-Api-Key")
        if not api_key or api_key != "test_api_key":
            self._send_error(401, "Unauthorized")
            return
        
        # Route requests
        if path == "/api/v2/products":
            self._handle_get_products()
        elif path.startswith("/api/v2/products/"):
            product_id = path.split("/")[-1]
            self._handle_get_product(product_id)
        elif path.startswith("/api/v1/invoices/"):
            invoice_id = path.split("/")[-1]
            self._handle_get_invoice(invoice_id)
        elif path == "/api/v1/donate":
            self._handle_get_donate_url()
        elif path == "/health":
            self._handle_health_check()
        else:
            self._send_error(404, "Not Found")
    
    def do_POST(self):
        """Handle POST requests"""
        self.init_test_data()
        
        path = self.path
        
        # Check API key
        api_key = self.headers.get("X-Api-Key")
        if not api_key or api_key != "test_api_key":
            self._send_error(401, "Unauthorized")
            return
        
        if path == "/api/v2/invoice":
            self._handle_create_invoice()
        else:
            self._send_error(404, "Not Found")
    
    def do_DELETE(self):
        """Handle DELETE requests"""
        self.init_test_data()
        
        # Parse URL and query parameters
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        query_params = urllib.parse.parse_qs(parsed_url.query)
        
        # Check API key
        api_key = self.headers.get("X-Api-Key")
        if not api_key or api_key != "test_api_key":
            self._send_error(401, "Unauthorized")
            return
        
        if path == "/api/v1/subscriptions":
            self._handle_cancel_subscription(query_params)
        else:
            self._send_error(404, "Not Found")
    
    def _handle_get_products(self):
        """Handle GET /api/v2/products"""
        response = {"items": self.products}
        self._send_json_response(200, response)
    
    def _handle_get_product(self, product_id: str):
        """Handle GET /api/v2/products/{product_id}"""
        product = next((p for p in self.products if p["id"] == product_id), None)
        if not product:
            self._send_error(404, "Product not found")
            return
        
        self._send_json_response(200, product)
    
    def _handle_create_invoice(self):
        """Handle POST /api/v2/invoice"""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')
        
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            self._send_error(400, "Invalid JSON")
            return
        
        # Validate required fields
        required_fields = ["email", "offerId", "currency"]
        for field in required_fields:
            if field not in data:
                self._send_error(400, f"Missing field: {field}")
                return
        
        # Create mock invoice
        invoice_id = str(uuid.uuid4())
        invoice = {
            "id": invoice_id,
            "status": "new",
            "amountTotal": {
                "currency": data["currency"],
                "amount": 1000.0
            },
            "paymentUrl": f"https://payment.lava.top/pay/{invoice_id}"
        }
        
        self.invoices[invoice_id] = invoice
        self._send_json_response(200, invoice)
    
    def _handle_get_invoice(self, invoice_id: str):
        """Handle GET /api/v1/invoices/{invoice_id}"""
        if invoice_id not in self.invoices:
            self._send_error(404, "Invoice not found")
            return
        
        # Extended invoice response
        base_invoice = self.invoices[invoice_id]
        extended_invoice = {
            **base_invoice,
            "type": "ONE_TIME",
            "datetime": datetime.now().isoformat(),
            "receipt": {
                "amount": base_invoice["amountTotal"]["amount"],
                "currency": base_invoice["amountTotal"]["currency"],
                "fee": 50.0
            },
            "buyer": {
                "email": "test@example.com",
                "cardMask": "**** **** **** 1234"
            },
            "product": {
                "name": "Test Product",
                "offer": "Test Offer"
            },
            "parentInvoice": None,
            "subscriptionStatus": None,
            "subscriptionDetails": None,
            "clientUtm": {
                "utm_source": "test",
                "utm_medium": "api",
                "utm_campaign": "test_campaign",
                "utm_term": None,
                "utm_content": None
            }
        }
        
        self._send_json_response(200, extended_invoice)
    
    def _handle_cancel_subscription(self, query_params: Dict):
        """Handle DELETE /api/v1/subscriptions"""
        contract_id = query_params.get("contractId", [None])[0]
        email = query_params.get("email", [None])[0]
        
        if not contract_id or not email:
            self._send_error(400, "Missing contractId or email")
            return
        
        if contract_id not in self.subscriptions:
            self._send_error(404, "Subscription not found")
            return
        
        # Mark as cancelled
        self.subscriptions[contract_id]["status"] = "cancelled"
        
        # Send 204 No Content
        self.send_response(204)
        self.end_headers()
    
    def _handle_get_donate_url(self):
        """Handle GET /api/v1/donate"""
        response = {
            "url": "https://app.lava.top/alias?donate=open"
        }
        self._send_json_response(200, response)
    
    def _handle_health_check(self):
        """Handle GET /health"""
        response = {
            "status": "healthy",
            "timestamp": datetime.now().isoformat()
        }
        self._send_json_response(200, response)
    
    def _send_json_response(self, status_code: int, data: Dict[str, Any]):
        """Send JSON response"""
        response_body = json.dumps(data, ensure_ascii=False, indent=2)
        
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(response_body.encode('utf-8'))))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Api-Key')
        self.end_headers()
        
        self.wfile.write(response_body.encode('utf-8'))
    
    def _send_error(self, status_code: int, message: str):
        """Send error response"""
        error_response = {
            "error": message,
            "details": {},
            "timestamp": datetime.now().isoformat()
        }
        
        self._send_json_response(status_code, error_response)
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Api-Key')
        self.end_headers()
    
    def log_message(self, format, *args):
        """Override to provide cleaner logging"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")


class MockLavaTopServer:
    """Mock LavaTop API Server"""
    
    def __init__(self, host: str = "127.0.0.1", port: int = 8888):
        self.host = host
        self.port = port
        self.httpd = None
        self.server_thread = None
    
    def start(self):
        """Start the mock server"""
        try:
            self.httpd = socketserver.TCPServer((self.host, self.port), MockLavaTopHandler)
            self.server_thread = threading.Thread(target=self.httpd.serve_forever)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            print(f"🚀 Mock LavaTop API Server started at http://{self.host}:{self.port}")
            print(f"📋 Available endpoints:")
            print(f"  GET    /api/v2/products")
            print(f"  GET    /api/v2/products/{{product_id}}")
            print(f"  POST   /api/v2/invoice")
            print(f"  GET    /api/v1/invoices/{{invoice_id}}")
            print(f"  DELETE /api/v1/subscriptions")
            print(f"  GET    /api/v1/donate")
            print(f"  GET    /health")
            print(f"")
            print(f"🔑 Use API key: test_api_key")
            print(f"")
            
            return True
            
        except OSError as e:
            print(f"❌ Failed to start server: {e}")
            return False
    
    def stop(self):
        """Stop the mock server"""
        if self.httpd:
            self.httpd.shutdown()
            self.httpd.server_close()
            if self.server_thread:
                self.server_thread.join()
            print("🛑 Mock server stopped")
    
    def is_running(self) -> bool:
        """Check if server is running"""
        try:
            import urllib.request
            response = urllib.request.urlopen(f"http://{self.host}:{self.port}/health", timeout=1)
            return response.status == 200
        except:
            return False


def main():
    """Main function to run the mock server"""
    import argparse
    import signal
    import sys
    
    parser = argparse.ArgumentParser(description="Mock LavaTop API Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8888, help="Port to bind to")
    
    args = parser.parse_args()
    
    server = MockLavaTopServer(host=args.host, port=args.port)
    
    def signal_handler(sig, frame):
        print("\\n🛑 Shutting down server...")
        server.stop()
        sys.exit(0)
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    if server.start():
        try:
            # Keep the main thread alive
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            server.stop()
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
