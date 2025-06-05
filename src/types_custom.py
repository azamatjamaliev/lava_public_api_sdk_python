from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class PaymentStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class PaymentMethod(str, Enum):
    CARD = "card"
    BANK_TRANSFER = "bank_transfer"
    CRYPTO = "crypto"

class FeedItemType(str, Enum):
    POST = "POST"
    PRODUCT = "PRODUCT"

class ProductType(str, Enum):
    COURSE = "COURSE"
    DIGITAL_PRODUCT = "DIGITAL_PRODUCT"
    BOOK = "BOOK"
    GUIDE = "GUIDE"
    SUBSCRIPTION = "SUBSCRIPTION"
    AUDIO = "AUDIO"
    MODS = "MODS"
    CONSULTATION = "CONSULTATION"

class FeedVisibility(str, Enum):
    ALL = "ALL"
    ONLY_VISIBLE = "ONLY_VISIBLE"
    ONLY_HIDDEN = "ONLY_HIDDEN"

class Periodicity(str, Enum):
    ONE_TIME = "ONE_TIME"
    MONTHLY = "MONTHLY"
    YEARLY = "YEARLY"

class Currency(str, Enum):
    USD = "USD"
    EUR = "EUR"
    RUB = "RUB"

class PriceDto(BaseModel):
    amount: float
    currency: Currency
    periodicity: Optional[Periodicity] = None

class OfferResponse(BaseModel):
    id: str
    name: Optional[str] = None
    description: Optional[str] = None
    prices: List[PriceDto]
    recurrent: Optional[str] = None

class Product(BaseModel):
    id: str
    title: Optional[str] = None
    description: Optional[str] = None
    type: ProductType
    offers: Optional[List[OfferResponse]] = None

class ProductItemResponse(BaseModel):
    type: FeedItemType
    data: Product

class ProductsResponse(BaseModel):
    items: List[Product]
    nextPage: Optional[str] = None

class Receipt(BaseModel):
    amount: float
    currency: str
    fee: float

class Buyer(BaseModel):
    email: str
    cardMask: Optional[str] = None

class ProductInfo(BaseModel):
    name: str
    offer: str

class ParentInvoice(BaseModel):
    id: str

class SubscriptionDetails(BaseModel):
    terminatedAt: Optional[datetime] = None
    cancelledAt: Optional[datetime] = None

class Payment(BaseModel):
    id: str
    type: str
    datetime: datetime
    status: str
    receipt: Receipt
    buyer: Buyer
    product: ProductInfo
    parentInvoice: Optional[ParentInvoice] = None
    subscriptionStatus: Optional[str] = None
    subscriptionDetails: Optional[SubscriptionDetails] = None

class WebhookEvent(BaseModel):
    type: str
    data: Dict[str, Any]
    created_at: datetime

class PaymentCreateRequest(BaseModel):
    offer_id: str
    email: str
    amount: float
    currency: str
    payment_method: PaymentMethod
    products: List[Product]
    metadata: Optional[Dict[str, Any]] = None

class PaymentUpdateRequest(BaseModel):
    status: Optional[PaymentStatus] = None
    metadata: Optional[Dict[str, Any]] = None

class WebhookConfig(BaseModel):
    url: str
    secret: str
    events: List[str]

class Config(BaseModel):
    api_key: str
    api_url: str
    webhook_config: Optional[WebhookConfig] = None
    timeout: int = 30
    max_retries: int = 3

class PaymentInitAmount(BaseModel):
    currency: str
    amount: float

class PaymentInitResponse(BaseModel):
    id: str
    status: str
    amountTotal: PaymentInitAmount
    paymentUrl: str 