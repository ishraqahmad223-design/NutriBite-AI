import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';

import 'config.dart';
import 'models.dart';

/// Error with a message that is safe to show to the user.
class ApiException implements Exception {
  ApiException(this.message, {this.statusCode});

  final String message;
  final int? statusCode;

  @override
  String toString() => message;
}

class ApiService {
  ApiService({String? baseUrl}) : baseUrl = baseUrl ?? AppConfig.baseUrl;

  final String baseUrl;

  static const Duration _readTimeout = Duration(seconds: 10);
  static const Duration _uploadTimeout = Duration(seconds: 30);

  Uri _uri(String path) => Uri.parse('$baseUrl$path');

  // --- Prediction ---------------------------------------------------------

  /// Upload one image to POST /predict.
  Future<Prediction> predictImage(File image) async {
    final request = http.MultipartRequest('POST', _uri('/predict'));
    request.files.add(
      await http.MultipartFile.fromPath(
        'file',
        image.path,
        contentType: _mediaTypeFor(image.path),
      ),
    );

    late final http.Response response;
    try {
      final streamed = await request.send().timeout(_uploadTimeout);
      response = await http.Response.fromStream(streamed);
    } on TimeoutException {
      throw ApiException('The server took too long to answer. Try again.');
    } on SocketException {
      throw ApiException(
        'Cannot reach the server at $baseUrl. '
        'Check that the backend is running.',
      );
    }

    if (response.statusCode != 200) {
      throw ApiException(_errorMessage(response), statusCode: response.statusCode);
    }
    return Prediction.fromJson(_decode(response));
  }

  MediaType _mediaTypeFor(String path) {
    final lower = path.toLowerCase();
    if (lower.endsWith('.png')) return MediaType('image', 'png');
    if (lower.endsWith('.webp')) return MediaType('image', 'webp');
    return MediaType('image', 'jpeg');
  }

  // --- Recommendations ----------------------------------------------------

  /// POST /recommendations using the saved preferences.
  Future<List<Recommendation>> fetchRecommendations({
    int limit = 5,
    List<int> excludeFoodIds = const [],
  }) async {
    final body = {
      'limit': limit,
      'exclude_food_ids': excludeFoodIds,
    };
    final json = await _post('/recommendations', body);
    final list = json['recommendations'] as List<dynamic>? ?? [];
    return list
        .map((item) => Recommendation.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  // --- History ------------------------------------------------------------

  Future<HistoryEntry> saveHistory(int foodId, double confidence) async {
    final json = await _post('/history', {
      'food_id': foodId,
      'predicted_confidence': confidence,
    });
    return HistoryEntry.fromJson(json);
  }

  Future<List<HistoryEntry>> fetchHistory({int limit = 50}) async {
    final json = await _get('/history?limit=$limit');
    final list = json['items'] as List<dynamic>? ?? [];
    return list
        .map((item) => HistoryEntry.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  // --- Favourites ---------------------------------------------------------

  Future<List<FavouriteEntry>> fetchFavourites() async {
    final json = await _get('/favourites');
    final list = json['items'] as List<dynamic>? ?? [];
    return list
        .map((item) => FavouriteEntry.fromJson(item as Map<String, dynamic>))
        .toList();
  }

  Future<void> addFavourite(int foodId) async {
    await _post('/favourites', {'food_id': foodId}, expectedStatus: const [200, 201]);
  }

  Future<void> removeFavourite(int foodId) async {
    final response = await _send(() => http.delete(_uri('/favourites/$foodId')));
    if (response.statusCode != 204) {
      throw ApiException(_errorMessage(response), statusCode: response.statusCode);
    }
  }

  // --- Preferences --------------------------------------------------------

  Future<Preferences> fetchPreferences() async {
    return Preferences.fromJson(await _get('/preferences'));
  }

  Future<Preferences> savePreferences(Preferences preferences) async {
    final json = await _request(
      'PUT',
      '/preferences',
      body: preferences.toJson(),
    );
    return Preferences.fromJson(json);
  }

  // --- Small helpers ------------------------------------------------------

  Future<Map<String, dynamic>> _get(String path) => _request('GET', path);

  Future<Map<String, dynamic>> _post(
    String path,
    Map<String, dynamic> body, {
    List<int> expectedStatus = const [200, 201],
  }) {
    return _request('POST', path, body: body, expectedStatus: expectedStatus);
  }

  Future<Map<String, dynamic>> _request(
    String method,
    String path, {
    Map<String, dynamic>? body,
    List<int> expectedStatus = const [200],
  }) async {
    final uri = _uri(path);
    final headers = {'Content-Type': 'application/json'};
    final encoded = body == null ? null : jsonEncode(body);

    late final http.Response response;
    try {
      response = await _send(() {
        switch (method) {
          case 'POST':
            return http.post(uri, headers: headers, body: encoded);
          case 'PUT':
            return http.put(uri, headers: headers, body: encoded);
          default:
            return http.get(uri);
        }
      });
    } on TimeoutException {
      throw ApiException('The server took too long to answer. Try again.');
    } on SocketException {
      throw ApiException(
        'Cannot reach the server at $baseUrl. '
        'Check that the backend is running.',
      );
    }

    if (!expectedStatus.contains(response.statusCode)) {
      throw ApiException(_errorMessage(response), statusCode: response.statusCode);
    }
    return _decode(response);
  }

  Future<http.Response> _send(Future<http.Response> Function() call) {
    return call().timeout(_readTimeout);
  }

  Map<String, dynamic> _decode(http.Response response) {
    if (response.body.isEmpty) return <String, dynamic>{};
    final decoded = jsonDecode(response.body);
    if (decoded is Map<String, dynamic>) return decoded;
    return <String, dynamic>{};
  }

  String _errorMessage(http.Response response) {
    try {
      final decoded = jsonDecode(response.body);
      if (decoded is Map && decoded['detail'] != null) {
        final detail = decoded['detail'];
        if (detail is String) return detail;
        return 'Please check your input and try again.';
      }
    } catch (_) {
      // Fall through to the generic message.
    }
    return 'Server error (${response.statusCode}).';
  }
}
