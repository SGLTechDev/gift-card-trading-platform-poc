import re

SUPPORTED_ISSUERS = [
    "amazon", "visa", "mastercard", "apple",
    "google_play", "steam", "netflix", "spotify",
]

ISSUER_DISPLAY_NAMES = {
    "amazon": "Amazon",
    "visa": "Visa",
    "mastercard": "Mastercard",
    "apple": "Apple",
    "google_play": "Google Play",
    "steam": "Steam",
    "netflix": "Netflix",
    "spotify": "Spotify",
}

ISSUER_CARD_TYPES = {
    "amazon": "retail",
    "visa": "prepaid",
    "mastercard": "prepaid",
    "apple": "digital",
    "google_play": "digital",
    "steam": "gaming",
    "netflix": "subscription",
    "spotify": "subscription",
}


def luhn_check(card_number: str) -> bool:
    digits = [int(d) for d in card_number]
    digits.reverse()
    total = 0
    for i, d in enumerate(digits):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def sanitize_input(value: str) -> str:
    if not isinstance(value, str):
        return ""
    # Strip whitespace and remove any HTML/script tags
    value = value.strip()
    value = re.sub(r"<[^>]*>", "", value)
    value = re.sub(r"[;&|`$]", "", value)
    return value


def validate_card(card_number: str, issuer: str, balance) -> dict:
    errors = []

    # Sanitize inputs
    card_number = sanitize_input(str(card_number)).replace(" ", "").replace("-", "")
    issuer = sanitize_input(str(issuer)).lower().strip()

    # Validate card number
    if not card_number:
        errors.append({"field": "card_number", "message": "Card number is required"})
    elif not card_number.isdigit():
        errors.append({"field": "card_number", "message": "Card number must contain only digits"})
    elif len(card_number) < 16 or len(card_number) > 19:
        errors.append({"field": "card_number", "message": "Card number must be 16-19 digits"})
    elif not luhn_check(card_number):
        errors.append({"field": "card_number", "message": "Card number failed Luhn check"})

    # Validate issuer
    if not issuer:
        errors.append({"field": "issuer", "message": "Issuer is required"})
    elif issuer not in SUPPORTED_ISSUERS:
        errors.append({
            "field": "issuer",
            "message": f"Unsupported issuer. Supported: {', '.join(SUPPORTED_ISSUERS)}",
        })

    # Validate balance
    try:
        balance = float(balance)
        if balance < 1.00:
            errors.append({"field": "balance", "message": "Balance must be at least $1.00"})
        elif balance > 2000.00:
            errors.append({"field": "balance", "message": "Balance must not exceed $2,000.00"})
    except (TypeError, ValueError):
        errors.append({"field": "balance", "message": "Balance must be a valid number"})

    valid = len(errors) == 0

    result = {
        "valid": valid,
        "issuer_name": ISSUER_DISPLAY_NAMES.get(issuer, "") if valid else "",
        "card_type": ISSUER_CARD_TYPES.get(issuer, "") if valid else "",
        "errors": errors,
    }

    return result
