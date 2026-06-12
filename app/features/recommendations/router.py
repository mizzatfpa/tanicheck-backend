from fastapi import APIRouter

from app.features.recommendations.schemas import RecommendationRequest, RecommendationResponse
from app.features.recommendations.service import build_recommendation

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.post("", response_model=RecommendationResponse)
def create_recommendation(payload: RecommendationRequest) -> RecommendationResponse:
    return build_recommendation(
        predictions=payload.predictions,
        market_price=payload.market_price,
        quantity_kg=payload.quantity_kg,
    )

