"""
JSON schemas for the API.

These shapes are the contract with the Flutter app. The Flutter developer
should use exactly these field names.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


DIET_TYPES = ("vegetarian", "non_vegetarian")


class FoodOut(BaseModel):
    """Food information returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    class_id: str
    description: str
    ingredients: list[str] = Field(
        description="Common ingredients for this dish, not verified for one plate."
    )
    category: str
    cuisine: str
    dietary_information: str
    allergen_notes: str
    is_vegetarian: bool


class PredictionResponse(BaseModel):
    """Result of POST /predict."""

    food_name: str
    confidence: float = Field(ge=0.0, le=1.0)
    class_id: str
    food: FoodOut
    is_mock: bool = Field(
        description="True while the backend uses the mock predictor instead of the trained model."
    )


class AlternativePrediction(BaseModel):
    """One lower-ranked class guess."""

    class_id: str
    confidence: float = Field(ge=0.0, le=1.0)


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class ErrorResponse(BaseModel):
    detail: str


class ScanMeta(BaseModel):
    """Optional metadata about an uploaded image, useful for debugging."""

    filename: str
    content_type: str
    size_bytes: int
    width: int
    height: int
    received_at: datetime = Field(default_factory=datetime.utcnow)


class PreferenceOut(BaseModel):
    """Stored preferences of the user."""

    model_config = ConfigDict(from_attributes=True)

    user_id: int
    diet_type: str
    foods_to_avoid: list[str]
    allergies: list[str]
    preferred_categories: list[str]
    updated_at: datetime


class PreferenceUpdate(BaseModel):
    """Full replacement body for PUT /preferences."""

    diet_type: Literal["vegetarian", "non_vegetarian"] = "non_vegetarian"
    foods_to_avoid: list[str] = Field(default_factory=list, max_length=50)
    allergies: list[str] = Field(default_factory=list, max_length=50)
    preferred_categories: list[str] = Field(default_factory=list, max_length=50)

    @field_validator("foods_to_avoid", "allergies", "preferred_categories")
    @classmethod
    def clean_list(cls, values: list[str]) -> list[str]:
        """Strip spaces, drop empty items, remove duplicates, keep the order."""
        cleaned: list[str] = []
        seen: set[str] = set()
        for value in values:
            item = " ".join(str(value).split())
            if not item:
                continue
            if len(item) > 40:
                raise ValueError("Each item must be 40 characters or less.")
            key = item.lower()
            if key in seen:
                continue
            seen.add(key)
            cleaned.append(item)
        return cleaned


class RecommendationRequest(BaseModel):
    """Body for POST /recommendations."""

    limit: int = Field(default=5, ge=1, le=15)
    exclude_food_ids: list[int] = Field(
        default_factory=list,
        description="Foods to leave out, for example the food that was just scanned.",
    )


class RecommendationItemOut(BaseModel):
    """One food suggestion."""

    food: FoodOut
    score: float
    reasons: list[str]


class BlockedFoodOut(BaseModel):
    """A food that a rule removed, with the reason."""

    food_id: int
    food_name: str
    reason: str


class HistoryCreate(BaseModel):
    """Body for POST /history. Flutter sends the values from the prediction."""

    food_id: int = Field(gt=0)
    predicted_confidence: float = Field(ge=0.0, le=1.0)


class HistoryItemOut(BaseModel):
    """One saved scan."""

    id: int
    food: FoodOut
    predicted_confidence: float
    scanned_at: datetime


class HistoryListResponse(BaseModel):
    """Result of GET /history, newest first."""

    count: int
    items: list[HistoryItemOut]


class FavouriteCreate(BaseModel):
    """Body for POST /favourites."""

    food_id: int = Field(gt=0)


class FavouriteOut(BaseModel):
    """One favourite food."""

    id: int
    food: FoodOut
    created_at: datetime


class FavouriteListResponse(BaseModel):
    """Result of GET /favourites, newest first."""

    count: int
    items: list[FavouriteOut]


class RecommendationResponse(BaseModel):
    """Result of POST /recommendations."""

    user_id: int
    diet_type: str
    applied_rules: list[str]
    count: int
    recommendations: list[RecommendationItemOut]
    blocked: list[BlockedFoodOut] = Field(
        default_factory=list,
        description="Foods removed by your allergies, avoid list or diet type.",
    )
