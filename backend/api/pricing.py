from flask import Blueprint, jsonify, request, abort

from services.card_validator import validate_card
from services.pricing_engine import calculate_pricing

pricing_bp = Blueprint("pricing", __name__)


@pricing_bp.route("/api/price", methods=["POST"])
def price():
    data = request.get_json(silent=True)
    if not data:
        abort(400, description="Request body must be valid JSON")

    issuer = data.get("issuer", "").strip().lower()
    balance = data.get("balance")
    card_number = data.get("card_number", "")

    if not issuer or balance is None:
        abort(400, description="Missing required fields: issuer, balance")

    try:
        balance = float(balance)
    except (TypeError, ValueError):
        abort(400, description="Balance must be a valid number")

    if balance < 1.00 or balance > 2000.00:
        abort(422, description="Balance must be between $1.00 and $2,000.00")

    # Validate the card first
    validation = validate_card(card_number, issuer, balance)
    if not validation["valid"]:
        return jsonify({"error": "Invalid card details", "validation_errors": validation["errors"]}), 422

    pricing = calculate_pricing(issuer, balance)
    return jsonify(pricing), 200
