"""
Prediction service.

Right now this uses a MOCK predictor, so the backend and the Flutter app can be
built and tested before the trained model exists.

Integration point for the ML team:
  replace the body of `predict_image()` with the real MobileNetV2 call and
  return a `PredictionResult`. Nothing else in the backend has to change.
"""

import random
from dataclasses import dataclass

from .seed_data import SEED_FOODS

# Set to False when the real model is connected.
MOCK_MODE = True

CLASS_IDS: list[str] = [food["class_id"] for food in SEED_FOODS]


@dataclass
class PredictionResult:
    """Output of the predictor: best class plus its confidence."""

    class_id: str
    confidence: float
    is_mock: bool


def predict_image(image_bytes: bytes) -> PredictionResult:
    """
    Predict the food class from image bytes.

    MOCK: picks a random class from the 15 supported classes and gives a
    plausible confidence. The image content is not used.
    """
    if MOCK_MODE:
        class_id = random.choice(CLASS_IDS)
        confidence = round(random.uniform(0.70, 0.96), 2)
        return PredictionResult(class_id=class_id, confidence=confidence, is_mock=True)

    # --- Real model goes here (step 9) ---
    # from .model_loader import get_model
    # model = get_model()
    # image = preprocess(image_bytes)
    # scores = model.predict(image)
    # index = int(scores.argmax())
    # return PredictionResult(
    #     class_id=CLASS_IDS[index],
    #     confidence=float(scores[0][index]),
    #     is_mock=False,
    # )
    raise NotImplementedError("Real model is not connected yet. Keep MOCK_MODE = True.")
