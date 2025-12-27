import "dart:convert";
import "package:http/http.dart" as http;
import "../models/forecast_item.dart";

class ApiService {
  final String baseUrl;
  ApiService({required this.baseUrl});

  Future<List<ForecastItem>> fetchForecast24h({required String band}) async {
    final uri = Uri.parse("$baseUrl/forecast-24h?band=$band");
    final res = await http.get(uri);

    if (res.statusCode != 200) {
      throw Exception("Forecast fetch failed: ${res.statusCode} ${res.body}");
    }

    final List<dynamic> decoded = jsonDecode(res.body);
    return decoded.map((e) => ForecastItem.fromJson(e)).toList();
  }
}
