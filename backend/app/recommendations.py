"""
Rule-based food recommendation.

Rules, in this order:
1. Hard block: a stored allergy must never be recommended.
2. Hard block: a food on the "foods to avoid" list.
3. Vegetarian diet: non-vegetarian foods are removed.
4. Ranking: foods in the user's preferred categories go first.

How an allergy is matched:
- The food name, the ingredient list, and the allergen notes are searched.
- Allergen sentences with warning words ("may", "if", "some recipes",
  "check for") are treated as warnings, not as confirmed ingredients.
- Otherwise the food is blocked. A conflict is never recommended.

The rules are simple on purpose. They are easy to explain in the report,
and safe: an allergy match always removes the food from the result.
"""

import re
from dataclasses import dataclass, field

from .models import Food, Preference

# Small synonym map so common words work. Example: a user types "dairy",
# the food data says "milk".
ALLERGY_SYNONYMS: dict[str, list[str]] = {
    "dairy": ["milk", "yogurt", "ghee", "butter", "cream", "cheese"],
    "milk": ["milk", "yogurt", "ghee", "butter", "cream", "cheese"],
    "lactose": ["milk", "yogurt", "ghee", "butter", "cream", "cheese"],
    # "flour" alone is not enough: gram flour (besan) has no gluten.
    "gluten": ["wheat", "barley"],
    "wheat": ["wheat", "barley"],
    "nuts": ["nut", "almond", "cashew", "pistachio", "walnut", "peanut"],
    "nut": ["nut", "almond", "cashew", "pistachio", "walnut", "peanut"],
    "peanut": ["peanut", "nut"],
    "egg": ["egg"],
    "soy": ["soy"],
}


@dataclass
class BlockedFood:
    """A food removed by a rule, with the reason. Shown in the API response."""

    food_id: int
    food_name: str
    reason: str


@dataclass
class RecommendationItem:
    food: Food
    score: float
    reasons: list[str] = field(default_factory=list)


@dataclass
class RecommendationResult:
    items: list[RecommendationItem]
    blocked: list[BlockedFood]


def _normalize(value: str) -> str:
    return " ".join(value.lower().split())


def _expand_terms(terms: list[str]) -> list[str]:
    """Add synonyms to a list of allergy words."""
    expanded: set[str] = set()
    for term in terms:
        key = _normalize(term)
        if not key:
            continue
        expanded.add(key)
        for synonym in ALLERGY_SYNONYMS.get(key, []):
            expanded.add(synonym)
    return sorted(expanded)


# Words that make an allergen note a warning, not a confirmed ingredient.
# Example: "May contain ghee (milk)" must not block a dish whose ingredients
# have no milk. "Milk (yogurt)" has no warning word, so it does block.
CONDITIONAL_MARKERS = (
    "may ",
    "might",
    "if ",
    "some ",
    "check for",
    "possible",
    "usually",
    "shared",
)



def _confirmed_allergen_text(food: Food) -> str:
    """Food name, ingredients and only the non-conditional allergen sentences."""
    sentences = [s for s in re.split(r"[.;]", food.allergen_notes) if s.strip()]
    confirmed = [
        s for s in sentences
        if not any(marker in s.lower() for marker in CONDITIONAL_MARKERS)
    ]
    parts = [food.name, " ".join(food.ingredients), " ".join(confirmed)]
    return _normalize(" | ".join(parts))


def allergy_matches(food: Food, allergies: list[str]) -> list[str]:
    """Return the allergy words that match this food (empty list = safe)."""
    terms = _expand_terms(allergies)
    if not terms:
        return []
    text = _confirmed_allergen_text(food)
    return [term for term in terms if term in text]


def avoid_matches(food: Food, foods_to_avoid: list[str]) -> list[str]:
    """Return the 'avoid' words that match this food's name or ingredients."""
    hits: list[str] = []
    name_text = _normalize(f"{food.name} {food.class_id}")
    ingredient_text = _normalize(" ".join(food.ingredients))
    for term in foods_to_avoid:
        key = _normalize(term)
        if not key:
            continue
        if key in name_text or key in ingredient_text:
            hits.append(key)
    return hits


def recommend_foods(
    foods: list[Food],
    preference: Preference,
    limit: int = 5,
    exclude_food_ids: set[int] | None = None,
) -> RecommendationResult:
    """
    Filter and rank foods for one user.

    foods: all foods from the database.
    preference: the stored preference row of the user.
    limit: maximum number of suggestions.
    exclude_food_ids: foods to leave out, e.g. the food just scanned.
    """
    exclude_food_ids = exclude_food_ids or set()
    preferred = {_normalize(c) for c in preference.preferred_categories if c.strip()}
    want_vegetarian = _normalize(preference.diet_type) == "vegetarian"

    items: list[RecommendationItem] = []
    blocked: list[BlockedFood] = []

    for food in foods:
        # 1. Allergy block (never recommend a conflict).
        allergy_hits = allergy_matches(food, preference.allergies)
        if allergy_hits:
            blocked.append(
                BlockedFood(
                    food_id=food.id,
                    food_name=food.name,
                    reason="Matches your allergy: " + ", ".join(allergy_hits),
                )
            )
            continue

        # 2. Foods to avoid.
        avoid_hits = avoid_matches(food, preference.foods_to_avoid)
        if avoid_hits:
            blocked.append(
                BlockedFood(
                    food_id=food.id,
                    food_name=food.name,
                    reason="You asked to avoid: " + ", ".join(avoid_hits),
                )
            )
            continue

        # 3. Diet type.
        if want_vegetarian and not food.is_vegetarian:
            blocked.append(
                BlockedFood(
                    food_id=food.id,
                    food_name=food.name,
                    reason="Not vegetarian",
                )
            )
            continue

        # 4. The food just scanned is not a suggestion.
        if food.id in exclude_food_ids:
            continue

        # Ranking
        score = 1.0
        reasons: list[str] = []
        if _normalize(food.category) in preferred:
            score += 2.0
            reasons.append(f"Matches your preferred category: {food.category}")
        if want_vegetarian and food.is_vegetarian:
            reasons.append("Vegetarian")
        if not food.allergen_notes.lower().startswith("no common"):
            reasons.append("No conflict with your saved allergies")

        items.append(RecommendationItem(food=food, score=score, reasons=reasons))

    items.sort(key=lambda item: (-item.score, item.food.name))
    return RecommendationResult(items=items[:limit], blocked=blocked)
