from math import floor

from app.features.recommendations.constants import (
    DEFAULT_REASON,
    DEFAULT_RISK_LEVEL,
    DEFAULT_RISK_TEXT,
    DEFAULT_TONE,
    HIGH_RISK_LEVEL,
    HIGH_RISK_REASON,
    HIGH_RISK_TEXT,
    HIGH_RISK_TONE,
    MEDIUM_RISK_LEVEL,
    MEDIUM_RISK_REASON,
    MEDIUM_RISK_TEXT,
    MEDIUM_RISK_TONE,
)
from app.features.recommendations.schemas import (
    Prediction,
    Probabilities,
    RecommendationResponse,
)


def clamp(value: float, minimum: float, maximum: float) -> float:
    return min(maximum, max(minimum, value))


def js_round(value: float) -> int:
    return floor(value + 0.5)


def round_price(value: float) -> int:
    step = 500 if value >= 10_000 else 100
    return max(step, js_round(value / step) * step)


def format_rupiah(value: float) -> str:
    return f"Rp{js_round(value):,}".replace(",", ".")


def build_negotiation_message(
    quantity_kg: float,
    market_price: float,
    fair_price: int,
    opening_bid: int,
    reason: str,
) -> str:
    quantity = f"{quantity_kg:g}"
    clean_reason = reason.strip().rstrip(".")
    return (
        f"Halo, saya tertarik beli tomat sekitar {quantity} kg. "
        f"Harga pasar yang saya pakai {format_rupiah(market_price)}/kg. "
        f"Setelah cek kualitas visual, harga wajar menurut TaniCheck sekitar "
        f"{format_rupiah(fair_price)}/kg. Saya ingin menawar di "
        f"{format_rupiah(opening_bid)}/kg. Alasannya: {clean_reason}."
    )


def normalize_label(label: str) -> str | None:
    normalized = label.strip().lower()
    if "bagus" in normalized:
        return "Bagus"
    if "sedang" in normalized:
        return "Sedang"
    if "busuk" in normalized:
        return "Busuk"
    return None


def build_recommendation(
    predictions: list[Prediction],
    market_price: float,
    quantity_kg: float,
) -> RecommendationResponse:
    probabilities = {"Bagus": 0.0, "Sedang": 0.0, "Busuk": 0.0}

    for prediction in predictions:
        label = normalize_label(prediction.class_name)
        if label:
            probabilities[label] = clamp(prediction.probability, 0, 1)

    top_label, top_confidence = max(probabilities.items(), key=lambda item: item[1])

    risk_level = DEFAULT_RISK_LEVEL
    tone = DEFAULT_TONE
    risk_text = DEFAULT_RISK_TEXT
    reason = DEFAULT_REASON

    if probabilities["Busuk"] >= 0.55:
        risk_level = HIGH_RISK_LEVEL
        tone = HIGH_RISK_TONE
        risk_text = HIGH_RISK_TEXT
        reason = HIGH_RISK_REASON
    elif probabilities["Sedang"] >= 0.45 or probabilities["Busuk"] >= 0.25:
        risk_level = MEDIUM_RISK_LEVEL
        tone = MEDIUM_RISK_TONE
        risk_text = MEDIUM_RISK_TEXT
        reason = MEDIUM_RISK_REASON

    quality_score = (
        probabilities["Bagus"] * 1.0
        + probabilities["Sedang"] * 0.7
        + probabilities["Busuk"] * 0.3
    )
    fair_price = round_price(market_price * quality_score)
    opening_bid = round_price(fair_price * 0.95)
    max_buy_price = round_price(fair_price * 1.03)

    grade_a = int(clamp(js_round(probabilities["Bagus"] * 70 + probabilities["Sedang"] * 25), 0, 100))
    grade_c = int(clamp(js_round(probabilities["Busuk"] * 80 + probabilities["Sedang"] * 10), 0, 100))
    if grade_a + grade_c > 100:
        scale = 100 / (grade_a + grade_c)
        grade_a = js_round(grade_a * scale)
        grade_c = js_round(grade_c * scale)
    grade_b = int(clamp(100 - grade_a - grade_c, 0, 100))

    return RecommendationResponse(
        probabilities=Probabilities(
            bagus=probabilities["Bagus"],
            sedang=probabilities["Sedang"],
            busuk=probabilities["Busuk"],
        ),
        top_label=top_label,
        top_confidence=top_confidence,
        grade_a=grade_a,
        grade_b=grade_b,
        grade_c=100 - grade_a - grade_b,
        quality_score=quality_score,
        fair_price=fair_price,
        opening_bid=opening_bid,
        max_buy_price=max_buy_price,
        total_fair_price=round_price(fair_price * quantity_kg),
        total_opening_bid=round_price(opening_bid * quantity_kg),
        total_max_buy_price=round_price(max_buy_price * quantity_kg),
        risk_level=risk_level,
        tone=tone,
        risk_text=risk_text,
        reason=reason,
        negotiation_message=build_negotiation_message(
            quantity_kg=quantity_kg,
            market_price=market_price,
            fair_price=fair_price,
            opening_bid=opening_bid,
            reason=reason,
        ),
    )
