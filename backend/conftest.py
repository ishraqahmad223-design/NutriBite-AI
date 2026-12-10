"""
Shared pytest setup.

The tests use a SEPARATE SQLite file in the system temp folder, so your real
backend/nutribite.db is never touched. The environment variable must be set
before the app modules are imported, because the engine is built at import.
"""

import os
import tempfile
from pathlib import Path

import pytest

TEST_DB_PATH = Path(tempfile.mkdtemp(prefix="nutribite_test_")) / "test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH}"

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import delete, select  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Favourite, Food, FoodHistory, Preference  # noqa: E402


@pytest.fixture(scope="session")
def client() -> TestClient:
    """Test client. The `with` block runs the startup code (tables + seeds)."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def food_ids(client: TestClient) -> dict[str, int]:
    """class_id -> food id, taken from the seeded test database."""
    with SessionLocal() as db:
        return {food.class_id: food.id for food in db.scalars(select(Food)).all()}


@pytest.fixture(autouse=True)
def clean_state(client: TestClient):
    """After every test: empty history and favourites, reset preferences."""
    yield
    with SessionLocal() as db:
        db.execute(delete(FoodHistory))
        db.execute(delete(Favourite))
        for preference in db.scalars(select(Preference)).all():
            preference.diet_type = "non_vegetarian"
            preference.foods_to_avoid = []
            preference.allergies = []
            preference.preferred_categories = []
        db.commit()
