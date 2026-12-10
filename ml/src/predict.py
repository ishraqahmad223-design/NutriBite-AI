"""
NutriBite AI - model inference interface.

This file is the ONLY place where the ML model is loaded and called.
The backend imports `predict()` from here, so the image preprocessing used in
training and in the app stays the same.

Two things must stay in sync with the backend:
1. CLASS_IDS order below.
2. The food `class_id` values in backend/app/seed_data.py.

`CLASS_IDS` is in alphabetical order. That matches the folder order that
Keras `flow_from_directory` / `image_dataset_from_directory` use, so the
class index from the model points to the right id here.

Run it directly to test a model on one image:
    python ml/src/predict.py --image path/to/photo.jpg \
        --model ml/models/mobilenetv2_nutribite.keras
"""

from __future__ import annotations

import argparse
import io
import json
import sys
from dataclasses import dataclass
from pathlib import Path

# --- Class order (must match the training folders and the backend) ---------

CLASS_IDS: list[str] = [
    "biryani",
    "chapati",
    "chicken_karahi",
    "chicken_tikka",
    "daal",
    "fried_rice",
    "haleem",
    "naan",
    "nihari",
    "pakora",
    "pizza",
    "pulao",
    "qorma",
    "samosa",
    "seekh_kebab",
]

DEFAULT_IMAGE_SIZE = (224, 224)  # MobileNetV2 input size
CLASS_INDICES_PATH = Path(__file__).with_name("class_indices.json")
DEFAULT_MODEL_PATH = (
    Path(__file__).resolve().parents[1] / "models" / "mobilenetv2_nutribite.keras"
)

_model_cache: dict[str, object] = {}


@dataclass
class ClassScore:
    class_id: str
    confidence: float


@dataclass
class Prediction:
    """One prediction, ready for the backend response."""

    class_id: str
    confidence: float
    top: list[ClassScore]


# --- Helpers -------------------------------------------------------------


def load_class_order(path: Path = CLASS_INDICES_PATH) -> dict[str, int]:
    """Read class_indices.json (class_id -> index). Falls back to CLASS_IDS."""
    if path.exists():
        with open(path, encoding="utf-8") as file:
            mapping = json.load(file)
        # Sort by index so the order is always the model's output order.
        return dict(sorted(mapping.items(), key=lambda item: item[1]))
    return {class_id: index for index, class_id in enumerate(CLASS_IDS)}


def check_class_order() -> None:
    """Stop early if the JSON file and CLASS_IDS disagree."""
    mapping = load_class_order()
    if list(mapping.values()) != list(range(len(CLASS_IDS))):
        raise ValueError("class_indices.json indexes must be 0..14 with no gaps.")
    if list(mapping.keys()) != list(CLASS_IDS):
        raise ValueError(
            "class_indices.json order does not match CLASS_IDS. "
            "Fix the JSON file or CLASS_IDS before training."
        )


def open_image(image_bytes: bytes):
    """Decode the bytes and convert them to RGB. Raises ValueError if bad."""
    from PIL import Image, UnidentifiedImageError

    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            return image.convert("RGB")
    except (UnidentifiedImageError, OSError) as error:
        raise ValueError("The uploaded file is not a valid image.") from error


def image_to_array(image, image_size: tuple[int, int] = DEFAULT_IMAGE_SIZE):
    """
    Turn a decoded image into the array the model expects.

    Steps: resize -> pixels to float array -> MobileNetV2 preprocessing
    (scales pixels to -1..1). Use the same steps in training.
    """
    import numpy as np
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

    resized = image.resize(image_size)
    array = np.asarray(resized, dtype="float32")
    array = np.expand_dims(array, axis=0)  # shape: (1, 224, 224, 3)
    return preprocess_input(array)


def load_model(model_path: str | Path | None = None):
    """Load the Keras model once and keep it in memory."""
    path = Path(model_path) if model_path else DEFAULT_MODEL_PATH

    if not path.exists():
        raise FileNotFoundError(
            f"Model file not found: {path}. Ask the ML member for the trained "
            ".keras file and put it in ml/models/."
        )

    key = str(path)
    if key not in _model_cache:
        from tensorflow.keras.models import load_model as keras_load_model

        _model_cache[key] = keras_load_model(key)
    return _model_cache[key]


def predict(
    image_bytes: bytes,
    model_path: str | Path | None = None,
    top_k: int = 3,
) -> Prediction:
    """
    Predict the food class of one image.

    Returns a Prediction with the best class, its confidence (0..1), and the
    top_k classes. Raises ValueError for a bad image and FileNotFoundError if
    the model file is missing.
    """
    check_class_order()
    image = open_image(image_bytes)  # fail fast on a bad image
    model = load_model(model_path)
    batch = image_to_array(image)

    scores = model.predict(batch, verbose=0)[0]
    order = list(load_class_order().keys())

    ranked = sorted(
        (
            ClassScore(class_id=order[index], confidence=round(float(score), 4))
            for index, score in enumerate(scores)
        ),
        key=lambda item: item.confidence,
        reverse=True,
    )

    best = ranked[0]
    return Prediction(class_id=best.class_id, confidence=best.confidence, top=ranked[:top_k])


def main() -> int:
    parser = argparse.ArgumentParser(description="Predict the food in one image.")
    parser.add_argument("--image", required=True, help="Path to a jpg, png or webp image.")
    parser.add_argument("--model", default=None, help="Path to the .keras model file.")
    parser.add_argument("--top", type=int, default=3, help="How many classes to show.")
    args = parser.parse_args()

    image_path = Path(args.image)
    if not image_path.exists():
        print(f"Image not found: {image_path}")
        return 1

    try:
        result = predict(image_path.read_bytes(), args.model, top_k=args.top)
    except (ValueError, FileNotFoundError, ImportError) as error:
        print(f"Error: {error}")
        return 1

    print(f"Best: {result.class_id} ({result.confidence:.2%})")
    for item in result.top:
        print(f"  {item.class_id}: {item.confidence:.2%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
