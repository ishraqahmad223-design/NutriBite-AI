"""
Prediction endpoint.

Flutter sends the image as multipart/form-data with the field name "file":
    POST /predict
    form-data: file=<image>

The backend checks the upload, then calls the predictor (mock for now) and
looks up the food information in SQLite.
"""

import io

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from PIL import Image, UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Food
from ..prediction import predict_image
from ..schemas import PredictionResponse

router = APIRouter()

MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/webp",
}


@router.post(
    "/predict",
    response_model=PredictionResponse,
    tags=["prediction"],
    summary="Predict the food in a photo",
    responses={
        400: {"description": "Missing, empty or invalid image"},
        413: {"description": "Image is bigger than 5 MB"},
    },
)
async def predict(
    file: UploadFile = File(..., description="Food photo (jpg, png or webp, max 5 MB)"),
    db: Session = Depends(get_db),
) -> PredictionResponse:
    """Validate the image, predict the class, and return food information."""
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Unsupported file type '{file.content_type}'. "
                "Use a JPEG, PNG or WebP image."
            ),
        )

    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is empty.",
        )

    if len(image_bytes) > MAX_FILE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Image is too large. The maximum size is 5 MB.",
        )

    # Check that the bytes really are a readable image.
    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            image.verify()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The file is not a valid image.",
        )

    # --- Prediction (mock for now) ---
    result = predict_image(image_bytes)

    food = db.scalar(select(Food).where(Food.class_id == result.class_id))

    if food is None:
        # Can only happen if the model predicts a class that has no food row.
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=(
                f"The predicted class '{result.class_id}' has no food information "
                "in the database."
            ),
        )

    return PredictionResponse(
        food_name=food.name,
        confidence=result.confidence,
        class_id=food.class_id,
        food=food,
        is_mock=result.is_mock,
    )
