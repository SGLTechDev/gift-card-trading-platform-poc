from flask import Blueprint, jsonify, request, abort

from services.card_validator import validate_card

validation_bp = Blueprint("validation", __name__)


@validation_bp.route("/api/validate", methods=["POST"])
def validate():
    data = request.get_json(silent=True)
    if not data:
        abort(400, description="Request body must be valid JSON")

    card_number = data.get("card_number", "")
    issuer = data.get("issuer", "")
    balance = data.get("balance")

    if balance is None:
        abort(400, description="Missing required field: balance")

    result = validate_card(card_number, issuer, balance)
    status_code = 200 if result["valid"] else 422
    return jsonify(result), status_code
