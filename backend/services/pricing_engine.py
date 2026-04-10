EXCHANGE_RATES = {
    "amazon": 0.92,
    "visa": 0.88,
    "mastercard": 0.88,
    "apple": 0.90,
    "google_play": 0.85,
    "steam": 0.80,
    "netflix": 0.75,
    "spotify": 0.75,
}

DEFAULT_RATE = 0.70
PLATFORM_FEE_PCT = 5.0
PROCESSING_FEE_PCT = 2.5


def calculate_pricing(issuer: str, balance: float) -> dict:
    issuer = issuer.lower().strip()
    exchange_rate = EXCHANGE_RATES.get(issuer, DEFAULT_RATE)

    offer_price = round(balance * exchange_rate, 2)
    trade_fee = round(offer_price * (PLATFORM_FEE_PCT / 100), 2)
    processing_fee = round(offer_price * (PROCESSING_FEE_PCT / 100), 2)
    final_payout = round(offer_price - trade_fee - processing_fee, 2)

    return {
        "offer_price": offer_price,
        "trade_fee": trade_fee,
        "processing_fee": processing_fee,
        "final_payout": final_payout,
        "exchange_rate": exchange_rate,
        "fee_breakdown": {
            "platform_fee_pct": PLATFORM_FEE_PCT,
            "processing_fee_pct": PROCESSING_FEE_PCT,
        },
    }
