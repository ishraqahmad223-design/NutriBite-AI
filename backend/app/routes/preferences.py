"""User preference endpoints. There is one user for now (the default user)."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Preference, User
from ..schemas import PreferenceOut, PreferenceUpdate
from ..user_service import get_or_create_default_user

router = APIRouter()


@router.get(
    "/preferences",
    response_model=PreferenceOut,
    tags=["preferences"],
    summary="Get the saved preferences",
)
def get_preferences(db: Session = Depends(get_db)) -> Preference:
    """Return the preference row. It is created empty the first time."""
    user: User = get_or_create_default_user(db)
    return user.preference  # type: ignore[return-value]


@router.put(
    "/preferences",
    response_model=PreferenceOut,
    tags=["preferences"],
    summary="Replace the saved preferences",
)
def update_preferences(
    payload: PreferenceUpdate, db: Session = Depends(get_db)
) -> Preference:
    """Replace all preference values. Send the full list every time."""
    user: User = get_or_create_default_user(db)
    preference = user.preference

    preference.diet_type = payload.diet_type
    preference.foods_to_avoid = payload.foods_to_avoid
    preference.allergies = payload.allergies
    preference.preferred_categories = payload.preferred_categories

    db.commit()
    db.refresh(preference)
    return preference
