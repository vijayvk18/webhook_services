# Webhook Services

A Django-based service for receiving, storing, processing, and retrying webhook events with idempotency and status tracking.

## Features

- Receive webhook events via REST API
- Idempotent event storage (duplicate event_id ignored)
- Status tracking: received, processed, failed
- Retry failed events
- Pagination and filtering for event listing
- Admin interface for event management

## Requirements

- Python 3.10+
- Django 6.0+
- Django REST Framework

## Quickstart: End-to-End Setup

### 1. Create and Activate a Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Apply Migrations & Initialize SQLite DB

```bash
python manage.py migrate
```

This will create and initialize the default SQLite database as configured in `webhook_project/settings.py`.

### 4. Create a Superuser (for Admin Interface)

```bash
python manage.py createsuperuser
```

### 5. Run the Development Server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/api/`.

## API Endpoints

- **POST /api/webhooks/**
  - Receive a webhook event.
  - Required fields: `event_id`, `event_type`, `payload` (JSON).
  - Duplicate `event_id` is ignored (idempotent).

- **GET /api/webhooks/**
  - List events. Supports `status`, `limit`, `offset` query params.

- **POST /api/webhooks/{event_id}/retry/**
  - Retry a failed or received event by `event_id`.

## Example Usage

### Send a Webhook Event

```bash
curl -X POST http://127.0.0.1:8000/api/webhooks/ \
  -H 'Content-Type: application/json' \
  -d '{"event_id": "4d518626-aeb5-47cf-bffc-1744824cd64f", "event_type": "order.created", "payload": {"order_id": 1}}'
```

### List Events

```bash
curl --location 'http://127.0.0.1:8000/api/webhooks/?status=failed&limit=5&offset=0'
```

### Retry a Failed Event

```bash
curl --location 'http://127.0.0.1:8000/api/webhooks/ece8027a-d3ac-474b-b027-9eaf0a10e287/retry' \
--header 'Content-Type: application/json' \
--data '{
    "payload": {
        "force_success": true
    }
}'
```

## Admin Interface

Start the server and visit `http://127.0.0.1:8000/admin/` to manage events (requires superuser).

## Running Tests

```bash
pytest
```

---

For more details, see the code in the `webhooks/` app.
