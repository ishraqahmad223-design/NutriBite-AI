"""Food recommendation endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Food, User
from ..recommendations import recommend_foods
from ..schemas import (
    BlockedFoodOut,
    FoodOut,
    RecommendationItemOut,
    RecommendationRequest,
    RecommendationResponse,
)
from ..user_service import get_or_create_default_user

router = APIRouter()


@router.post(
    "/recommendations",
    response_model=RecommendationResponse,
    tags=["recommendations"],
    summary="Get food suggestions for the saved preferences",
)
def get_recommendations(
    payload: RecommendationRequest, db: Session = Depends(get_db)
) -> RecommendationResponse:
    """
    Use the stored preferences to filter and rank foods.

    An allergy or an "avoid" food always removes the food from the result.
    """
    user: User = get_or_create_default_user(db)
    preference = user.preference

    foods = list(db.scalars(select(Food)).all())

    result = recommend_foods(
        foods=foods,
        preference=preference,
        limit=payload.limit,
        exclude_food_ids=set(payload.exclude_food_ids),
    )

    rules = ["allergy block", "avoid list", "diet type", "preferred categories"]

    return RecommendationResponse(
        user_id=user.id,
        diet_type=preference.diet_type,
        applied_rules=rules,
        count=len(result.items),
        recommendations=[
            RecommendationItemOut(
                food=FoodOut.model_validate(item.food),
                score=item.score,
                reasons=item.reasons,
            )
            for item in result.items
        ],
        blocked=[
            BlockedFoodOut(
                food_id=item.food_id, food_name=item.food_name, reason=item.reason
            )
            for item in result.blocked
        ],
    )
