"""API tests for the NutriBite AI backend."""

import io

from fastapi.testclient import TestClient
from PIL import Image

from app.seed_data import SEED_FOODS

CLASS_IDS = {food["class_id"] for food in SEED_FOODS}
DAIRY_WORDS = ["milk", "yogurt", "ghee", "butter", "cream", "cheese"]


def make_jpeg(width: int = 320, height: int = 240) -> bytes:
    """A small real JPEG, built in memory."""
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), (180, 120, 60)).save(buffer, format="JPEG")
    return buffer.getvalue()


def upload(client: TestClient, content: bytes, filename="food.jpg", content_type="image/jpeg"):
    return client.post("/predict", files={"file": (filename, content, content_type)})


# --- system and foods -------------------------------------------------------


def test_health(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_get_food(client: TestClient, food_ids: dict[str, int]):
    response = client.get(f"/foods/{food_ids['biryani']}")
    assert response.status_code == 200
    body = response.json()
    assert body["class_id"] == "biryani"
    assert body["name"] == "Chicken Biryani"
    assert isinstance(body["ingredients"], list) and body["ingredients"]


def test_get_food_not_found(client: TestClient):
    response = client.get("/foods/9999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


# --- prediction ------------------------------------------------------------


def test_predict_success(client: TestClient):
    response = upload(client, make_jpeg())
    assert response.status_code == 200
    body = response.json()
    assert body["class_id"] in CLASS_IDS
    assert 0.0 <= body["confidence"] <= 1.0
    assert body["food"]["class_id"] == body["class_id"]
    assert body["is_mock"] is True


def test_predict_rejects_unsupported_type(client: TestClient):
    response = upload(client, b"hello", filename="notes.txt", content_type="text/plain")
    assert response.status_code == 400
    assert "unsupported file type" in response.json()["detail"].lower()


def test_predict_rejects_fake_image(client: TestClient):
    response = upload(client, b"this is not an image")
    assert response.status_code == 400
    assert "not a valid image" in response.json()["detail"].lower()


def test_predict_rejects_empty_file(client: TestClient):
    response = upload(client, b"")
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_predict_rejects_big_file(client: TestClient):
    big = b"\xff\xd8" + b"0" * (5 * 1024 * 1024)
    response = upload(client, big)
    assert response.status_code == 413


def test_predict_requires_file(client: TestClient):
    assert client.post("/predict").status_code == 422


# --- preferences -----------------------------------------------------------


def test_preferences_defaults(client: TestClient):
    response = client.get("/preferences")
    assert response.status_code == 200
    body = response.json()
    assert body["diet_type"] == "non_vegetarian"
    assert body["allergies"] == []


def test_preferences_save_and_clean(client: TestClient):
    response = client.put(
        "/preferences",
        json={
            "diet_type": "vegetarian",
            "foods_to_avoid": ["  Nihari ", "nihari", "", "   "],
            "allergies": ["Dairy"],
            "preferred_categories": ["Rice"],
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["diet_type"] == "vegetarian"
    assert body["foods_to_avoid"] == ["Nihari"]
    assert body["allergies"] == ["Dairy"]

    again = client.get("/preferences").json()
    assert again["preferred_categories"] == ["Rice"]


def test_preferences_invalid_diet_type(client: TestClient):
    assert client.put("/preferences", json={"diet_type": "vegan"}).status_code == 422


# --- recommendations -------------------------------------------------------


def test_allergy_and_diet_blocking(client: TestClient):
    client.put(
        "/preferences",
        json={
            "diet_type": "vegetarian",
            "foods_to_avoid": ["haleem"],
            "allergies": ["dairy"],
            "preferred_categories": [],
        },
    )
    response = client.post("/recommendations", json={"limit": 15})
    assert response.status_code == 200
    body = response.json()

    names = [item["food"]["name"] for item in body["recommendations"]]
    blocked = {item["food_name"]: item["reason"] for item in body["blocked"]}

    assert body["count"] == len(names) > 0
    assert "Haleem" not in names
    assert "Naan" in blocked
    assert "Chicken Biryani" in blocked

    for item in body["recommendations"]:
        food = item["food"]
        assert food["is_vegetarian"] is True
        text = " ".join(food["ingredients"]).lower()
        assert not any(word in text for word in DAIRY_WORDS), food["name"]


def test_preferred_category_ranks_first(client: TestClient):
    client.put(
        "/preferences",
        json={"diet_type": "non_vegetarian", "preferred_categories": ["Snack"]},
    )
    body = client.post("/recommendations", json={"limit": 5}).json()
    assert body["recommendations"][0]["food"]["category"] == "Snack"
    assert body["recommendations"][0]["score"] > body["recommendations"][-1]["score"]


def test_recommendations_exclude_ids(client: TestClient, food_ids: dict[str, int]):
    excluded = food_ids["daal"]
    body = client.post(
        "/recommendations", json={"limit": 15, "exclude_food_ids": [excluded]}
    ).json()
    ids = [item["food"]["id"] for item in body["recommendations"]]
    assert excluded not in ids


# --- history ---------------------------------------------------------------


def test_history_save_and_list(client: TestClient, food_ids: dict[str, int]):
    first = client.post(
        "/history", json={"food_id": food_ids["biryani"], "predicted_confidence": 0.91}
    )
    assert first.status_code == 201
    assert first.json()["food"]["name"] == "Chicken Biryani"

    second = client.post(
        "/history", json={"food_id": food_ids["daal"], "predicted_confidence": 0.77}
    )
    assert second.status_code == 201

    body = client.get("/history").json()
    assert body["count"] == 2
    assert [item["food"]["name"] for item in body["items"]] == ["Daal", "Chicken Biryani"]


def test_history_limit(client: TestClient, food_ids: dict[str, int]):
    for class_id in ("biryani", "daal", "naan"):
        client.post(
            "/history",
            json={"food_id": food_ids[class_id], "predicted_confidence": 0.8},
        )
    assert client.get("/history", params={"limit": 2}).json()["count"] == 2
    assert client.get("/history", params={"limit": 0}).status_code == 422


def test_history_rejects_unknown_food(client: TestClient):
    response = client.post("/history", json={"food_id": 9999, "predicted_confidence": 0.5})
    assert response.status_code == 404


def test_history_rejects_bad_confidence(client: TestClient, food_ids: dict[str, int]):
    response = client.post(
        "/history", json={"food_id": food_ids["biryani"], "predicted_confidence": 1.4}
    )
    assert response.status_code == 422


# --- favourites ------------------------------------------------------------


def test_favourite_add_list_delete(client: TestClient, food_ids: dict[str, int]):
    food_id = food_ids["chicken_karahi"]

    created = client.post("/favourites", json={"food_id": food_id})
    assert created.status_code == 201

    again = client.post("/favourites", json={"food_id": food_id})
    assert again.status_code == 200
    assert again.json()["id"] == created.json()["id"]

    listing = client.get("/favourites").json()
    assert listing["count"] == 1
    assert listing["items"][0]["food"]["id"] == food_id

    assert client.delete(f"/favourites/{food_id}").status_code == 204
    assert client.get("/favourites").json()["count"] == 0
    assert client.delete(f"/favourites/{food_id}").status_code == 404


def test_favourite_unknown_food(client: TestClient):
    assert client.post("/favourites", json={"food_id": 9999}).status_code == 404
