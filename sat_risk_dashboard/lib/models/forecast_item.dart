class ForecastItem {
  final DateTime timestamp;
  final String band;
  final String riskLevel;
  final double riskProbability;

  final double temperature2m;
  final double relativeHumidity2m;
  final double precipitation;
  final double windSpeed10m;
  final double cloudCover;

  ForecastItem({
    required this.timestamp,
    required this.band,
    required this.riskLevel,
    required this.riskProbability,
    required this.temperature2m,
    required this.relativeHumidity2m,
    required this.precipitation,
    required this.windSpeed10m,
    required this.cloudCover,
  });

  factory ForecastItem.fromJson(Map<String, dynamic> json) {
    return ForecastItem(
      timestamp: DateTime.parse(json["timestamp"].toString().replaceFirst(" ", "T")),
      band: json["band"],
      riskLevel: json["risk_level"],
      riskProbability: (json["risk_probability"] as num).toDouble(),
      temperature2m: (json["temperature_2m"] as num).toDouble(),
      relativeHumidity2m: (json["relative_humidity_2m"] as num).toDouble(),
      precipitation: (json["precipitation"] as num).toDouble(),
      windSpeed10m: (json["wind_speed_10m"] as num).toDouble(),
      cloudCover: (json["cloud_cover"] as num).toDouble(),
    );
  }
}
