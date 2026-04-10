import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app(testing=True)
    with app.test_client() as client:
        yield client


def test_valid_card(client):
    resp = client.post("/api/validate", json={
        "card_number": "4532015112830366",
        "issuer": "amazon",
        "balance": 50.00,
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["valid"] is True
    assert data["issuer_name"] == "Amazon"
    assert data["card_type"] == "retail"
    assert data["errors"] == []


def test_luhn_check_fail(client):
    resp = client.post("/api/validate", json={
        "card_number": "1234567890123456",
        "issuer": "visa",
        "balance": 25.00,
    })
    assert resp.status_code == 422
    data = resp.get_json()
    assert data["valid"] is False
    errors = {e["field"]: e["message"] for e in data["errors"]}
    assert "card_number" in errors
    assert "Luhn" in errors["card_number"]


def test_unsupported_issuer(client):
    resp = client.post("/api/validate", json={
        "card_number": "4532015112830366",
        "issuer": "walmart",
        "balance": 50.00,
    })
    assert resp.status_code == 422
    data = resp.get_json()
    assert data["valid"] is False
    errors = {e["field"]: e["message"] for e in data["errors"]}
    assert "issuer" in errors


def test_balance_too_low(client):
    resp = client.post("/api/validate", json={
        "card_number": "4532015112830366",
        "issuer": "amazon",
        "balance": 0.50,
    })
    assert resp.status_code == 422
    data = resp.get_json()
    assert data["valid"] is False
    errors = {e["field"]: e["message"] for e in data["errors"]}
    assert "balance" in errors


def test_balance_too_high(client):
    resp = client.post("/api/validate", json={
        "card_number": "4532015112830366",
        "issuer": "amazon",
        "balance": 5000.00,
    })
    assert resp.status_code == 422
    data = resp.get_json()
    assert data["valid"] is False
    errors = {e["field"]: e["message"] for e in data["errors"]}
    assert "balance" in errors


def test_xss_injection_attempt(client):
    resp = client.post("/api/validate", json={
        "card_number": "<script>alert('xss')</script>",
        "issuer": "<img onerror=alert(1)>",
        "balance": 50.00,
    })
    assert resp.status_code == 422
    data = resp.get_json()
    assert data["valid"] is False
    # Make sure the response doesn't contain the script tag
    response_str = str(data)
    assert "<script>" not in response_str
    assert "<img" not in response_str


def test_sql_injection_attempt(client):
    resp = client.post("/api/validate", json={
        "card_number": "'; DROP TABLE cards; --",
        "issuer": "' OR 1=1 --",
        "balance": 50.00,
    })
    assert resp.status_code == 422
    data = resp.get_json()
    assert data["valid"] is False


def test_card_number_too_short(client):
    resp = client.post("/api/validate", json={
        "card_number": "123456",
        "issuer": "visa",
        "balance": 50.00,
    })
    assert resp.status_code == 422
    data = resp.get_json()
    assert data["valid"] is False


def test_missing_json_body(client):
    resp = client.post("/api/validate", data="not json", content_type="text/plain")
    assert resp.status_code == 400


def test_issuer_case_insensitive(client):
    resp = client.post("/api/validate", json={
        "card_number": "4532015112830366",
        "issuer": "AMAZON",
        "balance": 50.00,
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["valid"] is True


def test_card_number_with_spaces(client):
    resp = client.post("/api/validate", json={
        "card_number": "4532 0151 1283 0366",
        "issuer": "amazon",
        "balance": 50.00,
    })
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["valid"] is True
