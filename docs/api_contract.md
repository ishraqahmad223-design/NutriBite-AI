# NutriBite AI – API Contract

Version 0.5.0. This page is the agreement between the backend, the Flutter app
and the ML model. If something here changes, tell both members.

- Backend: FastAPI + SQLite, folder `backend/`
- App: Flutter, folder `frontend/`
- Model: Keras MobileNetV2, folder `ml/`

---

## 1. Base URL

| Where the app runs | Base URL |
|---|---|
| Android emulator | `http://10.0.2.2:8000` |
| Real Android phone on the same Wi-Fi | `http://<your-Mac-Wi-Fi-IP>:8000` |
| Mac browser / desktop test | `http://127.0.0.1:8000` |

`10.0.2.2` is the emulator's name for the host Mac. Do not use `localhost`
inside the emulator: there it means the phone itself.

To find your Mac IP: `ipconfig getifaddr en0`

For a real phone, start the server so the network can reach it:

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The Mac firewall may ask to allow Python. Allow it.

Swagger page (interactive docs): `http://127.0.0.1:8000/docs`

---

## 2. Users and login

There is no login in this version. The backend has one user, `guest`, and
creates it on the first request. All history, favourites and preferences
belong to that user. No token or header is needed.

---

## 3. The 15 food classes

These ids are fixed. They are the `class_id` values in the database, the
training folder names, and the keys in `ml/src/class_indices.json`.

| id | name |
|---|---|
| `biryani` | Chicken Biryani |
| `chapati` | Chapati |
| `chicken_karahi` | Chicken Karahi |
| `chicken_tikka` | Chicken Tikka |
| `daal` | Daal |
| `fried_rice` | Fried Rice |
| `haleem` | Haleem |
| `naan` | Naan |
| `nihari` | Nihari |
| `pakora` | Pakora |
| `pizza` | Pizza |
| `pulao` | Pulao |
| `qorma` | Qorma |
| `samosa` | Samosa |
| `seekh_kebab` | Seekh Kebab |

The model can recognise only these classes. The app must not claim to
recognise all food.

---

## 4. Endpoints

All request and response bodies are JSON, except `POST /predict`, which uses
multipart form data.

### `GET /health`

Check that the server is running.

```json
{ "status": "ok", "service": "NutriBite AI Backend", "version": "0.5.0" }
```

Status: `200`.

---

### `POST /predict`

Send a food photo. Get back the predicted class and full food information.

Request: `multipart/form-data`, field name **`file`**.

```bash
curl -X POST -F "file=@photo.jpg" http://127.0.0.1:8000/predict
```

| Rule | Value |
|---|---|
| Allowed types | `image/jpeg`, `image/jpg`, `image/png`, `image/webp` |
| Maximum size | 5 MB |

Response `200`:

```json
{
  "food_name": "Nihari",
  "confidence": 0.91,
  "class_id": "nihari",
  "food": { "id": 5, "name": "Nihari", "class_id": "nihari", "description": "...", "ingredients": ["beef (often shank)", "wheat flour"], "category": "Curry", "cuisine": "Pakistani", "dietary_information": "Not vegetarian.", "allergen_notes": "Gluten (wheat flour).", "is_vegetarian": false },
  "is_mock": true
}
```

`is_mock: true` means the answer is random (no model connected yet). Show a
small "demo mode" label in the app while it is true.

| Status | Meaning |
|---|---|
| `400` | Wrong file type, empty file, or not a real image |
| `413` | Image larger than 5 MB |
| `422` | The `file` field is missing |
| `500` | Predicted class has no food row (a data problem) |

Errors look like `{"detail": "The file is not a valid image."}`.

---

### `GET /foods/{food_id}`

Food information alone. Use `food.id` from a prediction.

Status `200` with the `food` object above, or `404`:
`{"detail": "Food with id 999 was not found."}`

---

### `GET /preferences`

```json
{
  "user_id": 1,
  "diet_type": "non_vegetarian",
  "foods_to_avoid": [],
  "allergies": [],
  "preferred_categories": [],
  "updated_at": "2026-12-10T18:06:11"
}
```

`diet_type` is `vegetarian` or `non_vegetarian`.

---

### `PUT /preferences`

Replaces **all** values. Always send the complete object.

```json
{
  "diet_type": "vegetarian",
  "foods_to_avoid": ["haleem"],
  "allergies": ["dairy"],
  "preferred_categories": ["Rice", "Snack"]
}
```

Rules: items are trimmed, empty items and duplicates are removed, each item
is at most 40 characters, and `diet_type` must be one of the two values.
Status `200` with the saved object, or `422` for bad input.

Category values in the data: `Rice`, `Curry`, `Bread`, `Snack`, `Barbecue`,
`Stew`, `Legume Curry`, `Fast Food`.

---

### `POST /recommendations`

Filters and ranks foods using the saved preferences.

```json
{ "limit": 5, "exclude_food_ids": [5] }
```

`limit`: 1–15, default 5. `exclude_food_ids`: optional, normally the food that
was just scanned.

Response `200`:

```json
{
  "user_id": 1,
  "diet_type": "vegetarian",
  "applied_rules": ["allergy block", "avoid list", "diet type", "preferred categories"],
  "count": 1,
  "recommendations": [
    { "food": { "id": 4, "name": "Daal", "class_id": "daal", "...": "..." },
      "score": 1.0,
      "reasons": ["Vegetarian", "No conflict with your saved allergies"] }
  ],
  "blocked": [
    { "food_id": 7, "food_name": "Qorma", "reason": "Matches your allergy: ghee, milk, yogurt" }
  ]
}
```

`blocked` lists the foods a rule removed, with the reason. Show it in the app
or in the report to explain the rules.

---

### `POST /history`

Save a scan. Send the values from the prediction response.

```json
{ "food_id": 5, "predicted_confidence": 0.91 }
```

Status `201`:

```json
{
  "id": 1,
  "food": { "id": 5, "name": "Nihari", "...": "..." },
  "predicted_confidence": 0.91,
  "scanned_at": "2026-12-10T18:08:11"
}
```

`404` if the food id does not exist, `422` if confidence is outside 0–1.

---

### `GET /history?limit=50`

Newest first. `limit` 1–200, default 50.

```json
{ "count": 1, "items": [ { "id": 1, "food": { "...": "..." }, "predicted_confidence": 0.91, "scanned_at": "..." } ] }
```

---

### `POST /favourites`

```json
{ "food_id": 3 }
```

Status `201` when added, `200` when the food is already a favourite (same row,
nothing changes), `404` for an unknown food. Calling it twice is safe.

---

### `GET /favourites`

Newest first.

```json
{ "count": 1, "items": [ { "id": 2, "food": { "...": "..." }, "created_at": "..." } ] }
```

---

### `DELETE /favourites/{food_id}`

Status `204` with no body on success, `404` if it was not a favourite.

Note: the path uses the **food id**, not the favourite row id.

---

## 5. Notes for the Flutter member

1. Use the same model class for the `food` object everywhere. The backend
   returns the same fields in `/predict`, `/foods/{id}`, `/history` and
   `/favourites`.
2. `POST /predict`: use `http.MultipartRequest` with field name `file`, and set
   the content type of the file part (`image/jpeg`).
3. Set a timeout of about 30 seconds on `/predict` (image upload) and 10
   seconds on the other calls. Show a friendly message on timeout or when the
   server is not running.
4. Show confidence as a percentage: `(confidence * 100).toStringAsFixed(0)%`.
5. Show the `is_mock` warning while it is true.
6. Show `ingredients` as "common ingredients", not as the exact recipe of the
   photo. Never show calories: the app does not estimate them.
7. Use a small `MaterialBanner` or `SnackBar` for `4xx` errors, using
   `detail` from the response body.

---

## 6. Notes for the ML member

Two files must match this contract:

| File | Content |
|---|---|
| `ml/src/class_indices.json` | `class_id → index`, alphabetical, indexes 0–14 |
| `ml/models/mobilenetv2_nutribite.keras` | the trained model |

Training must use:

- 15 folders, each named with a `class_id` from section 3.
- Images resized to 224×224, RGB.
- `preprocess_input` from `tensorflow.keras.applications.mobilenet_v2`.

The backend calls `predict(image_bytes)` from `ml/src/predict.py`, which
returns `class_id` and `confidence`. When the model file is in place, the
backend team sets `MOCK_MODE = False` in `backend/app/prediction.py`.

Test one image before hand-over:

```bash
python ml/src/predict.py --image path/to/photo.jpg
```

---

## 7. Run and test the backend

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Run the tests (uses a separate test database):

```bash
cd backend
./.venv/bin/python -m pytest -q
```

---

## 8. Limits of this version

- No login, one user only.
- No calorie or nutrition estimation. Food data holds descriptions, common
  ingredients, category, cuisine, dietary information and general allergen
  notes only.
- Allergen notes are general guidance, not medical advice.
- The model recognises only the 15 trained classes.
