import os

from flask import Blueprint, jsonify, request, abort

from services.payment_processor import (
    tokenize_card,
    process_payment,
    verify_webhook_signature,
)

payments_bp = Blueprint("payments", __name__)


@payments_bp.route("/api/payment/tokenize", methods=["POST"])
def tokenize():
    data = request.get_json(silent=True)
    if not data:
        abort(400, description="Request body must be valid JSON")

    card_number = data.get("card_number", "").replace(" ", "").replace("-", "")
    exp_month = str(data.get("exp_month", "")).strip()
    exp_year = str(data.get("exp_year", "")).strip()
    cvv = str(data.get("cvv", "")).strip()

    # Validate required fields
    if not card_number or not exp_month or not exp_year or not cvv:
        abort(400, description="Missing required fields: card_number, exp_month, exp_year, cvv")

    if not card_number.isdigit() or len(card_number) < 13 or len(card_number) > 19:
        abort(422, description="Invalid card number format")

    if not exp_month.isdigit() or int(exp_month) < 1 or int(exp_month) > 12:
        abort(422, description="Invalid expiration month")

    if not exp_year.isdigit() or len(exp_year) not in (2, 4):
        abort(422, description="Invalid expiration year")

    if not cvv.isdigit() or len(cvv) not in (3, 4):
        abort(422, description="Invalid CVV")

    result = tokenize_card(card_number, exp_month, exp_year, cvv)
    return jsonify(result), 200


@payments_bp.route("/api/payment/process", methods=["POST"])
def process():
    data = request.get_json(silent=True)
    if not data:
        abort(400, description="Request body must be valid JSON")

    token = data.get("token", "").strip()
    amount = data.get("amount")
    gift_card_offer_id = data.get("gift_card_offer_id", "").strip()

    if not token:
        abort(400, description="Missing required field: token")
    if amount is None:
        abort(400, description="Missing required field: amount")

    try:
        amount = float(amount)
    except (TypeError, ValueError):
        abort(400, description="Amount must be a valid number")

    if amount <= 0:
        abort(422, description="Amount must be positive")

    result = process_payment(token, amount, gift_card_offer_id)
    status_code = 200 if result["status"] == "success" else 402
    return jsonify(result), status_code


@payments_bp.route("/api/webhook", methods=["POST"])
def webhook():
    signature = request.headers.get("X-Webhook-Signature", "")
    webhook_secret = os.getenv("WEBHOOK_SECRET", "whsec_mock_secret")

    payload = request.get_data()

    if not verify_webhook_signature(payload, signature, webhook_secret):
        return jsonify({"error": "Invalid webhook signature"}), 400

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid payload"}), 400

    event_type = data.get("type", "")
    handled_events = [
        "payment_intent.succeeded",
        "payment_intent.payment_failed",
        "charge.refunded",
    ]

    if event_type not in handled_events:
        return jsonify({"received": True, "handled": False, "message": f"Unhandled event type: {event_type}"}), 200

    # Process the event
    event_object = data.get("data", {}).get("object", {})

    if event_type == "payment_intent.succeeded":
        return jsonify({"received": True, "handled": True, "status": "payment_confirmed", "id": event_object.get("id")}), 200
    elif event_type == "payment_intent.payment_failed":
        return jsonify({"received": True, "handled": True, "status": "payment_failed", "id": event_object.get("id")}), 200
    elif event_type == "charge.refunded":
        return jsonify({"received": True, "handled": True, "status": "refund_processed", "id": event_object.get("id")}), 200

    return jsonify({"received": True}), 200
