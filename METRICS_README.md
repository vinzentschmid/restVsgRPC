# REST vs gRPC Performance Comparison - Comprehensive Metrics

## Ziel der Arbeit
Quantitativer Vergleich der Performance von gRPC und REST anhand von:
- **Latenz-Messungen** (min, avg, median, p90, p95, p99, p99.9, max)
- **Datendurchsatz-Messungen** (Bytes sent/received, MB/s)
- **Zuverlässigkeits-Metriken** (Success Rate, Error Rate)

## Test-Setup

### Test-Szenarien
Das k6-Skript führt 8 verschiedene Szenarien aus, um unterschiedliche Last-Profile zu simulieren:

#### Low Load Phase (0-30s):
1. **rest_get_low**: 5 VUs - REST GET Operationen
2. **rest_create_low**: 3 VUs - REST CREATE Operationen
3. **grpc_get_low**: 5 VUs - gRPC ListItems Operationen
4. **grpc_create_low**: 3 VUs - gRPC CreateItem Operationen

#### High Load Phase (30-60s):
5. **rest_get_high**: 20 VUs - REST GET Operationen (erhöhte Last)
6. **rest_create_high**: 10 VUs - REST CREATE Operationen (erhöhte Last)
7. **grpc_get_high**: 20 VUs - gRPC ListItems Operationen (erhöhte Last)
8. **grpc_create_high**: 10 VUs - gRPC CreateItem Operationen (erhöhte Last)

### Gesammelte Metriken

#### 1. Latenz-Metriken (in Millisekunden)
- `rest_get_latency_ms` - REST GET Request Latenz
- `rest_create_latency_ms` - REST CREATE Request Latenz
- `grpc_get_latency_ms` - gRPC ListItems Latenz
- `grpc_create_latency_ms` - gRPC CreateItem Latenz

**Statistiken für jede Metrik:**
- `min` - Minimum
- `avg` - Durchschnitt
- `med` - Median
- `max` - Maximum
- `p(90)` - 90. Perzentil (90% der Requests waren schneller)
- `p(95)` - 95. Perzentil
- `p(99)` - 99. Perzentil
- `p(99.9)` - 99.9. Perzentil

#### 2. Verbindungs-Metriken (nur REST/HTTP)
- `rest_connect_time_ms` - TCP-Verbindungsaufbau
- `rest_tls_handshake_time_ms` - TLS-Handshake Zeit
- `rest_waiting_time_ms` - Wartezeit auf erste Response-Bytes (TTFB)
- `rest_receiving_time_ms` - Zeit zum Empfangen der Response

#### 3. Datendurchsatz-Metriken
- `rest_data_sent_bytes` - Gesendete Bytes (REST)
- `rest_data_received_bytes` - Empfangene Bytes (REST)
- `grpc_data_sent_bytes` - Gesendete Bytes (gRPC)
- `grpc_data_received_bytes` - Empfangene Bytes (gRPC)

**Berechnete Metriken:**
- `requests_per_second` - Durchsatz in Requests/Sekunde
- `throughput_sent_mbps` - Sende-Durchsatz in MB/s
- `throughput_received_mbps` - Empfangs-Durchsatz in MB/s

#### 4. Payload-Größen
- `rest_get_payload_size_bytes` - Durchschnittliche Response-Größe (GET)
- `rest_create_payload_size_bytes` - Durchschnittliche Request-Größe (CREATE)
- `grpc_get_payload_size_bytes` - Durchschnittliche Response-Größe (ListItems)
- `grpc_create_payload_size_bytes` - Durchschnittliche Request-Größe (CreateItem)

#### 5. Zuverlässigkeits-Metriken
- `rest_success_rate` - Erfolgsquote REST (%)
- `rest_errors` - Anzahl der Fehler
- `grpc_success_rate` - Erfolgsquote gRPC (%)
- `grpc_error_rate` - Fehlerrate gRPC (%)
- `grpc_errors` - Anzahl der Fehler

#### 6. Request-Zähler
- `rest_request_count` - Gesamtzahl REST Requests
- `grpc_request_count` - Gesamtzahl gRPC Requests

## Test Ausführen

```bash
docker-compose up --build --abort-on-container-exit k6
```

## Ergebnisse

Die Test-Ergebnisse werden in zwei Formaten gespeichert:

### 1. `/results/summary.json`
Strukturierte Zusammenfassung mit allen berechneten Metriken:
- Test-Informationen (Dauer, Timestamp, Szenarien)
- REST-Metriken (Latenz, Verbindung, Durchsatz, Payload, Zuverlässigkeit)
- gRPC-Metriken (Latenz, Durchsatz, Payload, Zuverlässigkeit)
- Performance-Delta (Prozentuale Verbesserungen/Verschlechterungen)

### 2. `/results/full_metrics.json`
Vollständige k6-Metriken mit allen Details für tiefere Analysen.

### 3. Console Output
Textuelle Zusammenfassung mit direktem Vergleich:
- Latenz-Vergleich (GET & CREATE)
- Durchsatz-Vergleich
- Zuverlässigkeits-Vergleich

## Interpretation der Ergebnisse

### Beispiel-Ergebnisse (aus letztem Test):

#### Latenz-Vergleich (GET Operation):
```
                REST          gRPC          Verbesserung
Average:        148.34ms      52.95ms       64.30%
Median:         139.75ms      26.00ms       
p(95):          319.41ms      233.00ms
```
**Interpretation:** gRPC ist bei GET-Operationen durchschnittlich **64% schneller** als REST.

#### Latenz-Vergleich (CREATE Operation):
```
                REST          gRPC          Verbesserung
Average:        79.54ms       9.11ms        88.55%
Median:         70.03ms       5.00ms
p(95):          199.07ms      31.00ms
```
**Interpretation:** gRPC ist bei CREATE-Operationen durchschnittlich **88% schneller** als REST.

#### Durchsatz-Vergleich:
```
                    REST              gRPC              Delta
Requests/sec:       33.58             18.11             -46.08%
Throughput (recv):  5.91 MB/s         2.43 MB/s
```
**Interpretation:** REST verarbeitet mehr Requests/Sekunde, aber das liegt daran, dass REST GET-Requests schneller aus dem Cache bedient werden. gRPC-Operationen sind komplexer aber effizienter pro Request.

### Performance-Faktoren

**Warum ist gRPC schneller bei Latenz?**
- Binäres Protokoll (Protobuf) vs. JSON-Text
- HTTP/2 Multiplexing
- Weniger Overhead bei Serialisierung/Deserialisierung

**Warum hat REST höheren Durchsatz bei einfachen GETs?**
- HTTP Keep-Alive Connection Pooling
- Einfachere Requests ohne Protobuf-Encoding
- Optimierte JSON-Parsing-Libraries

## Thresholds

Das Skript definiert Performance-Schwellwerte:

### Latenz-Thresholds:
- `p(50) < 100ms` - 50% der Requests unter 100ms
- `p(90) < 200ms` - 90% der Requests unter 200ms
- `p(95) < 300ms` - 95% der Requests unter 300ms
- `p(99) < 500ms` - 99% der Requests unter 500ms

### Fehler-Thresholds:
- Error Rate < 1% für beide APIs

### Durchsatz-Thresholds:
- Mindestens 10 req/s für beide APIs

**Hinweis:** Einige Thresholds werden möglicherweise überschritten (z.B. bei hoher Last), dies ist für Analyse-Zwecke normal.

## CPU-Last Monitoring

**Hinweis:** k6 misst Client-seitige Metriken, aber keine Server-seitigen CPU/Memory-Metriken.

### Optionen für Server-Monitoring:

#### Option 1: Docker Stats
```bash
# In separatem Terminal während des Tests:
docker stats api grpc mongo
```

#### Option 2: cAdvisor + Prometheus
Siehe `monitoring/README.md` (wird ergänzt)

## Nächste Schritte

### Erweiterte Analysen:
1. ✅ Latenz-Metriken vollständig (min, avg, med, p90, p95, p99, max)
2. ✅ Datendurchsatz-Metriken (Bytes, MB/s)
3. ✅ Zuverlässigkeits-Metriken (Success Rate, Errors)
4. ⏳ CPU-Last Monitoring (erfordert zusätzliches Monitoring-Setup)
5. ⏳ Memory-Nutzung pro Service
6. ⏳ Netzwerk-Latenz Breakdown (nur für REST verfügbar)

### Wissenschaftliche Auswertung:
- Export nach Excel/CSV für statistische Analyse
- Visualisierungen (Grafana, matplotlib, etc.)
- Statistische Signifikanz-Tests
- Korrelationsanalysen

## Struktur der Ergebnisdateien

```json
{
  "test_info": {
    "duration_seconds": 61.08,
    "timestamp": "2025-11-07T11:24:06.982Z"
  },
  "rest": {
    "latency": {
      "get": { "min_ms": 14.2, "avg_ms": 148.34, ... },
      "create": { "min_ms": 0.84, "avg_ms": 79.54, ... }
    },
    "throughput": {
      "total_requests": 2051,
      "requests_per_second": 33.58,
      "data_sent_mb": 0.026,
      "data_received_mb": 361.24,
      ...
    },
    "reliability": {
      "success_rate_percent": 100,
      "total_errors": 0
    }
  },
  "grpc": { ... },
  "performance_delta": {
    "latency_get_avg_improvement_percent": "64.30",
    "latency_create_avg_improvement_percent": "88.55",
    "throughput_improvement_percent": "-46.08"
  }
}
```

## Technische Details

### Architektur:
- **MongoDB**: Datenpersistenz
- **REST API**: Express.js + Mongoose
- **gRPC Server**: @grpc/grpc-js + Protobuf
- **k6**: Load Testing mit 8 parallelen Szenarien

### Netzwerk:
- Alle Services laufen im selben Docker-Netzwerk
- Minimale Netzwerk-Latenz (localhost-äquivalent)
- Realistische Last-Simulation durch virtuelle User (VUs)

### Datenmodell:
Identisches Item-Modell für REST und gRPC:
```javascript
{
  name: String,
  description: String,
  tags: [String]
}
```
