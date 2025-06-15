# Sequence Diagrams for LavaTop Python SDK

This document contains sequence diagrams showing the interaction flow between the developer, the LavaTop Python SDK, and the LavaTop API.

## Payment Creation Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant SDK as LavaTop Python SDK
    participant API as LavaTop API
    participant User as End User
    participant Webhook as Webhook Endpoint

    Dev->>SDK: LavaClient(config)
    SDK->>SDK: Initialize with API key & env
    
    Dev->>SDK: create_one_time_payment(email, offer_id, currency)
    SDK->>SDK: Build InvoiceRequestDto
    SDK->>API: POST /api/v2/invoice
    API-->>SDK: InvoicePaymentParamsResponse(id, paymentUrl)
    SDK-->>Dev: Return payment details
    
    Dev->>User: Redirect to paymentUrl
    User->>API: Complete payment
    API->>Webhook: POST webhook (payment.success)
    Webhook->>SDK: verify_webhook_signature()
    SDK-->>Webhook: signature validation result
    Webhook->>SDK: parse_webhook()
    SDK-->>Webhook: PurchaseWebhookLog object
```

## Subscription Management Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant SDK as LavaTop Python SDK
    participant API as LavaTop API
    participant User as End User

    Note over Dev,API: Create Subscription
    Dev->>SDK: create_subscription(email, offer_id, periodicity=MONTHLY)
    SDK->>API: POST /api/v2/invoice (with periodicity)
    API-->>SDK: InvoicePaymentParamsResponse
    SDK-->>Dev: Return subscription details
    
    Dev->>User: Redirect to payment page
    User->>API: Complete subscription payment
    
    Note over Dev,API: Cancel Subscription
    Dev->>SDK: cancel_subscription(contract_id, email)
    SDK->>API: DELETE /api/v1/subscriptions
    API-->>SDK: 204 No Content
    SDK-->>Dev: Subscription cancelled
```

## Error Handling Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant SDK as LavaTop Python SDK
    participant API as LavaTop API

    Dev->>SDK: create_one_time_payment(invalid_data)
    SDK->>API: POST /api/v2/invoice
    API-->>SDK: 400 Bad Request (ErrorResponse)
    SDK->>SDK: Parse error response
    SDK-->>Dev: Raise APIError with details
    
    Dev->>Dev: Handle APIError exception
```

## Webhook Event Flow

```mermaid
sequenceDiagram
    participant API as LavaTop API
    participant Webhook as Your Webhook Server
    participant SDK as LavaTop Python SDK
    participant App as Your Application

    API->>Webhook: POST /webhook (payment event)
    Webhook->>SDK: verify_webhook_signature(payload, signature)
    
    alt Signature Valid
        SDK-->>Webhook: True
        Webhook->>SDK: parse_webhook(payload)
        SDK-->>Webhook: PurchaseWebhookLog object
        
        alt Event Type: payment.success
            Webhook->>App: Grant user access
            App-->>Webhook: Success
        else Event Type: payment.failed
            Webhook->>App: Log failure, notify user
            App-->>Webhook: Success
        else Event Type: subscription.cancelled
            Webhook->>App: Revoke user access
            App-->>Webhook: Success
        end
        
        Webhook-->>API: 200 OK
    else Signature Invalid
        SDK-->>Webhook: False
        Webhook-->>API: 400 Bad Request
    end
```

## Complete Integration Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant SDK as LavaTop Python SDK
    participant API as LavaTop API
    participant User as End User
    participant Webhook as Webhook Server

    Note over Dev,Webhook: 1. Setup Phase
    Dev->>SDK: Initialize client with config
    Dev->>Webhook: Setup webhook endpoint with signature verification
    
    Note over Dev,Webhook: 2. Product Discovery
    Dev->>SDK: get_products()
    SDK->>API: GET /api/v2/products
    API-->>SDK: Product list
    SDK-->>Dev: ProductItemResponse[]
    
    Note over Dev,Webhook: 3. Payment Creation
    Dev->>SDK: create_one_time_payment()
    SDK->>API: POST /api/v2/invoice
    API-->>SDK: Payment details with URL
    SDK-->>Dev: InvoicePaymentParamsResponse
    
    Note over Dev,Webhook: 4. User Payment
    Dev->>User: Redirect to payment URL
    User->>API: Complete payment
    
    Note over Dev,Webhook: 5. Webhook Notification
    API->>Webhook: POST webhook event
    Webhook->>SDK: Verify signature & parse
    SDK-->>Webhook: Validated event data
    Webhook->>Dev: Trigger business logic
    
    Note over Dev,Webhook: 6. Invoice Status Check
    Dev->>SDK: get_invoice(invoice_id)
    SDK->>API: GET /api/v1/invoices/{id}
    API-->>SDK: Complete invoice details
    SDK-->>Dev: InvoiceResponseV2
```

## Configuration and Logging Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant SDK as LavaTop Python SDK
    participant Logger as Logger Component
    participant API as LavaTop API

    Dev->>SDK: LavaClientConfig(api_key, env="sandbox", logging_level=DEBUG)
    SDK->>Logger: Initialize with DEBUG level
    SDK->>SDK: Set base_url based on env
    
    Dev->>SDK: create_one_time_payment()
    SDK->>Logger: Log request details (DEBUG)
    SDK->>API: POST /api/v2/invoice
    
    alt Success
        API-->>SDK: 200 OK response
        SDK->>Logger: Log successful response (INFO)
        SDK-->>Dev: Return result
    else Error
        API-->>SDK: 4xx/5xx Error
        SDK->>Logger: Log error details (ERROR)
        SDK->>SDK: Retry with exponential backoff
        SDK->>Logger: Log retry attempt (WARNING)
        SDK-->>Dev: Raise APIError or return result
    end
```

## Key Components

### 1. LavaClient
- Main entry point for all API operations
- Handles configuration, authentication, and request management
- Provides high-level methods for common operations

### 2. Configuration Management
- Supports multiple configuration sources (code, env vars, files)
- Environment-specific URLs (sandbox vs production)
- Configurable timeouts, retries, and logging

### 3. Error Handling
- Automatic retry with exponential backoff
- Structured error responses with details
- Custom exceptions for different error types

### 4. Webhook Processing
- Signature verification for security
- Event parsing and typing
- Support for all webhook event types

### 5. Logging
- Configurable log levels (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- Multiple output formats (TEXT, JSON)
- Request/response logging for debugging
