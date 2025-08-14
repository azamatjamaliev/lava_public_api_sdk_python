"""
Mock LavaTop API Server for Testing Python SDK

This server mimics the LavaTop API responses for testing purposes.
All endpoints return realistic data matching the API schemas.
"""

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import json
import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel


# Request/Response Models
class InvoiceRequest(BaseModel):
    email: str
    offerId: str
    currency: str
    periodicity: Optional[str] = None
    paymentMethod: Optional[str] = None
    buyerLanguage: Optional[str] = None
    clientUtm: Optional[Dict[str, Any]] = None


class InvoiceResponse(BaseModel):
    id: str
    status: str
    amountTotal: Dict[str, Any]
    paymentUrl: Optional[str] = None


app = FastAPI(
    title="Mock LavaTop API",
    description="Mock server for testing LavaTop Python SDK",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage
invoices_db = {}
products_db = {}

# Mock data
MOCK_PRODUCTS = [
    {
        "id": "prod_123",
        "title": "Test Course",
        "description": "A test course for SDK testing",
        "type": "COURSE",
        "offers": [
            {
                "id": "offer_456",
                "name": "Basic Plan",
                "description": "Basic access",
                "prices": [
                    {
                        "amount": 1000.0,
                        "currency": "RUB",
                        "periodicity": "ONE_TIME"
                    }
                ]
            }
        ]
    }
]

MOCK_DONATIONS_URL = "https://app.lava.top/alias?donate=open"


def verify_api_key(request: Request):
    """Simple API key verification"""
    api_key = request.headers.get("X-Api-Key")
    if not api_key:
        raise HTTPException(status_code=401, detail="API key required")
    return api_key


@app.get("/")
async def root():
    return {
        "message": "Mock LavaTop API Server",
        "version": "1.0.0",
        "endpoints": [
            "POST /api/v2/invoice",
            "GET /api/v1/invoices/{id}",
            "DELETE /api/v1/subscriptions",
            "GET /api/v2/products",
            "GET /api/v2/products/{id}",
            "GET /api/v1/donate"
        ]
    }


@app.post("/api/v2/invoice")
async def create_invoice(
    invoice_request: InvoiceRequest,
    api_key: str = Depends(verify_api_key)
):
    """Create new invoice"""
    invoice_id = f"inv_{uuid.uuid4().hex[:12]}"
    
    # Generate payment URL for non-free items
    payment_url = f"https://payment.lava.top/pay/{invoice_id}"
    
    invoice_data = {
        "id": invoice_id,
        "status": "new",
        "amountTotal": {
            "currency": invoice_request.currency,
            "amount": 1000.0  # Mock amount
        },
        "paymentUrl": payment_url
    }
    
    # Store in memory
    invoices_db[invoice_id] = {
        **invoice_data,
        "request_data": invoice_request.model_dump(),
        "created_at": datetime.now().isoformat()
    }
    
    return invoice_data


@app.get("/api/v1/invoices/{invoice_id}")
async def get_invoice(
    invoice_id: str,
    api_key: str = Depends(verify_api_key)
):
    """Get invoice details"""
    if invoice_id not in invoices_db:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    invoice = invoices_db[invoice_id]
    
    return {
        "id": invoice["id"],
        "type": "ONE_TIME",
        "datetime": invoice["created_at"],
        "status": "COMPLETED",
        "receipt": {
            "amount": invoice["amountTotal"]["amount"],
            "currency": invoice["amountTotal"]["currency"],
            "fee": 50.0
        },
        "buyer": {
            "email": invoice["request_data"]["email"],
            "cardMask": "**** **** **** 1234"
        },
        "product": {
            "name": "Test Product",
            "offer": "Test Offer"
        },
        "parentInvoice": None,
        "subscriptionStatus": None,
        "subscriptionDetails": None,
        "clientUtm": invoice["request_data"].get("clientUtm")
    }


@app.delete("/api/v1/subscriptions")
async def cancel_subscription(
    contractId: str,
    email: str,
    api_key: str = Depends(verify_api_key)
):
    """Cancel subscription"""
    # In real API, this would check if subscription exists
    if contractId.startswith("invalid"):
        raise HTTPException(
            status_code=404, 
            detail={
                "error": "Subscription not found",
                "details": {"contractId": "Subscription with this ID does not exist"},
                "timestamp": datetime.now().isoformat()
            }
        )
    
    # Return 204 No Content for successful cancellation
    return JSONResponse(status_code=204, content=None)


@app.get("/api/v2/products")
async def get_products(
    beforeCreatedAt: Optional[str] = None,
    contentCategories: Optional[str] = None,
    productTypes: Optional[str] = None,
    feedVisibility: str = "ONLY_VISIBLE",
    showAllSubscriptionPeriods: bool = False,
    api_key: str = Depends(verify_api_key)
):
    """Get products list"""
    return {
        "items": MOCK_PRODUCTS,
        "nextPage": None
    }


@app.get("/api/v2/products/{product_id}")
async def get_product(
    product_id: str,
    api_key: str = Depends(verify_api_key)
):
    """Get product by ID"""
    if product_id == "prod_123":
        return MOCK_PRODUCTS[0]
    
    raise HTTPException(status_code=404, detail="Product not found")


@app.get("/api/v1/donate")
async def get_donate_url(api_key: str = Depends(verify_api_key)):
    """Get donations URL"""
    return {
        "url": MOCK_DONATIONS_URL
    }


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "details": {"message": str(exc)},
            "timestamp": datetime.now().isoformat()
        }
    )


if __name__ == "__main__":
    print("🚀 Starting Mock LavaTop API Server...")
    print("📋 Available endpoints:")
    print("   POST /api/v2/invoice")
    print("   GET /api/v1/invoices/{id}")
    print("   DELETE /api/v1/subscriptions")
    print("   GET /api/v2/products")
    print("   GET /api/v2/products/{id}")
    print("   GET /api/v1/donate")
    print("\n🔗 Server will be available at: http://localhost:8080")
    print("📖 API docs: http://localhost:8080/docs")
    print("\n⚡ Use any API key for testing (e.g., 'test-api-key')")
    
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
