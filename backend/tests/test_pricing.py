import pytest
from app import create_app
from services.pricing_engine import calculate_pricing, EXCHANGE_RATES


@pytest.fixture
def client():
    app = create_app(testing=True)
    with app.test_client() as client:
        yield client


class TestPricingEngine:
    """Unit tests for the pricing engine logic."""

    def test_amazon_rate(self):
        result = calculate_pricing("amazon", 100.00)
        assert result["exchange_rate"] == 0.92
        assert result["offer_price"] == 92.00

    def test_visa_rate(self):
        result = calculate_pricing("visa", 100.00)
        assert result["exchange_rate"] == 0.88
        assert result["offer_price"] == 88.00

    def test_mastercard_rate(self):
        result = calculate_pricing("mastercard", 100.00)
        assert result["exchange_rate"] == 0.88
        assert result["offer_price"] == 88.00

    def test_apple_rate(self):
        result = calculate_pricing("apple", 100.00)
        assert result["exchange_rate"] == 0.90
        assert result["offer_price"] == 90.00

    def test_google_play_rate(self):
        result = calculate_pricing("google_play", 100.00)
        assert result["exchange_rate"] == 0.85
        assert result["offer_price"] == 85.00

    def test_steam_rate(self):
        result = calculate_pricing("steam", 100.00)
        assert result["exchange_rate"] == 0.80
        assert result["offer_price"] == 80.00

    def test_netflix_rate(self):
        result = calculate_pricing("netflix", 100.00)
        assert result["exchange_rate"] == 0.75
        assert result["offer_price"] == 75.00

    def test_spotify_rate(self):
        result = calculate_pricing("spotify", 100.00)
        assert result["exchange_rate"] == 0.75
        assert result["offer_price"] == 75.00

    def test_default_rate_unknown_issuer(self):
        result = calculate_pricing("unknown_brand", 100.00)
        assert result["exchange_rate"] == 0.70
        assert result["offer_price"] == 70.00

    def test_fee_calculations(self):
        result = calculate_pricing("amazon", 100.00)
        # offer = 100 * 0.92 = 92.00
        # trade_fee = 92.00 * 0.05 = 4.60
        # processing_fee = 92.00 * 0.025 = 2.30
        # payout = 92.00 - 4.60 - 2.30 = 85.10
        assert result["trade_fee"] == 4.60
        assert result["processing_fee"] == 2.30
        assert result["final_payout"] == 85.10
        assert result["fee_breakdown"]["platform_fee_pct"] == 5.0
        assert result["fee_breakdown"]["processing_fee_pct"] == 2.5

    def test_minimum_balance(self):
        result = calculate_pricing("amazon", 1.00)
        assert result["offer_price"] == 0.92
        assert result["final_payout"] > 0

    def test_maximum_balance(self):
        result = calculate_pricing("amazon", 2000.00)
        assert result["offer_price"] == 1840.00
        assert result["final_payout"] == round(1840.00 - 92.00 - 46.00, 2)


class TestPricingEndpoint:
    """Integration tests for the pricing API endpoint."""

    def test_pricing_endpoint(self, client):
        resp = client.post("/api/price", json={
            "issuer": "amazon",
            "balance": 50.00,
            "card_number": "4532015112830366",
        })
        assert resp.status_code == 200
        data = resp.get_json()
        assert "offer_price" in data
        assert "final_payout" in data
        assert "fee_breakdown" in data

    def test_pricing_invalid_card(self, client):
        resp = client.post("/api/price", json={
            "issuer": "amazon",
            "balance": 50.00,
            "card_number": "1234567890123456",
        })
        assert resp.status_code == 422

    def test_pricing_missing_fields(self, client):
        resp = client.post("/api/price", json={"issuer": "amazon"})
        assert resp.status_code == 400

    def test_pricing_invalid_balance(self, client):
        resp = client.post("/api/price", json={
            "issuer": "amazon",
            "balance": "not_a_number",
            "card_number": "4532015112830366",
        })
        assert resp.status_code == 400
