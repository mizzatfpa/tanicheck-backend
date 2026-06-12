from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(word.capitalize() for word in rest)


class ApiModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class Prediction(ApiModel):
    class_name: str = Field(min_length=1)
    probability: float


class RecommendationRequest(ApiModel):
    predictions: list[Prediction] = Field(min_length=1)
    market_price: float = Field(gt=0, le=1_000_000)
    quantity_kg: float = Field(gt=0, le=100_000)
    market_location: str = Field(min_length=1)

    @field_validator("market_location")
    @classmethod
    def validate_market_location(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Market location cannot be empty")
        return value.strip()


class Probabilities(ApiModel):
    bagus: float = Field(alias="Bagus")
    sedang: float = Field(alias="Sedang")
    busuk: float = Field(alias="Busuk")


class RecommendationResponse(ApiModel):
    probabilities: Probabilities
    top_label: Literal["Bagus", "Sedang", "Busuk"]
    top_confidence: float
    grade_a: int
    grade_b: int
    grade_c: int
    quality_score: float
    fair_price: int
    opening_bid: int
    max_buy_price: int
    total_fair_price: int
    total_opening_bid: int
    total_max_buy_price: int
    risk_level: Literal["Rendah", "Sedang", "Tinggi"]
    tone: Literal["success", "warning", "alert"]
    risk_text: str
    reason: str
    negotiation_message: str
