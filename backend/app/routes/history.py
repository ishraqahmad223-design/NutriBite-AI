"""Food scan history endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..models import Food, FoodHistory, User
from ..schemas import (
    FoodOut,
    HistoryCreate,
    HistoryItemOut,
    HistoryListResponse,
)
from ..user_service import get_or_create_default_user

router = APIRouter()


def _to_out(entry: FoodHistory) -> HistoryItemOut:
    return HistoryItemOut(
        id=entry.id,
        food=FoodOut.model_validate(entry.food),
        predicted_confidence=entry.predicted_confidence,
        scanned_at=entry.scanned_at,
    )


@router.post(
    "/history",
    response_model=HistoryItemOut,
    status_code=status.HTTP_201_CREATED,
    tags=["history"],
    summary="Save one scan",
    responses={404: {"description": "Food not found"}},
)
def save_history(
    payload: HistoryCreate, db: Session = Depends(get_db)
) -> HistoryItemOut:
    """Save a scan for the current user. Flutter sends food_id and confidence."""
    user: User = get_or_create_default_user(db)

    food = db.get(Food, payload.food_id)
    if food is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Food with id {payload.food_id} was not found.",
        )

    entry = FoodHistory(
        user_id=user.id,
        food_id=food.id,
        predicted_confidence=payload.predicted_confidence,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)

    return _to_out(entry)


@router.get(
    "/history",
    response_model=HistoryListResponse,
    tags=["history"],
    summary="List saved scans, newest first",
)
def list_history(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> HistoryListResponse:
    """Return the scan history of the current user."""
    user: User = get_or_create_default_user(db)

    entries = db.scalars(
        select(FoodHistory)
        .options(joinedload(FoodHistory.food))
        .where(FoodHistory.user_id == user.id)
        .order_by(FoodHistory.scanned_at.desc(), FoodHistory.id.desc())
        .limit(limit)
    ).all()

    items = [_to_out(entry) for entry in entries]
    return HistoryListResponse(count=len(items), items=items)
