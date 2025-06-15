# Lava.top API Python Client Library

Клиентская библиотека на Python для взаимодействия с API Lava.top. Эта библиотека предоставляет простой и интуитивно понятный интерфейс для создания и управления платежами, подписками и обработки вебхуков.

## Возможности

- ✅ Типобезопасные взаимодействия с API
- ✅ Современный синтаксис async/await
- ✅ Комплексная обработка ошибок
- ✅ Поддержка sandbox и production окружений
- ✅ Поддержка множественных валют (RUB, USD, EUR)
- ✅ Поддержка различных методов оплаты (BANK131, UNLIMINT, PAYPAL, STRIPE)
- ✅ Верификация подписи вебхуков
- ✅ Управление подписками
- ✅ Логгирование с различными уровнями

## Установка

```bash
pip install lava-top-sdk
```

## Быстрый старт

### 1. Инициализация клиента

```python
from lava_top_sdk import LavaClient, LavaClientConfig, Currency, PaymentMethod, LogLevel

# Рекомендуемый способ (с явной конфигурацией)
config = LavaClientConfig(
    api_key='your-api-key',
    env='sandbox',  # или 'production'
    webhook_secret_key='your-webhook-secret',
    logging_level=LogLevel.DEBUG
)

client = LavaClient(config)
```

### 2. Создание разового платежа

```python
# Создание разового платежа
payment = client.create_one_time_payment(
    email="customer@example.com",
    offer_id="836b9fc5-7ae9-4a27-9642-592bc44072b7",
    currency=Currency.RUB,
    payment_method=PaymentMethod.BANK131,
    utm_source="google",
    utm_campaign="summer_sale"
)

print(f"Платеж создан: {payment.id}")
print(f"Ссылка для оплаты: {payment.paymentUrl}")
```

### 3. Создание подписки

```python
from lava_top_sdk import Periodicity

# Создание подписки
subscription = client.create_subscription(
    email="subscriber@example.com",
    offer_id="836b9fc5-7ae9-4a27-9642-592bc44072b7",
    currency=Currency.RUB,
    periodicity=Periodicity.MONTHLY,
    payment_method=PaymentMethod.BANK131
)

print(f"Подписка создана: {subscription.id}")
```

### 4. Отмена подписки

```python
# Отмена подписки
client.cancel_subscription(
    contract_id="subscription-contract-id",
    email="subscriber@example.com"
)

print("Подписка успешно отменена")
```

### 5. Обработка вебхуков

```python
from fastapi import FastAPI, Request, HTTPException
from lava_top_sdk import WebhookEventType

app = FastAPI()

@app.post('/webhook')
async def handle_webhook(request: Request):
    # Получение подписи и тела запроса
    body = await request.body()
    signature = request.headers.get('signature', '')
    
    # Проверка подписи
    if not client.verify_webhook_signature(body.decode(), signature):
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    # Разбор данных вебхука
    webhook_data = await request.json()
    webhook = client.parse_webhook(webhook_data)
    
    # Обработка различных типов событий
    if webhook.eventType == WebhookEventType.PAYMENT_SUCCESS:
        print(f"Платеж успешен: {webhook.contractId}")
        # Добавьте вашу бизнес-логику здесь
        
    elif webhook.eventType == WebhookEventType.SUBSCRIPTION_CANCELLED:
        print(f"Подписка отменена: {webhook.contractId}")
        # Добавьте вашу бизнес-логику здесь
    
    return {"status": "ok"}
```

## Конфигурация

Клиент может быть настроен несколькими способами:

### 1. Прямая конфигурация (рекомендуется)
```python
from lava_top_sdk import LavaClient, LavaClientConfig, LogLevel, LogFormat

config = LavaClientConfig(
    api_key='your-api-key',
    env='sandbox',  # или 'production'
    webhook_secret_key='your-webhook-secret',
    timeout=30,
    max_retries=3,
    logging_level=LogLevel.INFO,
    logging_format=LogFormat.JSON
)

client = LavaClient(config)
```

### 2. Переменные окружения
```bash
export LAVA_API_KEY="your-api-key"
export LAVA_ENV="sandbox"
```

```python
from lava_top_sdk import LavaClient

# Будет использовать переменные окружения
client = LavaClient()
```

### 3. Файл конфигурации
```json
{
    "api_key": "your-api-key",
    "env": "sandbox",
    "webhook_secret_key": "your-webhook-secret",
    "timeout": 30,
    "webhook": {
        "url": "https://your-domain.com/webhook",
        "secret": "your-webhook-secret",
        "events": ["payment.success", "payment.failed"]
    }
}
```

```python
client = LavaClient(config_path="config.json")
```

## Доступные методы

### Платежи и подписки

- `create_invoice()` - Создание инвойса для покупки контента
- `create_one_time_payment()` - Создание разового платежа
- `create_subscription()` - Создание подписки
- `get_invoice(invoice_id)` - Получение информации об инвойсе
- `cancel_subscription(contract_id, email)` - Отмена подписки

### Продукты

- `get_products()` - Получение списка продуктов
- `get_product(product_id)` - Получение продукта по ID
- `get_donations_url()` - Получение URL для донатов

### Вебхуки

- `verify_webhook_signature(payload, signature)` - Проверка подписи вебхука
- `parse_webhook(payload)` - Разбор данных вебхука

## Поддерживаемые валюты

- `Currency.RUB` - Российский рубль (доступен только BANK131)
- `Currency.USD` - Доллар США (UNLIMINT, PAYPAL, STRIPE)
- `Currency.EUR` - Евро (UNLIMINT, PAYPAL, STRIPE)

## Поддерживаемые методы оплаты

- `PaymentMethod.BANK131` - Для рублевых платежей
- `PaymentMethod.UNLIMINT` - Для USD/EUR
- `PaymentMethod.PAYPAL` - Для USD/EUR
- `PaymentMethod.STRIPE` - Для USD/EUR (только продукты)

## Типы подписок

- `Periodicity.ONE_TIME` - Разовый платеж
- `Periodicity.MONTHLY` - Ежемесячная подписка
- `Periodicity.PERIOD_90_DAYS` - Подписка на 90 дней
- `Periodicity.PERIOD_180_DAYS` - Подписка на 180 дней
- `Periodicity.PERIOD_YEAR` - Годовая подписка

## Обработка ошибок

```python
from lava_top_sdk import APIError, SubscriptionNotFoundError, SubscriptionValidationError

try:
    payment = client.create_one_time_payment(
        email="invalid-email",
        offer_id="invalid-offer-id",
        currency=Currency.RUB
    )
except APIError as e:
    print(f"API Error: {e.message}")
    print(f"Details: {e.details}")
except SubscriptionNotFoundError as e:
    print(f"Subscription not found: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Логгирование

Библиотека поддерживает различные уровни логгирования:

```python
from lava_top_sdk import LogLevel, LogFormat

config = LavaClientConfig(
    api_key='your-api-key',
    logging_level=LogLevel.DEBUG,  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    logging_format=LogFormat.JSON  # JSON или TEXT
)
```

## Примеры

Больше примеров доступно в папке `examples/`:

- `basic_usage.py` - Базовое использование клиента
- `webhook_server.py` - Сервер обработки вебхуков

## Тестирование

```bash
# Установка зависимостей для разработки
pip install -e ".[dev]"

# Запуск тестов
pytest

# Запуск тестов с покрытием
pytest --cov=src --cov-report=html
```

## Форматирование и линтинг

```bash
# Форматирование кода
black src/ tests/

# Проверка стиля
pylint src/
```

## Лицензия

MIT

## Ссылки

- [Документация API](https://gate.lava.top/docs)
- [Официальный сайт](https://lava.top)
- [GitHub репозиторий](https://github.com/lava-top/python-sdk)
