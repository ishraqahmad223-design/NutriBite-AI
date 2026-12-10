import 'dart:io';

import 'package:flutter/material.dart';

import '../api_service.dart';
import '../models.dart';

/// Shows the prediction, the food information and the recommendations.
/// Also saves the scan to history and adds to favourites.
class ResultScreen extends StatefulWidget {
  const ResultScreen({
    super.key,
    required this.prediction,
    this.recommendations = const [],
    this.image,
  });

  final Prediction prediction;
  final List<Recommendation> recommendations;
  final File? image;

  @override
  State<ResultScreen> createState() => _ResultScreenState();
}

class _ResultScreenState extends State<ResultScreen> {
  final ApiService _api = ApiService();
  bool _saving = false;
  bool _saved = false;
  bool _favourite = false;

  Food get food => widget.prediction.food;

  Future<void> _saveToHistory() async {
    setState(() => _saving = true);
    try {
      await _api.saveHistory(food.id, widget.prediction.confidence);
      if (!mounted) return;
      setState(() => _saved = true);
      _showMessage('Saved to history.');
    } on ApiException catch (error) {
      if (mounted) _showMessage(error.message);
    } catch (_) {
      if (mounted) _showMessage('Could not save. Check the server connection.');
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  Future<void> _addToFavourites() async {
    try {
      await _api.addFavourite(food.id);
      if (!mounted) return;
      setState(() => _favourite = true);
      _showMessage('Added to favourites.');
    } on ApiException catch (error) {
      if (mounted) _showMessage(error.message);
    } catch (_) {
      if (mounted) _showMessage('Could not add the favourite.');
    }
  }

  void _showMessage(String message) {
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final prediction = widget.prediction;
    final percent = (prediction.confidence * 100).toStringAsFixed(0);
    final image = widget.image;

    return Scaffold(
      appBar: AppBar(title: Text(prediction.foodName)),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (prediction.isMock)
            Card(
              color: theme.colorScheme.tertiaryContainer,
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Row(
                  children: [
                    const Icon(Icons.science_outlined),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Demo mode: the model is not connected yet, so this '
                        'answer is random.',
                        style: theme.textTheme.bodySmall,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          if (image != null) ...[
            ClipRRect(
              borderRadius: BorderRadius.circular(16),
              child: Image.file(image, height: 220, fit: BoxFit.cover),
            ),
            const SizedBox(height: 16),
          ],
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(prediction.foodName, style: theme.textTheme.headlineSmall),
                  const SizedBox(height: 4),
                  Text('Confidence: $percent%',
                      style: theme.textTheme.titleMedium),
                  const SizedBox(height: 12),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      Chip(label: Text(food.category)),
                      Chip(label: Text(food.cuisine)),
                      Chip(
                        avatar: Icon(
                          food.isVegetarian ? Icons.eco : Icons.set_meal,
                          size: 18,
                        ),
                        label: Text(
                          food.isVegetarian ? 'Vegetarian' : 'Not vegetarian',
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          _Section(
            title: 'About this dish',
            child: Text(food.description, style: theme.textTheme.bodyMedium),
          ),
          _Section(
            title: 'Common ingredients',
            subtitle: 'Typical for this dish, not verified for your plate.',
            child: Wrap(
              spacing: 8,
              runSpacing: 8,
              children: food.ingredients
                  .map((ingredient) => Chip(label: Text(ingredient)))
                  .toList(),
            ),
          ),
          _Section(
            title: 'Dietary information',
            child: Text(food.dietaryInformation, style: theme.textTheme.bodyMedium),
          ),
          _Section(
            title: 'Allergen notes',
            child: Text(food.allergenNotes, style: theme.textTheme.bodyMedium),
          ),
          const SizedBox(height: 8),
          Row(
            children: [
              Expanded(
                child: FilledButton.icon(
                  onPressed: (_saving || _saved) ? null : _saveToHistory,
                  icon: Icon(_saved ? Icons.check : Icons.save_alt),
                  label: Text(_saved ? 'Saved' : 'Save to history'),
                ),
              ),
              const SizedBox(width: 12),
              IconButton.filledTonal(
                onPressed: _favourite ? null : _addToFavourites,
                icon: Icon(_favourite ? Icons.favorite : Icons.favorite_border),
                tooltip: 'Add to favourites',
              ),
            ],
          ),
          if (widget.recommendations.isNotEmpty) ...[
            const SizedBox(height: 24),
            Text('You may also like', style: theme.textTheme.titleLarge),
            const SizedBox(height: 8),
            ...widget.recommendations.map(
              (item) => Card(
                child: ListTile(
                  leading: const Icon(Icons.restaurant),
                  title: Text(item.food.name),
                  subtitle: Text(
                    item.reasons.isEmpty
                        ? item.food.category
                        : item.reasons.join(' • '),
                  ),
                  trailing: Text(item.food.category),
                  onTap: () => Navigator.of(context).push(
                    MaterialPageRoute<void>(
                      builder: (_) => _FoodInfoScreen(food: item.food),
                    ),
                  ),
                ),
              ),
            ),
          ],
          const SizedBox(height: 24),
          Text(
            'Allergen notes are general guidance, not medical advice.',
            style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
          ),
        ],
      ),
    );
  }
}

class _Section extends StatelessWidget {
  const _Section({required this.title, required this.child, this.subtitle});

  final String title;
  final String? subtitle;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(title, style: theme.textTheme.titleMedium),
          if (subtitle != null)
            Text(
              subtitle!,
              style: theme.textTheme.bodySmall?.copyWith(
                color: theme.colorScheme.onSurfaceVariant,
              ),
            ),
          const SizedBox(height: 6),
          child,
        ],
      ),
    );
  }
}

/// Simple detail page for a recommended food.
class _FoodInfoScreen extends StatelessWidget {
  const _FoodInfoScreen({required this.food});

  final Food food;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(food.name)),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text(food.description, style: theme.textTheme.bodyLarge),
          const SizedBox(height: 16),
          _Section(
            title: 'Common ingredients',
            child: Wrap(
              spacing: 8,
              runSpacing: 8,
              children: food.ingredients
                  .map((ingredient) => Chip(label: Text(ingredient)))
                  .toList(),
            ),
          ),
          _Section(
            title: 'Dietary information',
            child: Text(food.dietaryInformation),
          ),
          _Section(title: 'Allergen notes', child: Text(food.allergenNotes)),
        ],
      ),
    );
  }
}
