import hashlib
import hmac
import json

import pytest
from app import create_app
from services.payment_processor import clear_token_store, get_token_store


@pytest.fixture
def client():
    app = create_app(testing=True)
    with app.test_client() as client:
        clear_token_store()
        yield client


class TestTokenization:

    def test_tokenize_masks_card(self, client):
        resp = client.post("/api/payment/tokenize", json={
            "card_number": "4111111111111111",
            "exp_month": "12",
            "exp_year": "2025",
            "cvv": "123",
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["last4"] == "1111"
        assert data["token"].startswith("tok_mock_")
        assert data["brand"] == "visa"
        # Full card number must not be in response
        assert "4111111111111111" not in json.dumps(data)

    def test_tokenize_mastercard(self, client):
        resp = client.post("/api/payment/tokenize", json={
            "card_number": "5500000000000004",
            "exp_month": "06",
            "exp_year": "2026",
            "cvv": "456",
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["brand"] == "mastercard"
        assert data["last4"] == "0004"

    def test_tokenize_amex(self, client):
        resp = client.post("/api/payment/tokenize", json={
            "card_number": "340000000000009",
            "exp_month": "01",
            "exp_year": "2027",
            "cvv": "1234",
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["brand"] == "amex"

    def test_tokenize_stores_no_full_number(self, client):
        client.post("/api/payment/tokenize", json={
            "card_number": "4111111111111111",
            "exp_month": "12",
            "exp_year": "2025",
            "cvv": "123",
        })
        store = get_token_store()
        for token_data in store.values():
            assert "4111111111111111" not in json.dumps(token_data)
            assert token_data["last4"] == "1111"

    def test_tokenize_missing_fields(self, client):
        resp = client.post("/api/payment/tokenize", json={
            "card_number": "4111111111111111",
        })
        assert resp.status_code == 400

    def test_tokenize_invalid_card(self, client):
        resp = client.post("/api/payment/tokenize", json={
            "card_number": "abc",
            "exp_month": "12",
            "exp_year": "2025",
            "cvv": "123",
        })
        assert resp.status_code == 422


class TestPaymentProcessing:

    def _get_token(self, client):
        resp = client.post("/api/payment/tokenize", json={
            "card_number": "4111111111111111",
            "exp_month": "12",
            "exp_year": "2025",
            "cvv": "123",
        })
        return resp.get_json()["token"]

    def test_process_returns_valid_status(self, client):
        token = self._get_token(client)
        resp = client.post("/api/payment/process", json={
            "token": token,
            "amount": 38.75,
            "gift_card_offer_id": "offer_123",
        })
        data = resp.get_json()
        assert data["status"] in ("success", "failed")
        if data["status"] == "success":
            assert resp.status_code == 200
            assert data["transaction_id"].startswith("txn_")
            assert data["amount"] == 38.75
        else:
            assert resp.status_code == 402
            assert "error_code" in data

    def test_process_invalid_token(self, client):
        resp = client.post("/api/payment/process", json={
            "token": "tok_invalid_xxx",
            "amount": 10.00,
            "gift_card_offer_id": "offer_456",
        })
        assert resp.status_code == 402
        data = resp.get_json()
        assert data["status"] == "failed"

    def test_process_missing_token(self, client):
        resp = client.post("/api/payment/process", json={
            "amount": 10.00,
        })
        assert resp.status_code == 400

    def test_process_negative_amount(self, client):
        token = self._get_token(client)
        resp = client.post("/api/payment/process", json={
            "token": token,
            "amount": -5.00,
            "gift_card_offer_id": "offer_789",
        })
        assert resp.status_code == 422


class TestWebhook:

    def _make_signature(self, payload: bytes, secret: str = "whsec_mock_secret") -> str:
        return hmac.new(
            secret.encode("utf-8"),
            payload,
            hashlib.sha256,
        ).hexdigest()

    def test_webhook_valid_signature(self, client):
        payload = json.dumps({
            "type": "payment_intent.succeeded",
            "data": {"object": {"id": "pi_123"}},
        }).encode()
        sig = self._make_signature(payload)

        resp = client.post(
            "/api/webhook",
            data=payload,
            content_type="application/json",
            headers={"X-Webhook-Signature": sig},
        )
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["handled"] is True
        assert data["status"] == "payment_confirmed"

    def test_webhook_invalid_signature(self, client):
        payload = json.dumps({
            "type": "payment_intent.succeeded",
            "data": {"object": {"id": "pi_123"}},
        }).encode()

        resp = client.post(
            "/api/webhook",
            data=payload,
            content_type="application/json",
            headers={"X-Webhook-Signature": "invalid_sig"},
        )
        assert resp.status_code == 400

    def test_webhook_payment_failed(self, client):
        payload = json.dumps({
            "type": "payment_intent.payment_failed",
            "data": {"object": {"id": "pi_456"}},
        }).encode()
        sig = self._make_signature(payload)

        resp = client.post(
            "/api/webhook",
            data=payload,
            content_type="application/json",
            headers={"X-Webhook-Signature": sig},
        )
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["status"] == "payment_failed"

    def test_webhook_charge_refunded(self, client):
        payload = json.dumps({
            "type": "charge.refunded",
            "data": {"object": {"id": "ch_789"}},
        }).encode()
        sig = self._make_signature(payload)

        resp = client.post(
            "/api/webhook",
            data=payload,
            content_type="application/json",
            headers={"X-Webhook-Signature": sig},
        )
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["status"] == "refund_processed"

    def test_webhook_unhandled_event(self, client):
        payload = json.dumps({
            "type": "customer.created",
            "data": {"object": {"id": "cus_123"}},
        }).encode()
        sig = self._make_signature(payload)

        resp = client.post(
            "/api/webhook",
            data=payload,
            content_type="application/json",
            headers={"X-Webhook-Signature": sig},
        )
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["handled"] is False
