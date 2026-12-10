import 'package:flutter_test/flutter_test.dart';
import 'package:nutribite_ai/models.dart';

void main() {
  test('Food parses the backend JSON', () {
    final food = Food.fromJson({
      'id': 5,
      'name': 'Nihari',
      'class_id': 'nihari',
      'description': 'A slow-cooked beef stew.',
      'ingredients': ['beef', 'wheat flour'],
      'category': 'Curry',
      'cuisine': 'Pakistani',
      'dietary_information': 'Not vegetarian.',
      'allergen_notes': 'Gluten (wheat flour).',
      'is_vegetarian': false,
    });

    expect(food.id, 5);
    expect(food.classId, 'nihari');
    expect(food.ingredients.length, 2);
    expect(food.isVegetarian, isFalse);
  });

  test('Prediction parses confidence and mock flag', () {
    final prediction = Prediction.fromJson({
      'food_name': 'Daal',
      'confidence': 0.82,
      'class_id': 'daal',
      'is_mock': true,
      'food': {
        'id': 4,
        'name': 'Daal',
        'class_id': 'daal',
        'description': 'A lentil curry.',
        'ingredients': ['lentils'],
        'category': 'Legume Curry',
        'cuisine': 'Pakistani',
        'dietary_information': 'Vegetarian.',
        'allergen_notes': 'No common allergens in basic daal.',
        'is_vegetarian': true,
      },
    });

    expect(prediction.confidence, 0.82);
    expect(prediction.isMock, isTrue);
    expect(prediction.food.name, 'Daal');
  });

  test('Preferences converts to the JSON the backend expects', () {
    const preferences = Preferences(
      dietType: 'vegetarian',
      foodsToAvoid: ['haleem'],
      allergies: ['dairy'],
      preferredCategories: ['Rice'],
    );

    expect(preferences.toJson(), {
      'diet_type': 'vegetarian',
      'foods_to_avoid': ['haleem'],
      'allergies': ['dairy'],
      'preferred_categories': ['Rice'],
    });
  });
}
