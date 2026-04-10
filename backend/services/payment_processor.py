import hashlib
import hmac
import random
import uuid
from datetime import datetime


# In-memory token store (for POC only)
_token_store = {}

FAILURE_REASONS = [
    {"code": "insufficient_funds", "message": "Insufficient funds on payment method"},
    {"code": "card_declined", "message": "Card was declined by issuer"},
    {"code": "processing_error", "message": "Payment processing error, please retry"},
]


def detect_brand(card_number: str) -> str:
    if card_number.startswith("4"):
        return "visa"
    if card_number.startswith(("51", "52", "53", "54", "55")):
        return "mastercard"
    if card_number.startswith(("34", "37")):
        return "amex"
    return "unknown"


def tokenize_card(card_number: str, exp_month: str, exp_year: str, cvv: str) -> dict:
    # Sanitize - strip spaces/dashes
    card_number = card_number.replace(" ", "").replace("-", "")

    last4 = card_number[-4:]
    brand = detect_brand(card_number)
    token = f"tok_mock_{uuid.uuid4().hex[:16]}"

    # Store only non-sensitive data with the token
    _token_store[token] = {
        "last4": last4,
        "brand": brand,
        "exp_month": exp_month,
        "exp_year": exp_year,
        "created_at": datetime.utcnow().isoformat(),
    }

    return {
        "token": token,
        "last4": last4,
        "brand": brand,
    }


def process_payment(token: str, amount: float, gift_card_offer_id: str) -> dict:
    if token not in _token_store:
        return {
            "transaction_id": None,
            "status": "failed",
            "message": "Invalid payment token",
        }

    # 90% success rate simulation
    if random.random() < 0.9:
        txn_id = f"txn_{uuid.uuid4().hex[:16]}"
        return {
            "transaction_id": txn_id,
            "status": "success",
            "message": "Payment processed successfully",
            "amount": amount,
            "gift_card_offer_id": gift_card_offer_id,
            "timestamp": datetime.utcnow().isoformat(),
        }
    else:
        failure = random.choice(FAILURE_REASONS)
        return {
            "transaction_id": None,
            "status": "failed",
            "message": failure["message"],
            "error_code": failure["code"],
        }


def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(
        secret.encode("utf-8"),
        payload,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


def get_token_store():
    """Expose token store for testing."""
    return _token_store


def clear_token_store():
    """Clear token store for testing."""
    _token_store.clear()
