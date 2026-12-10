"""
Seed food data for the 15 food classes.

Important: the ingredient lists are COMMON ingredients for each dish.
They are not verified ingredients of the exact plate in a photo.
Allergen notes are general guidance, not medical advice.
"""

# class_id values must match the labels used by the ML model.
SEED_FOODS: list[dict] = [
    {
        "class_id": "biryani",
        "name": "Chicken Biryani",
        "description": (
            "A layered rice dish. Basmati rice is cooked with spiced chicken, "
            "fried onions and yogurt, then steamed together so the flavours mix."
        ),
        "ingredients": [
            "basmati rice",
            "chicken",
            "yogurt",
            "onions",
            "tomatoes",
            "biryani masala",
            "mint",
            "coriander",
            "oil or ghee",
        ],
        "category": "Rice",
        "cuisine": "Pakistani",
        "dietary_information": "Not vegetarian. Usually contains dairy (yogurt or ghee).",
        "allergen_notes": "Milk (yogurt, ghee). Some recipes add nuts or use shared cooking oil.",
        "is_vegetarian": False,
    },
    {
        "class_id": "pulao",
        "name": "Pulao",
        "description": (
            "Rice cooked in stock with whole spices. It is lighter and less "
            "spicy than biryani, and it is often made with chicken or vegetables."
        ),
        "ingredients": [
            "basmati rice",
            "chicken or vegetables",
            "onions",
            "cumin seeds",
            "whole spices",
            "oil or ghee",
        ],
        "category": "Rice",
        "cuisine": "Pakistani",
        "dietary_information": "The chicken version is not vegetarian. Ghee adds dairy.",
        "allergen_notes": "Milk (if ghee is used). Vegetable versions may contain nuts.",
        "is_vegetarian": False,
    },
    {
        "class_id": "chicken_karahi",
        "name": "Chicken Karahi",
        "description": (
            "A quick chicken curry cooked in a wok-like karahi. Tomatoes, ginger, "
            "green chili and fresh coriander give it a strong, fresh taste."
        ),
        "ingredients": [
            "chicken",
            "tomatoes",
            "ginger",
            "garlic",
            "green chilies",
            "coriander",
            "cooking oil",
        ],
        "category": "Curry",
        "cuisine": "Pakistani",
        "dietary_information": "Not vegetarian. Usually dairy-free unless cream or yogurt is added.",
        "allergen_notes": "Some restaurants add cream or butter (milk).",
        "is_vegetarian": False,
    },
    {
        "class_id": "daal",
        "name": "Daal",
        "description": (
            "A lentil curry. Lentils are boiled until soft and then cooked with "
            "onion, garlic, tomato and spices. It is a common everyday dish."
        ),
        "ingredients": [
            "lentils (masoor, chana or moong)",
            "onions",
            "garlic",
            "tomatoes",
            "cumin",
            "turmeric",
            "cooking oil",
        ],
        "category": "Legume Curry",
        "cuisine": "Pakistani",
        "dietary_information": "Vegetarian. Usually vegan unless ghee or butter is used.",
        "allergen_notes": "No common allergens in basic daal. Check for ghee (milk).",
        "is_vegetarian": True,
    },
    {
        "class_id": "nihari",
        "name": "Nihari",
        "description": (
            "A slow-cooked beef stew. Meat is cooked for hours with spices until "
            "the gravy becomes thick. It is often served with naan and lemon."
        ),
        "ingredients": [
            "beef (often shank)",
            "wheat flour",
            "onion",
            "ginger",
            "garlic",
            "nihari masala",
            "cooking oil or ghee",
        ],
        "category": "Curry",
        "cuisine": "Pakistani",
        "dietary_information": "Not vegetarian. Contains wheat flour as a thickener.",
        "allergen_notes": "Gluten (wheat flour). May contain ghee (milk).",
        "is_vegetarian": False,
    },
    {
        "class_id": "haleem",
        "name": "Haleem",
        "description": (
            "A thick porridge-like dish. Wheat, barley and lentils are cooked with "
            "meat until everything breaks down into a smooth, savoury mix."
        ),
        "ingredients": [
            "wheat",
            "barley",
            "lentils",
            "beef or chicken",
            "onions",
            "ginger",
            "garlic",
            "haleem masala",
            "cooking oil or ghee",
        ],
        "category": "Stew",
        "cuisine": "Pakistani",
        "dietary_information": "Not vegetarian. Contains wheat and barley (gluten).",
        "allergen_notes": "Gluten (wheat, barley). May contain ghee (milk).",
        "is_vegetarian": False,
    },
    {
        "class_id": "qorma",
        "name": "Qorma",
        "description": (
            "A mild, rich curry. Meat is cooked with fried onions and yogurt, which "
            "makes a thick gravy. It is often served at weddings and family events."
        ),
        "ingredients": [
            "chicken or mutton",
            "yogurt",
            "fried onions",
            "ginger",
            "garlic",
            "qorma masala",
            "cooking oil or ghee",
        ],
        "category": "Curry",
        "cuisine": "Pakistani",
        "dietary_information": "Not vegetarian. Contains dairy (yogurt).",
        "allergen_notes": "Milk (yogurt). Some recipes add nuts or cream.",
        "is_vegetarian": False,
    },
    {
        "class_id": "chapati",
        "name": "Chapati",
        "description": (
            "A thin round flatbread made from whole wheat flour and water. It is "
            "cooked on a hot pan and eaten with curries, daal or vegetables."
        ),
        "ingredients": ["whole wheat flour", "water", "salt", "small amount of oil"],
        "category": "Bread",
        "cuisine": "Pakistani",
        "dietary_information": "Vegetarian. Usually vegan.",
        "allergen_notes": "Gluten (wheat).",
        "is_vegetarian": True,
    },
    {
        "class_id": "naan",
        "name": "Naan",
        "description": (
            "A soft, thicker flatbread, usually baked in a tandoor oven. It often "
            "contains yogurt or milk and is brushed with butter or ghee."
        ),
        "ingredients": [
            "refined wheat flour",
            "water",
            "yeast",
            "yogurt or milk",
            "salt",
            "butter or ghee",
        ],
        "category": "Bread",
        "cuisine": "Pakistani",
        "dietary_information": "Vegetarian. Contains dairy.",
        "allergen_notes": "Gluten (wheat), milk (yogurt, butter).",
        "is_vegetarian": True,
    },
    {
        "class_id": "samosa",
        "name": "Samosa",
        "description": (
            "A fried triangular pastry with a savoury filling. The common filling is "
            "spiced potato and peas; some versions use minced meat."
        ),
        "ingredients": [
            "refined wheat flour",
            "potato",
            "peas",
            "onion",
            "cumin",
            "coriander",
            "frying oil",
        ],
        "category": "Snack",
        "cuisine": "Pakistani",
        "dietary_information": "Usually vegetarian (potato filling). Meat filling is not vegetarian.",
        "allergen_notes": "Gluten (wheat flour). Fried in oil that may be shared.",
        "is_vegetarian": True,
    },
    {
        "class_id": "pakora",
        "name": "Pakora",
        "description": (
            "Deep-fried fritters. Sliced vegetables are coated in a spiced gram flour "
            "batter and fried until crisp. A common snack in Ramadan."
        ),
        "ingredients": [
            "gram flour (besan)",
            "onion or potato",
            "spinach or cauliflower",
            "cumin",
            "chili powder",
            "frying oil",
        ],
        "category": "Snack",
        "cuisine": "Pakistani",
        "dietary_information": "Vegetarian. Usually vegan.",
        "allergen_notes": "Gram flour is not wheat, but fried items may share oil with wheat items.",
        "is_vegetarian": True,
    },
    {
        "class_id": "seekh_kebab",
        "name": "Seekh Kebab",
        "description": (
            "Minced meat mixed with spices, shaped on a long skewer and grilled or "
            "barbecued. It is a popular barbecue dish."
        ),
        "ingredients": [
            "minced beef or chicken",
            "onion",
            "ginger",
            "garlic",
            "green chilies",
            "coriander",
            "kebab spices",
        ],
        "category": "Barbecue",
        "cuisine": "Pakistani",
        "dietary_information": "Not vegetarian.",
        "allergen_notes": "Some recipes use yogurt (milk) or breadcrumbs (gluten).",
        "is_vegetarian": False,
    },
    {
        "class_id": "chicken_tikka",
        "name": "Chicken Tikka",
        "description": (
            "Chicken pieces marinated in yogurt and spices, then grilled or baked. "
            "The marinade makes the meat tender and gives it a red colour."
        ),
        "ingredients": [
            "chicken",
            "yogurt",
            "lemon juice",
            "ginger",
            "garlic",
            "red chili powder",
            "tikka masala",
        ],
        "category": "Barbecue",
        "cuisine": "Pakistani",
        "dietary_information": "Not vegetarian. Contains dairy (yogurt marinade).",
        "allergen_notes": "Milk (yogurt).",
        "is_vegetarian": False,
    },
    {
        "class_id": "fried_rice",
        "name": "Fried Rice",
        "description": (
            "Cooked rice stir-fried in a hot pan with oil, vegetables and usually egg "
            "or chicken. It is a quick dish made from leftover rice."
        ),
        "ingredients": [
            "cooked rice",
            "egg or chicken",
            "carrot",
            "peas",
            "spring onion",
            "soy sauce",
            "cooking oil",
        ],
        "category": "Rice",
        "cuisine": "Chinese-style",
        "dietary_information": "Usually not vegetarian because of egg or chicken.",
        "allergen_notes": "Egg. Soy sauce contains soy and may contain wheat (gluten).",
        "is_vegetarian": False,
    },
    {
        "class_id": "pizza",
        "name": "Pizza",
        "description": (
            "A round flat bread base topped with tomato sauce, cheese and other "
            "toppings, then baked. Toppings can be vegetarian or include meat."
        ),
        "ingredients": [
            "wheat flour",
            "tomato sauce",
            "mozzarella cheese",
            "yeast",
            "olive oil",
            "toppings (vegetables or meat)",
        ],
        "category": "Fast Food",
        "cuisine": "Italian",
        "dietary_information": "Vegetarian only if the toppings are vegetables.",
        "allergen_notes": "Gluten (wheat), milk (cheese).",
        "is_vegetarian": True,
    },
]
