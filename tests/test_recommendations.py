from app.features.recommendations.schemas import Prediction
from app.features.recommendations.service import build_recommendation, normalize_label, round_price


def test_build_recommendation_matches_frontend_pricing_logic():
    result = build_recommendation(
        predictions=[
            Prediction(className="Bagus", probability=0.8),
            Prediction(className="Sedang", probability=0.15),
            Prediction(className="Busuk", probability=0.05),
        ],
        market_price=20_000,
        quantity_kg=10,
    )

    assert result.top_label == "Bagus"
    assert result.top_confidence == 0.8
    assert result.quality_score == 0.92
    assert result.fair_price == 18_500
    assert result.opening_bid == 17_500
    assert result.max_buy_price == 19_000
    assert result.total_fair_price == 185_000
    assert (result.grade_a, result.grade_b, result.grade_c) == (60, 34, 6)
    assert result.risk_level == "Rendah"
    assert "sekitar 10 kg" in result.negotiation_message
    assert "Rp18.500/kg" in result.negotiation_message


def test_high_risk_recommendation():
    result = build_recommendation(
        predictions=[Prediction(className="Tomat Busuk", probability=0.7)],
        market_price=20_000,
        quantity_kg=1,
    )

    assert result.top_label == "Busuk"
    assert result.risk_level == "Tinggi"
    assert result.tone == "alert"


def test_unknown_labels_are_ignored_and_probabilities_are_clamped():
    result = build_recommendation(
        predictions=[
            Prediction(className="Kualitas Bagus", probability=1.2),
            Prediction(className="Unknown", probability=0.9),
            Prediction(className="Busuk", probability=-0.2),
        ],
        market_price=10_000,
        quantity_kg=1,
    )

    assert result.probabilities.bagus == 1
    assert result.probabilities.busuk == 0
    assert result.top_label == "Bagus"


def test_round_price_matches_javascript_rounding():
    assert round_price(10_250) == 10_500
    assert round_price(9_950) == 10_000


def test_normalize_label():
    assert normalize_label("  TOMAT BAGUS ") == "Bagus"
    assert normalize_label("unknown") is None


def test_recommendation_endpoint(client, recommendation_payload):
    response = client.post("/api/v1/recommendations", json=recommendation_payload)

    assert response.status_code == 200
    assert response.json()["topLabel"] == "Bagus"
    assert response.json()["fairPrice"] == 18_500


def test_recommendation_endpoint_validates_transaction_input(client, recommendation_payload):
    recommendation_payload["marketPrice"] = 0
    recommendation_payload["marketLocation"] = "  "

    response = client.post("/api/v1/recommendations", json=recommendation_payload)

    assert response.status_code == 422
