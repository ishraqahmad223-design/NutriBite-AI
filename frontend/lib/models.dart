// Models for the NutriBite AI backend responses.
// Field names follow docs/api_contract.md exactly.

class Food {
  const Food({
    required this.id,
    required this.name,
    required this.classId,
    required this.description,
    required this.ingredients,
    required this.category,
    required this.cuisine,
    required this.dietaryInformation,
    required this.allergenNotes,
    required this.isVegetarian,
  });

  final int id;
  final String name;
  final String classId;
  final String description;
  final List<String> ingredients;
  final String category;
  final String cuisine;
  final String dietaryInformation;
  final String allergenNotes;
  final bool isVegetarian;

  factory Food.fromJson(Map<String, dynamic> json) {
    return Food(
      id: json['id'] as int,
      name: json['name'] as String,
      classId: json['class_id'] as String,
      description: json['description'] as String,
      ingredients: (json['ingredients'] as List<dynamic>)
          .map((item) => item.toString())
          .toList(),
      category: json['category'] as String,
      cuisine: json['cuisine'] as String,
      dietaryInformation: json['dietary_information'] as String,
      allergenNotes: json['allergen_notes'] as String,
      isVegetarian: json['is_vegetarian'] as bool,
    );
  }
}

class Prediction {
  const Prediction({
    required this.foodName,
    required this.confidence,
    required this.classId,
    required this.food,
    required this.isMock,
  });

  final String foodName;
  final double confidence;
  final String classId;
  final Food food;
  final bool isMock;

  factory Prediction.fromJson(Map<String, dynamic> json) {
    return Prediction(
      foodName: json['food_name'] as String,
      confidence: (json['confidence'] as num).toDouble(),
      classId: json['class_id'] as String,
      food: Food.fromJson(json['food'] as Map<String, dynamic>),
      isMock: json['is_mock'] as bool? ?? false,
    );
  }
}

class Recommendation {
  const Recommendation({
    required this.food,
    required this.score,
    required this.reasons,
  });

  final Food food;
  final double score;
  final List<String> reasons;

  factory Recommendation.fromJson(Map<String, dynamic> json) {
    return Recommendation(
      food: Food.fromJson(json['food'] as Map<String, dynamic>),
      score: (json['score'] as num).toDouble(),
      reasons: (json['reasons'] as List<dynamic>)
          .map((item) => item.toString())
          .toList(),
    );
  }
}

class HistoryEntry {
  const HistoryEntry({
    required this.id,
    required this.food,
    required this.confidence,
    required this.scannedAt,
  });

  final int id;
  final Food food;
  final double confidence;
  final DateTime scannedAt;

  factory HistoryEntry.fromJson(Map<String, dynamic> json) {
    return HistoryEntry(
      id: json['id'] as int,
      food: Food.fromJson(json['food'] as Map<String, dynamic>),
      confidence: (json['predicted_confidence'] as num).toDouble(),
      scannedAt: DateTime.parse(json['scanned_at'] as String),
    );
  }
}

class FavouriteEntry {
  const FavouriteEntry({
    required this.id,
    required this.food,
    required this.createdAt,
  });

  final int id;
  final Food food;
  final DateTime createdAt;

  factory FavouriteEntry.fromJson(Map<String, dynamic> json) {
    return FavouriteEntry(
      id: json['id'] as int,
      food: Food.fromJson(json['food'] as Map<String, dynamic>),
      createdAt: DateTime.parse(json['created_at'] as String),
    );
  }
}

class Preferences {
  const Preferences({
    required this.dietType,
    required this.foodsToAvoid,
    required this.allergies,
    required this.preferredCategories,
  });

  final String dietType;
  final List<String> foodsToAvoid;
  final List<String> allergies;
  final List<String> preferredCategories;

  factory Preferences.empty() => const Preferences(
        dietType: 'non_vegetarian',
        foodsToAvoid: [],
        allergies: [],
        preferredCategories: [],
      );

  factory Preferences.fromJson(Map<String, dynamic> json) {
    List<String> readList(String key) => (json[key] as List<dynamic>? ?? [])
        .map((item) => item.toString())
        .toList();

    return Preferences(
      dietType: json['diet_type'] as String? ?? 'non_vegetarian',
      foodsToAvoid: readList('foods_to_avoid'),
      allergies: readList('allergies'),
      preferredCategories: readList('preferred_categories'),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'diet_type': dietType,
      'foods_to_avoid': foodsToAvoid,
      'allergies': allergies,
      'preferred_categories': preferredCategories,
    };
  }
}
