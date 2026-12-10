"""
User handling.

For now there is no login. The app uses one default user ("guest"), and the
user is created the first time it is needed. Later, a register/login step can
replace this function without changing the rest of the backend.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Preference, User

DEFAULT_USERNAME = "guest"


def get_or_create_default_user(db: Session) -> User:
    """Return the default user, and create it with empty preferences if missing."""
    user = db.scalar(select(User).where(User.username == DEFAULT_USERNAME))

    if user is None:
        user = User(username=DEFAULT_USERNAME)
        db.add(user)
        db.commit()
        db.refresh(user)

    # Every user has one preference row. Create it if it is missing.
    if user.preference is None:
        db.add(Preference(user_id=user.id))
        db.commit()
        db.refresh(user)

    return user
