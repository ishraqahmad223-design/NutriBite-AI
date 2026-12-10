/// Backend address used by the app.
///
/// Default is the Android emulator's alias for the host Mac: 10.0.2.2.
/// For a real phone, start the backend with `--host 0.0.0.0` and run:
///   flutter run --dart-define=API_BASE_URL=http://192.168.1.20:8000
class AppConfig {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000',
  );
}
