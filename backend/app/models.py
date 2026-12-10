"""
SQLAlchemy models for NutriBite AI.

Tables: foods, users, preferences, food_history, favourites.

Schema note (one small addition to the agreed design):
Foods has an extra column `is_vegetarian`. The recommendation rules need to
know quickly if a food is vegetarian. Reading it from a column is simpler and
safer than searching the description text.
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from .database import Base


def utc_now() -> datetime:
    """Current UTC time, used as a default for created_at columns."""
    return datetime.now(timezone.utc)


class Food(Base):
    __tablename__ = "foods"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    # class_id is the label the ML model predicts, e.g. "chicken_biryani".
    class_id: Mapped[str] = mapped_column(String(60), nullable=False, unique=True, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    # JSON list of common ingredients. These are typical ingredients for the
    # dish, not verified ingredients of the exact plate in the photo.
    ingredients: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    cuisine: Mapped[str] = mapped_column(String(50), nullable=False)
    dietary_information: Mapped[str] = mapped_column(Text, nullable=False)
    allergen_notes: Mapped[str] = mapped_column(Text, nullable=False)
    is_vegetarian: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Relationships
    history_entries: Mapped[list["FoodHistory"]] = relationship(back_populates="food")
    favourites: Mapped[list["Favourite"]] = relationship(back_populates="food")

    def __repr__(self) -> str:
        return f"<Food {self.id} {self.class_id}>"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True)
    email: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)

    # Relationships
    preference: Mapped["Preference | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    history_entries: Mapped[list["FoodHistory"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    favourites: Mapped[list["Favourite"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<User {self.id} {self.username}>"


class Preference(Base):
    __tablename__ = "preferences"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    # "vegetarian" or "non_vegetarian"
    diet_type: Mapped[str] = mapped_column(String(20), nullable=False, default="non_vegetarian")
    # JSON lists of free-text values, e.g. ["haleem"], ["peanuts"], ["Curry"]
    foods_to_avoid: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    allergies: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    preferred_categories: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now, onupdate=utc_now
    )

    # Relationships
    user: Mapped["User"] = relationship(back_populates="preference")

    def __repr__(self) -> str:
        return f"<Preference user={self.user_id} {self.diet_type}>"


class FoodHistory(Base):
    __tablename__ = "food_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    food_id: Mapped[int] = mapped_column(
        ForeignKey("foods.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Confidence of the model prediction, between 0 and 1.
    predicted_confidence: Mapped[float] = mapped_column(Float, nullable=False)
    scanned_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="history_entries")
    food: Mapped["Food"] = relationship(back_populates="history_entries")

    def __repr__(self) -> str:
        return f"<FoodHistory {self.id} user={self.user_id} food={self.food_id}>"


class Favourite(Base):
    __tablename__ = "favourites"
    # One food can be a favourite only once per user.
    __table_args__ = (UniqueConstraint("user_id", "food_id", name="uq_favourite_user_food"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    food_id: Mapped[int] = mapped_column(
        ForeignKey("foods.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now)

    # Relationships
    user: Mapped["User"] = relationship(back_populates="favourites")
    food: Mapped["Food"] = relationship(back_populates="favourites")

    def __repr__(self) -> str:
        return f"<Favourite {self.id} user={self.user_id} food={self.food_id}>"
