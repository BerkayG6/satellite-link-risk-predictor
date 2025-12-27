import "package:flutter/material.dart";
import "models/forecast_item.dart";
import "services/api.dart";

void main() {
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: "Sat Risk Dashboard",
      theme: ThemeData(useMaterial3: true),
      home: const DashboardTabsPage(),
    );
  }
}

class DashboardTabsPage extends StatefulWidget {
  const DashboardTabsPage({super.key});

  @override
  State<DashboardTabsPage> createState() => _DashboardTabsPageState();
}

class _DashboardTabsPageState extends State<DashboardTabsPage>
    with SingleTickerProviderStateMixin {
  late final TabController _tabController;

  // Chrome/Windows app: 127.0.0.1
  // Android emulator: 10.0.2.2
  final api = ApiService(baseUrl: "http://127.0.0.1:8000");

  bool loadingKu = false;
  bool loadingKa = false;
  String? errorKu;
  String? errorKa;

  List<ForecastItem> kuItems = [];
  List<ForecastItem> kaItems = [];

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
    _loadBoth();
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _loadKu() async {
    setState(() {
      loadingKu = true;
      errorKu = null;
    });
    try {
      final data = await api.fetchForecast24h(band: "Ku");
      setState(() => kuItems = data);
    } catch (e) {
      setState(() => errorKu = e.toString());
    } finally {
      setState(() => loadingKu = false);
    }
  }

  Future<void> _loadKa() async {
    setState(() {
      loadingKa = true;
      errorKa = null;
    });
    try {
      final data = await api.fetchForecast24h(band: "Ka");
      setState(() => kaItems = data);
    } catch (e) {
      setState(() => errorKa = e.toString());
    } finally {
      setState(() => loadingKa = false);
    }
  }

  Future<void> _loadBoth() async {
    await Future.wait([_loadKu(), _loadKa()]);
  }

  @override
  Widget build(BuildContext context) {
    final highKu = kuItems.where((e) => e.riskLevel == "High").length;
    final highKa = kaItems.where((e) => e.riskLevel == "High").length;

    return Scaffold(
      appBar: AppBar(
        title: const Text("24h Risk Forecast (Ku vs Ka)"),
        bottom: TabBar(
          controller: _tabController,
          tabs: const [
            Tab(text: "Ku"),
            Tab(text: "Ka"),
          ],
        ),
        actions: [
          IconButton(
            onPressed: _loadBoth,
            icon: const Icon(Icons.refresh),
            tooltip: "Refresh both",
          ),
        ],
      ),
      body: Column(
        children: [
          _AlertBanner(
            highKu: highKu,
            highKa: highKa,
            kuItems: kuItems,
            kaItems: kaItems,
          ),
          Expanded(
            child: TabBarView(
              controller: _tabController,
              children: [
                _BandPanel(
                  band: "Ku",
                  loading: loadingKu,
                  error: errorKu,
                  items: kuItems,
                ),
                _BandPanel(
                  band: "Ka",
                  loading: loadingKa,
                  error: errorKa,
                  items: kaItems,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _AlertBanner extends StatelessWidget {
  final int highKu;
  final int highKa;
  final List<ForecastItem> kuItems;
  final List<ForecastItem> kaItems;

  const _AlertBanner({
    required this.highKu,
    required this.highKa,
    required this.kuItems,
    required this.kaItems,
  });

  Map<String, dynamic>? _maxRiskInfo(List<ForecastItem> items) {
    if (items.isEmpty) return null;

    ForecastItem best = items.first;
    int rank(String r) => (r == "High")
        ? 3
        : (r == "Medium")
            ? 2
            : 1;

    for (final it in items) {
      final betterLevel = rank(it.riskLevel) > rank(best.riskLevel);
      final sameLevelHigherP =
          rank(it.riskLevel) == rank(best.riskLevel) &&
              it.riskProbability > best.riskProbability;

      if (betterLevel || sameLevelHigherP) {
        best = it;
      }
    }

    return {
      "time": "${best.timestamp.hour.toString().padLeft(2, "0")}:00",
      "risk": best.riskLevel,
      "p": best.riskProbability,
    };
  }

  @override
  Widget build(BuildContext context) {
    final hasHigh = (highKu + highKa) > 0;

    final kuMax = _maxRiskInfo(kuItems);
    final kaMax = _maxRiskInfo(kaItems);

    final bg = hasHigh ? Colors.red : Colors.green;
    final icon =
        hasHigh ? Icons.warning_amber_rounded : Icons.check_circle_outline_rounded;
    final title = hasHigh ? "ALERT" : "OK";

    String fmtMax(Map<String, dynamic>? m) {
      if (m == null) return "-";
      final p = (m["p"] as double) * 100;
      return "${m["time"]} • ${m["risk"]} • ${p.toStringAsFixed(0)}%";
    }

    return Container(
      width: double.infinity,
      color: bg,
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 12),
      child: Row(
        children: [
          Icon(icon, color: Colors.white),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  "$title — Next 24h High hours: Ku=$highKu, Ka=$highKa",
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  "Max risk Ku: ${fmtMax(kuMax)} | Max risk Ka: ${fmtMax(kaMax)}",
                  style: const TextStyle(
                    color: Colors.white,
                    fontWeight: FontWeight.w600,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _BandPanel extends StatelessWidget {
  final String band;
  final bool loading;
  final String? error;
  final List<ForecastItem> items;

  const _BandPanel({
    required this.band,
    required this.loading,
    required this.error,
    required this.items,
  });

  IconData _iconForRisk(String risk) {
    switch (risk) {
      case "High":
        return Icons.warning_amber_rounded;
      case "Medium":
        return Icons.error_outline_rounded;
      default:
        return Icons.check_circle_outline_rounded;
    }
  }

  Color _riskColor(String risk) {
    switch (risk) {
      case "High":
        return Colors.red;
      case "Medium":
        return Colors.orange;
      default:
        return Colors.green;
    }
  }

  Chip _riskChip(String risk) {
    final c = _riskColor(risk);
    return Chip(
      label: Text(
        risk,
        style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w600),
      ),
      backgroundColor: c,
      visualDensity: VisualDensity.compact,
      padding: const EdgeInsets.symmetric(horizontal: 6),
    );
  }

  @override
  Widget build(BuildContext context) {
    if (loading) return const Center(child: CircularProgressIndicator());
    if (error != null) return Center(child: Text("Error: $error"));

    return Column(
      children: [
        _SummaryBar(items: items),
        const Divider(height: 1),
        Expanded(
          child: ListView.separated(
            itemCount: items.length,
            separatorBuilder: (_, __) => const Divider(height: 1),
            itemBuilder: (context, i) {
              final it = items[i];
              final riskColor = _riskColor(it.riskLevel);

              return ListTile(
                leading: Icon(_iconForRisk(it.riskLevel), color: riskColor),
                title: Row(
                  children: [
                    Text("${it.timestamp.hour.toString().padLeft(2, "0")}:00"),
                    const SizedBox(width: 10),
                    _riskChip(it.riskLevel),
                    const SizedBox(width: 10),
                    Text("${(it.riskProbability * 100).toStringAsFixed(0)}%"),
                  ],
                ),
                subtitle: Text(
                  "T=${it.temperature2m.toStringAsFixed(1)}°C | "
                  "RH=${it.relativeHumidity2m.toStringAsFixed(0)}% | "
                  "Prcp=${it.precipitation.toStringAsFixed(1)} | "
                  "Wind=${it.windSpeed10m.toStringAsFixed(1)} | "
                  "Cloud=${it.cloudCover.toStringAsFixed(0)}%",
                ),
              );
            },
          ),
        ),
      ],
    );
  }
}

class _SummaryBar extends StatelessWidget {
  final List<ForecastItem> items;
  const _SummaryBar({required this.items});

  @override
  Widget build(BuildContext context) {
    int low = 0, med = 0, high = 0;
    double maxP = 0.0;
    String maxRisk = "Low";

    for (final it in items) {
      if (it.riskLevel == "High") high++;
      else if (it.riskLevel == "Medium") med++;
      else low++;

      if (it.riskProbability > maxP) {
        maxP = it.riskProbability;
        maxRisk = it.riskLevel;
      }
    }

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
      child: Wrap(
        spacing: 12,
        runSpacing: 8,
        crossAxisAlignment: WrapCrossAlignment.center,
        children: [
          Text("Low: $low", style: const TextStyle(fontWeight: FontWeight.w600)),
          Text("Medium: $med", style: const TextStyle(fontWeight: FontWeight.w600)),
          Text("High: $high", style: const TextStyle(fontWeight: FontWeight.w600)),
          const SizedBox(width: 8),
          Text(
            "Max risk: $maxRisk (${(maxP * 100).toStringAsFixed(0)}%)",
            style: const TextStyle(fontWeight: FontWeight.w600),
          ),
        ],
      ),
    );
  }
}
