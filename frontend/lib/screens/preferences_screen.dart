import 'package:flutter/material.dart';

import '../api_service.dart';
import '../models.dart';

/// Loads and saves the user preferences (GET and PUT /preferences).
class PreferencesScreen extends StatefulWidget {
  const PreferencesScreen({super.key});

  @override
  State<PreferencesScreen> createState() => _PreferencesScreenState();
}

class _PreferencesScreenState extends State<PreferencesScreen> {
  final ApiService _api = ApiService();
  final _avoidController = TextEditingController();
  final _allergyController = TextEditingController();
  final _categoryController = TextEditingController();

  String _dietType = 'non_vegetarian';
  bool _loading = true;
  bool _saving = false;
  String? _error;

  static const List<String> _knownCategories = [
    'Rice',
    'Curry',
    'Bread',
    'Snack',
    'Barbecue',
    'Stew',
    'Legume Curry',
    'Fast Food',
  ];

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _avoidController.dispose();
    _allergyController.dispose();
    _categoryController.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final preferences = await _api.fetchPreferences();
      if (!mounted) return;
      setState(() {
        _dietType = preferences.dietType;
        _avoidController.text = preferences.foodsToAvoid.join(', ');
        _allergyController.text = preferences.allergies.join(', ');
        _categoryController.text = preferences.preferredCategories.join(', ');
        _loading = false;
        _error = null;
      });
    } on ApiException catch (error) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _error = error.message;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _error = 'Cannot reach the server. Check that the backend is running.';
      });
    }
  }

  List<String> _split(String text) {
    return text
        .split(',')
        .map((item) => item.trim())
        .where((item) => item.isNotEmpty)
        .toSet()
        .toList();
  }

  Future<void> _save() async {
    setState(() {
      _saving = true;
      _error = null;
    });

    final preferences = Preferences(
      dietType: _dietType,
      foodsToAvoid: _split(_avoidController.text),
      allergies: _split(_allergyController.text),
      preferredCategories: _split(_categoryController.text),
    );

    try {
      await _api.savePreferences(preferences);
      if (!mounted) return;
      ScaffoldMessenger.of(context)
        ..hideCurrentSnackBar()
        ..showSnackBar(const SnackBar(content: Text('Preferences saved.')));
    } on ApiException catch (error) {
      if (mounted) setState(() => _error = error.message);
    } catch (_) {
      if (mounted) setState(() => _error = 'Could not save. Try again.');
    } finally {
      if (mounted) setState(() => _saving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Scaffold(
      appBar: AppBar(title: const Text('Preferences')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                Text('Your food preferences', style: theme.textTheme.titleLarge),
                const SizedBox(height: 6),
                Text(
                  'Recommendations follow these settings. A saved allergy is '
                  'never recommended.',
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: theme.colorScheme.onSurfaceVariant,
                  ),
                ),
                const SizedBox(height: 20),
                DropdownButtonFormField<String>(
                  initialValue: _dietType,
                  decoration: const InputDecoration(
                    labelText: 'Diet type',
                    border: OutlineInputBorder(),
                  ),
                  items: const [
                    DropdownMenuItem(
                      value: 'non_vegetarian',
                      child: Text('Non-vegetarian'),
                    ),
                    DropdownMenuItem(
                      value: 'vegetarian',
                      child: Text('Vegetarian'),
                    ),
                  ],
                  onChanged: (value) {
                    if (value != null) setState(() => _dietType = value);
                  },
                ),
                const SizedBox(height: 16),
                TextField(
                  controller: _allergyController,
                  decoration: const InputDecoration(
                    labelText: 'Allergies',
                    hintText: 'dairy, gluten, nuts',
                    helperText: 'Separate items with a comma.',
                    border: OutlineInputBorder(),
                  ),
                ),
                const SizedBox(height: 16),
                TextField(
                  controller: _avoidController,
                  decoration: const InputDecoration(
                    labelText: 'Foods to avoid',
                    hintText: 'haleem, nihari',
                    helperText: 'Food names or ingredients.',
                    border: OutlineInputBorder(),
                  ),
                ),
                const SizedBox(height: 16),
                TextField(
                  controller: _categoryController,
                  decoration: InputDecoration(
                    labelText: 'Preferred categories',
                    hintText: 'Rice, Curry',
                    helperText:
                        'Known categories: ${_knownCategories.join(', ')}',
                    border: OutlineInputBorder(),
                  ),
                ),
                if (_error != null) ...[
                  const SizedBox(height: 16),
                  Card(
                    color: theme.colorScheme.errorContainer,
                    child: Padding(
                      padding: const EdgeInsets.all(12),
                      child: Text(
                        _error!,
                        style:
                            TextStyle(color: theme.colorScheme.onErrorContainer),
                      ),
                    ),
                  ),
                ],
                const SizedBox(height: 24),
                FilledButton.icon(
                  onPressed: _saving ? null : _save,
                  icon: const Icon(Icons.save),
                  label: Text(_saving ? 'Saving...' : 'Save preferences'),
                ),
              ],
            ),
    );
  }
}
