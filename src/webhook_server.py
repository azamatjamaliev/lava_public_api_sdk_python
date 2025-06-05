from fastapi import FastAPI, Request, HTTPException, Header
from fastapi.responses import JSONResponse
from typing import Optional, Dict, Any, Callable
import json
from .types_custom import WebhookEvent
from .client import LavaClient

class WebhookServer:
    def __init__(self, client: LavaClient):
        self.app = FastAPI(title="Lava Webhook Server")
        self.client = client
        self.handlers: Dict[str, Callable[[WebhookEvent], None]] = {}
        
        @self.app.post("/webhook")
        async def handle_webhook(
            request: Request,
            x_lava_signature: Optional[str] = Header(None)
        ):
            if not x_lava_signature:
                raise HTTPException(status_code=400, detail="Missing signature header")
            
            # Read raw body
            body = await request.body()
            payload = body.decode()
            
            # Verify signature
            if not self.client.verify_webhook_signature(payload, x_lava_signature):
                raise HTTPException(status_code=400, detail="Invalid signature")
            
            # Parse event
            try:
                event_data = json.loads(payload)
                event = WebhookEvent(**event_data)
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Invalid event format: {str(e)}")
            
            # Handle event
            handler = self.handlers.get(event.type)
            if handler:
                try:
                    handler(event)
                except Exception as e:
                    self.client.logger.error(f"Error handling webhook event: {str(e)}")
                    raise HTTPException(status_code=500, detail="Error processing webhook")
            
            return JSONResponse(content={"status": "success"})
    
    def on(self, event_type: str):
        """Decorator to register event handlers."""
        def decorator(handler: Callable[[WebhookEvent], None]):
            self.handlers[event_type] = handler
            return handler
        return decorator
    
    def run(self, host: str = "0.0.0.0", port: int = 8000):
        """Run the webhook server."""
        import uvicorn
        uvicorn.run(self.app, host=host, port=port) 