"""Favourite food endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Favourite, Food, User
from ..schemas import (
    FavouriteCreate,
    FavouriteListResponse,
    FavouriteOut,
    FoodOut,
)
from ..user_service import get_or_create_default_user

router = APIRouter()


def _to_out(favourite: Favourite) -> FavouriteOut:
    return FavouriteOut(
        id=favourite.id,
        food=FoodOut.model_validate(favourite.food),
        created_at=favourite.created_at,
    )


@router.post(
    "/favourites",
    response_model=FavouriteOut,
    tags=["favourites"],
    summary="Mark a food as favourite",
    responses={
        200: {"description": "The food was already a favourite; nothing changed"},
        201: {"description": "The food was added"},
        404: {"description": "Food not found"},
    },
)
def add_favourite(
    payload: FavouriteCreate, response: Response, db: Session = Depends(get_db)
) -> FavouriteOut:
    """Add a favourite. Calling it twice is safe and returns the same row."""
    user: User = get_or_create_default_user(db)

    food = db.get(Food, payload.food_id)
    if food is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Food with id {payload.food_id} was not found.",
        )

    existing = db.scalar(
        select(Favourite).where(
            Favourite.user_id == user.id, Favourite.food_id == food.id
        )
    )
    if existing is not None:
        response.status_code = status.HTTP_200_OK
        return _to_out(existing)

    favourite = Favourite(user_id=user.id, food_id=food.id)
    db.add(favourite)
    db.commit()
    db.refresh(favourite)

    response.status_code = status.HTTP_201_CREATED
    return _to_out(favourite)


@router.get(
    "/favourites",
    response_model=FavouriteListResponse,
    tags=["favourites"],
    summary="List favourite foods, newest first",
)
def list_favourites(db: Session = Depends(get_db)) -> FavouriteListResponse:
    """Return all favourites of the current user."""
    user: User = get_or_create_default_user(db)

    favourites = db.scalars(
        select(Favourite)
        .options(joinedload(Favourite.food))
        .where(Favourite.user_id == user.id)
        .order_by(Favourite.created_at.desc(), Favourite.id.desc())
    ).all()

    items = [_to_out(favourite) for favourite in favourites]
    return FavouriteListResponse(count=len(items), items=items)


@router.delete(
    "/favourites/{food_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["favourites"],
    summary="Remove a food from favourites",
    responses={404: {"description": "Food is not a favourite"}},
)
def remove_favourite(food_id: int, db: Session = Depends(get_db)) -> Response:
    """Remove one favourite by food id. Returns 204 with no body."""
    user: User = get_or_create_default_user(db)

    favourite = db.scalar(
        select(Favourite).where(
            Favourite.user_id == user.id, Favourite.food_id == food_id
        )
    )
    if favourite is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Food {food_id} is not in your favourites.",
        )

    db.delete(favourite)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
