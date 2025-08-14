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
import argparse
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
                        ]
                    }
                ]
            }
            cls.products.append(test_product)

    def do_GET(self):
        """Handle GET requests"""
        self.init_test_data()
        
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        # Check API key for unauthorized test
        api_key = self.headers.get('X-Api-Key', '')
        if api_key == 'invalid_key':
            self.send_error(401, 'Unauthorized')
            return
        
        # Send response and CORS headers
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()
        
        if path == "/api/v2/products":
            self.handle_get_products()
        elif path.startswith("/api/v2/products/"):
            product_id = path.split("/")[-1]
            self.handle_get_product(product_id)
        elif path.startswith("/api/v1/invoices/"):
            invoice_id = path.split("/")[-1]
            self.handle_get_invoice(invoice_id)
        elif path == "/api/v1/donate":
            self.handle_get_donations_url()
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        """Handle POST requests"""
        self.init_test_data()
        
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        # Check API key for unauthorized test
        api_key = self.headers.get('X-Api-Key', '')
        if api_key == 'invalid_key':
            self.send_error(401, 'Unauthorized')
            return
        
        # Send response and CORS headers
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()
        
        if path == "/api/v2/invoice":
            self.handle_create_invoice()
        else:
            self.send_error(404, "Not Found")

    def do_DELETE(self):
        """Handle DELETE requests"""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path.startswith("/api/v1/subscriptions"):
            self.handle_cancel_subscription()
        else:
            self.send_error(404, "Not Found")

    def do_OPTIONS(self):
        """Handle OPTIONS requests for CORS"""
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def send_cors_headers(self):
        """Send CORS headers"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, X-Api-Key')
        self.send_header('Content-Type', 'application/json')

    def handle_get_products(self):
        """Handle GET /api/v2/products"""
        # API returns products wrapped in items array
        response = {"items": self.products}
        self.wfile.write(json.dumps(response).encode())

    def handle_get_product(self, product_id):
        """Handle GET /api/v2/products/{id}"""
        product = next((p for p in self.products if p["id"] == product_id), None)
        if product:
            self.wfile.write(json.dumps(product).encode())
        else:
            self.send_error(404, "Product not found")

    def handle_get_donations_url(self):
        """Handle GET /api/v1/donate"""
        response = {
            "url": "https://app.lava.top/alias?donate=open"
        }
        self.wfile.write(json.dumps(response).encode())

    def handle_get_invoice(self, invoice_id):
        """Handle GET /api/v1/invoices/{id}"""
        invoice = self.invoices.get(invoice_id)
        if invoice:
            # Convert to V2 format for get_invoice endpoint
            v2_invoice = {
                "id": invoice["id"],
                "type": "ONE_TIME",
                "datetime": datetime.now().isoformat(),
                "status": "completed",
                "receipt": {
                    "amount": invoice["amountTotal"]["amount"],
                    "currency": invoice["amountTotal"]["currency"],
                    "fee": 50.0
                },
                "buyer": {
                    "email": "test@example.com",
                    "cardMask": "**** **** **** 1234"
                },
                "product": {
                    "name": "Test Product",
                    "offer": "Basic Offer"
                },
                "parentInvoice": None,
                "subscriptionStatus": None,
                "subscriptionDetails": None,
                "clientUtm": {
                    "utm_source": "test",
                    "utm_medium": "test",
                    "utm_campaign": "test",
                    "utm_term": None,
                    "utm_content": None
                }
            }
            self.wfile.write(json.dumps(v2_invoice).encode())
        else:
            self.send_error(404, "Invoice not found")

    def handle_create_invoice(self):
        """Handle POST /api/v2/invoice"""
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length > 0:
            post_data = self.rfile.read(content_length)
            try:
                request_data = json.loads(post_data.decode())
                
                # Create mock invoice
                invoice_id = str(uuid.uuid4())
                invoice = {
                    "id": invoice_id,
                    "status": "new",
                    "amountTotal": {
                        "amount": 1000,
                        "currency": request_data.get("currency", "RUB")
                    },
                    "paymentUrl": f"https://payment.lava.top/pay/{invoice_id}"
                }
                
                self.invoices[invoice_id] = invoice
                self.wfile.write(json.dumps(invoice).encode())
                
            except json.JSONDecodeError:
                self.send_error(400, "Invalid JSON")
        else:
            self.send_error(400, "No data provided")

    def handle_cancel_subscription(self):
        """Handle DELETE /api/v1/subscriptions"""
        # Return 204 No Content for successful cancellation
        self.send_response(204)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()

    def log_message(self, format, *args):
        """Override to reduce logging noise in tests"""
        return


def run_server(host="127.0.0.1", port=8888):
    """Run the mock server"""
    handler = MockLavaTopHandler
    
    with socketserver.TCPServer((host, port), handler) as httpd:
        print(f"🚀 Mock LavaTop server running at http://{host}:{port}")
        print("📋 Available endpoints:")
        print(f"  GET  http://{host}:{port}/api/v2/products")
        print(f"  GET  http://{host}:{port}/api/v2/products/{{id}}")
        print(f"  GET  http://{host}:{port}/api/v1/donate")
        print(f"  POST http://{host}:{port}/api/v2/invoice")
        print(f"  DELETE http://{host}:{port}/api/v1/subscriptions")
        print("\n✅ Server ready for SDK testing!")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LavaTop Mock Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8888, help="Port to bind to")
    
    args = parser.parse_args()
    run_server(args.host, args.port)
