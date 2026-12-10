"""Food information endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Food
from ..schemas import FoodOut

router = APIRouter()


@router.get(
    "/foods/{food_id}",
    response_model=FoodOut,
    tags=["foods"],
    summary="Get food information by id",
    responses={404: {"description": "Food not found"}},
)
def get_food(food_id: int, db: Session = Depends(get_db)) -> Food:
    """Return one food row. Flutter uses the id from a prediction response."""
    food = db.get(Food, food_id)

    if food is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Food with id {food_id} was not found.",
        )

    return food
