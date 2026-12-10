"""
Loads the seed food data into the database.

The function is idempotent: it runs on every startup, but it only inserts
foods that are not in the database yet. Existing rows are not changed, so
manual edits in the database are not lost.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Food
from .seed_data import SEED_FOODS


def seed_foods(db: Session) -> int:
    """Insert missing foods. Returns the number of foods added."""
    existing_ids = set(db.scalars(select(Food.class_id)).all())

    added = 0
    for item in SEED_FOODS:
        if item["class_id"] in existing_ids:
            continue
        db.add(Food(**item))
        added += 1

    if added:
        db.commit()

    return added
