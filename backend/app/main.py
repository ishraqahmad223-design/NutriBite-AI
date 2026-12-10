"""
NutriBite AI - FastAPI entry point.

Routers included so far:
- system:  GET /health
- foods:           GET /foods/{food_id}
- predict:         POST /predict  (mock prediction for now)
- preferences:     GET, PUT /preferences
- recommendations: POST /recommendations
- history:         POST, GET /history
- favourites:      POST, GET /favourites, DELETE /favourites/{food_id}

Later steps: mock-to-real model switch, tests and docs.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import init_db
from .routes import favourites, foods, history, predict, preferences, recommendations


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables and load seed food data when the server starts."""
    init_db()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="NutriBite AI API",
    description=(
        "Backend for NutriBite AI: cooked food recognition and "
        "personalized food recommendations."
    ),
    version="0.5.0",
)

app.include_router(foods.router)
app.include_router(predict.router)
app.include_router(preferences.router)
app.include_router(recommendations.router)
app.include_router(history.router)
app.include_router(favourites.router)


@app.get("/health", tags=["system"])
def health_check() -> dict:
    """Simple liveness check used by the Flutter app and by tests."""
    return {
        "status": "ok",
        "service": "NutriBite AI Backend",
        "version": app.version,
    }
