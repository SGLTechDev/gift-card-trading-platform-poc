# Gift Card Trading Platform POC

A production-quality proof of concept for a gift card trading platform. Users can validate gift cards, receive dynamic pricing offers, and process mock payments through a Stripe-like interface.

## Architecture

- **Backend**: Flask REST API with validation, pricing engine, and mock payment processing
- **Frontend**: React + TypeScript + Tailwind CSS multi-step wizard UI
- **Deployment**: Vercel (frontend) + Render (backend)

## Local Development Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- npm 9+

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env

# Run the server
python app.py
```

The API will be available at `http://localhost:5000`.

### Frontend

```bash
cd frontend
npm install

# Run dev server
npm run dev
```

The app will be available at `http://localhost:5173`.

### Environment Variables

#### Backend (`backend/.env`)

| Variable | Description | Default |
|---|---|---|
| `FLASK_ENV` | Environment mode | `development` |
| `SECRET_KEY` | Flask secret key | `your-secret-key-here` |
| `WEBHOOK_SECRET` | Webhook signature secret | `whsec_mock_secret` |
| `ALLOWED_ORIGINS` | CORS allowed origins (comma-separated) | `http://localhost:3000` |

#### Frontend

| Variable | Description | Default |
|---|---|---|
| `VITE_API_URL` | Backend API base URL | `http://localhost:5000` |

## Running Tests

```bash
cd backend
source venv/bin/activate
python -m pytest tests/ -v
```

## API Documentation

### Health Check

```
GET /health
Response: {"status": "healthy", "timestamp": "..."}
```

### Gift Card Validation

```
POST /api/validate
Content-Type: application/json

Request:
{
  "card_number": "4532015112830366",
  "issuer": "amazon",
  "balance": 50.00
}

Response (200):
{
  "valid": true,
  "issuer_name": "Amazon",
  "card_type": "retail",
  "errors": []
}

Response (422):
{
  "valid": false,
  "issuer_name": "",
  "card_type": "",
  "errors": [{"field": "card_number", "message": "Card number failed Luhn check"}]
}
```

Supported issuers: `amazon`, `visa`, `mastercard`, `apple`, `google_play`, `steam`, `netflix`, `spotify`

### Dynamic Pricing

```
POST /api/price
Content-Type: application/json

Request:
{
  "issuer": "amazon",
  "balance": 50.00,
  "card_number": "4532015112830366"
}

Response (200):
{
  "offer_price": 46.00,
  "trade_fee": 2.30,
  "processing_fee": 1.15,
  "final_payout": 42.55,
  "exchange_rate": 0.92,
  "fee_breakdown": {
    "platform_fee_pct": 5.0,
    "processing_fee_pct": 2.5
  }
}
```

Exchange rates by issuer: Amazon 92%, Visa/MC 88%, Apple 90%, Google Play 85%, Steam 80%, Netflix/Spotify 75%

### Payment Tokenization

```
POST /api/payment/tokenize
Content-Type: application/json

Request:
{
  "card_number": "4111111111111111",
  "exp_month": "12",
  "exp_year": "2025",
  "cvv": "123"
}

Response (200):
{
  "token": "tok_mock_abc123...",
  "last4": "1111",
  "brand": "visa"
}
```

### Payment Processing

```
POST /api/payment/process
Content-Type: application/json

Request:
{
  "token": "tok_mock_abc123...",
  "amount": 42.55,
  "gift_card_offer_id": "offer_123"
}

Response (200 - success):
{
  "transaction_id": "txn_abc123...",
  "status": "success",
  "message": "Payment processed successfully",
  "amount": 42.55,
  "timestamp": "2024-01-01T00:00:00"
}

Response (402 - failure):
{
  "transaction_id": null,
  "status": "failed",
  "message": "Card was declined by issuer",
  "error_code": "card_declined"
}
```

### Webhook (Mock Stripe)

```
POST /api/webhook
Content-Type: application/json
X-Webhook-Signature: <hmac-sha256-hex>

Request: Standard Stripe webhook payload with type and data.object

Handled events: payment_intent.succeeded, payment_intent.payment_failed, charge.refunded
```

## Deployment

### Frontend (Vercel)

1. Connect your GitHub repo to Vercel
2. Set root directory to `frontend`
3. Add environment variable `VITE_API_URL` pointing to your Render backend URL
4. Deploy

### Backend (Render)

1. Connect your GitHub repo to Render
2. The `render.yaml` will auto-configure the service
3. Environment variables `SECRET_KEY` and `WEBHOOK_SECRET` are auto-generated
4. Deploy

## Security

- All inputs are sanitized (HTML stripped, special characters removed)
- Card numbers are never logged or stored in full (last 4 digits only)
- CORS restricted to configured origins
- Rate limiting: 100 requests per hour per IP
- Webhook signature verification via HMAC-SHA256
- No SQL/raw queries (no injection vectors)
- XSS payloads rejected by validation
- Error responses never expose stack traces in production
