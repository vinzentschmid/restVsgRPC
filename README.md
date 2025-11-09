# REST vs gRPC Performance Comparison - Experimental Setup

Quantitativer Vergleich der Performance von gRPC und REST anhand von **Latenz**, **Datendurchsatz** und **Zuverlässigkeit** in einem kontrollierten, Dockerisierten Setup.

## 📋 Übersicht

Dieses Projekt implementiert identische CRUD-Operationen sowohl als **REST API** (Express.js) als auch als **gRPC Service** und misst deren Performance unter verschiedenen Last-Szenarien mit **k6 Load Testing**.

### Technologie-Stack
- **MongoDB 6.0** - NoSQL Datenbank
- **Node.js 18** - Runtime Environment
- **Express + Mongoose** - REST API Framework
- **gRPC (@grpc/grpc-js)** - High-Performance RPC Framework
- **Protocol Buffers** - Binäres Serialisierungsformat
- **k6** - Load Testing Tool
- **Docker Compose** - Container-Orchestrierung

### Architektur

```
┌─────────────────┐
│   MongoDB       │ :27017
└────────┬────────┘
         │
    ┌────┴─────┐
    │          │
┌───▼────┐ ┌──▼──────┐      ┌──────────┐
│REST API│ │gRPC API │ ◄────┤ k6 Load  │
│ :3000  │ │ :50051  │      │ Testing  │
└────────┘ └─────────┘      └──────────┘
```

## 🚀 Quick Start

### 1. Projekt starten (alle Services)

```bash
docker-compose up --build --abort-on-container-exit k6
```

Dies startet:
1. MongoDB Container
2. REST API (Express) auf Port 3000
3. gRPC Server auf Port 50051
4. Datenbank-Seeding mit 4 Beispiel-Items
5. k6 Load Test mit 8 Szenarien (60 Sekunden)

### 2. Ergebnisse analysieren

Die Test-Ergebnisse werden automatisch gespeichert in:
- `results/summary.json` - Strukturierte Metriken-Zusammenfassung
- `results/full_metrics.json` - Vollständige k6-Ausgabe
- Console Output - Textuelle Zusammenfassung mit direktem Vergleich

### 3. Visualisierungen generieren (Optional)

```bash
# Python-Abhängigkeiten installieren
pip install -r requirements.txt

# Analyse-Script ausführen
python analyze_results.py
```

Generiert:
- `results/latency_comparison.png` - Bar Charts für Latenz-Metriken
- `results/throughput_comparison.png` - Durchsatz-Vergleich
- `results/percentile_distribution.png` - Latenz-Perzentil-Verteilungen
- `results/performance_report.csv` - CSV für Excel/Statistik-Tools

## 📊 Metriken & Messungen

Siehe **[METRICS_README.md](METRICS_README.md)** für detaillierte Beschreibung aller Metriken.

### Kategorien der gesammelten Metriken:

1. **Latenz-Metriken** (min, avg, median, p90, p95, p99, p99.9, max)
   - GET/ListItems Operationen
   - CREATE/CreateItem Operationen
   
2. **Datendurchsatz-Metriken**
   - Requests pro Sekunde
   - Bytes sent/received
   - MB/s Durchsatz
   
3. **Verbindungs-Metriken** (nur REST)
   - TCP Connect Time
   - TLS Handshake Time
   - Waiting Time (TTFB)
   - Receiving Time
   
4. **Zuverlässigkeits-Metriken**
   - Success Rate (%)
   - Error Rate (%)
   - Total Errors

### Test-Szenarien

Das k6-Skript führt 8 parallele Szenarien aus:

**Low Load Phase (0-30s):**
- `rest_get_low`: 5 VUs
- `rest_create_low`: 3 VUs
- `grpc_get_low`: 5 VUs
- `grpc_create_low`: 3 VUs

**High Load Phase (30-60s):**
- `rest_get_high`: 20 VUs
- `rest_create_high`: 10 VUs
- `grpc_get_high`: 20 VUs
- `grpc_create_high`: 10 VUs

## 📁 Projektstruktur

```
.
├── docker-compose.yml          # Container-Orchestrierung
├── Dockerfile                  # Node.js API/gRPC Image
├── Dockerfile.k6               # Custom k6 Image mit Networking-Tools
├── package.json                # Node.js Abhängigkeiten
├── README.md                   # Dieses File
├── METRICS_README.md           # Detaillierte Metriken-Dokumentation
├── analyze_results.py          # Python-Script für Analyse & Visualisierung
├── requirements.txt            # Python-Abhängigkeiten
│
├── src/
│   ├── index.js               # Express REST API
│   ├── grpc_server.js         # gRPC Server Implementation
│   ├── grpc_client.js         # gRPC CLI Client (für manuelle Tests)
│   ├── seeder.js              # MongoDB Daten-Seeding
│   └── models/
│       └── Item.js            # Mongoose Item-Model
│
├── protos/
│   ├── items.proto            # gRPC Service Definition
│   └── google/protobuf/
│       └── empty.proto        # Google Protobuf Empty Message
│
├── tests/
│   └── k6_rest_vs_grpc.js     # k6 Load Test Skript
│
├── scripts/
│   └── run_k6.sh              # Service Readiness Check + k6 Ausführung
│
└── results/                    # Test-Ergebnisse (autogeneriert)
    ├── summary.json
    ├── full_metrics.json
    ├── latency_comparison.png
    ├── throughput_comparison.png
    ├── percentile_distribution.png
    └── performance_report.csv
```

## 🔧 Einzelne Services ausführen

### Nur MongoDB + REST API

```bash
docker-compose up -d mongo api
```

REST API verfügbar auf: `http://localhost:3000`

Endpoints:
- `GET /items` - Liste aller Items
- `GET /items/:id` - Einzelnes Item
- `POST /items` - Neues Item erstellen
- `PUT /items/:id` - Item aktualisieren
- `DELETE /items/:id` - Item löschen

### Nur MongoDB + gRPC Server

```bash
docker-compose up -d mongo grpc
```

gRPC Server verfügbar auf: `localhost:50051`

Services:
- `ListItems()` - Liste aller Items
- `GetItem(ItemId)` - Einzelnes Item
- `CreateItem(CreateItemRequest)` - Neues Item
- `UpdateItem(UpdateItemRequest)` - Item aktualisieren
- `DeleteItem(ItemId)` - Item löschen

### gRPC manuell testen

```bash
# gRPC CLI Client nutzen
docker-compose exec grpc node src/grpc_client.js
```

## 📈 Beispiel-Ergebnisse

Aus dem letzten Test-Run (61 Sekunden, 8 Szenarien):

### Latenz-Vergleich

| Operation | Metric | REST    | gRPC    | gRPC Verbesserung |
|-----------|--------|---------|---------|-------------------|
| GET       | Avg    | 148.3ms | 53.0ms  | **64.3% schneller** |
| GET       | p(95)  | 319.4ms | 233.0ms | 27.0% schneller   |
| CREATE    | Avg    | 79.5ms  | 9.1ms   | **88.6% schneller** |
| CREATE    | p(95)  | 199.1ms | 31.0ms  | 84.4% schneller   |

### Durchsatz-Vergleich

| Metric              | REST       | gRPC      |
|---------------------|------------|-----------|
| Requests/sec        | 33.58      | 18.11     |
| Data Received       | 361.24 MB  | 148.53 MB |
| Throughput (recv)   | 5.91 MB/s  | 2.43 MB/s |

### Zuverlässigkeit

| Metric       | REST    | gRPC    |
|--------------|---------|---------|
| Success Rate | 100.00% | 100.00% |
| Total Errors | 0       | 0       |

**Interpretation:** gRPC ist deutlich schneller bei **Latenz** (besonders bei CREATE-Operationen), während REST höheren **Durchsatz** bei einfachen GET-Operationen zeigt.

## 🐛 Debugging

### Services-Status prüfen

```bash
docker-compose ps
```

### Logs anzeigen

```bash
# Alle Services
docker-compose logs -f

# Nur k6
docker-compose logs -f k6

# Nur API
docker-compose logs -f api

# Nur gRPC
docker-compose logs -f grpc
```

### In Container einsteigen

```bash
# REST API Container
docker-compose exec api sh

# gRPC Container
docker-compose exec grpc sh

# MongoDB
docker-compose exec mongo mongosh experimentdb
```

### Services neu starten

```bash
docker-compose restart api grpc
```

## 🧪 Erweiterte Nutzung

### Test-Parameter anpassen

Editiere `tests/k6_rest_vs_grpc.js`:

```javascript
// Szenarien anpassen
export let options = {
  scenarios: {
    rest_get_low: {
      executor: 'constant-vus',
      vus: 10,  // VUs erhöhen
      duration: '60s',  // Dauer verlängern
      // ...
    }
  }
};
```

### Thresholds anpassen

```javascript
thresholds: {
  'http_req_duration{api_type:rest,operation:get}': ['p(95)<200'],  // Strenger
  'grpc_req_duration{api_type:grpc,operation:get}': ['p(95)<100'],
}
```

### CPU-Monitoring hinzufügen (während Test läuft)

```bash
# In separatem Terminal
docker stats api grpc mongo
```

## 📚 Weitere Dokumentation

- **[METRICS_README.md](METRICS_README.md)** - Vollständige Metriken-Dokumentation
- **[protos/items.proto](protos/items.proto)** - gRPC API Definition
- **[tests/k6_rest_vs_grpc.js](tests/k6_rest_vs_grpc.js)** - k6 Test-Skript mit Kommentaren

## 🤝 Verwendung für wissenschaftliche Arbeit

### Daten exportieren

```bash
# JSON-Ergebnisse in CSV konvertieren
python analyze_results.py

# CSV in Excel öffnen
open results/performance_report.csv
```

### Statistische Analyse

Das `summary.json` enthält alle Rohdaten für:
- Deskriptive Statistik (Mean, Median, Std Dev)
- Perzentil-Analysen (p90, p95, p99)
- Hypothesentests (t-Tests, ANOVA)
- Korrelationsanalysen

### Visualisierungen

Das `analyze_results.py` Script generiert publication-ready Plots mit matplotlib.

Anpassungen in `analyze_results.py`:
- DPI erhöhen für höhere Auflösung: `dpi=600`
- Farbschema ändern: `color='#...'`
- Zusätzliche Plots hinzufügen

## ⚠️ Bekannte Einschränkungen

1. **Server-seitige CPU/Memory-Metriken**: k6 misst nur Client-Metriken. Für Server-Monitoring:
   - Verwende `docker stats` während des Tests
   - Oder: Integriere Prometheus + cAdvisor (siehe Roadmap)

2. **Payload-Größen-Anzeige**: In der k6-Console werden Byte-Werte manchmal als Zeitwerte angezeigt (k6-Formatting-Bug). Die JSON-Ergebnisse enthalten korrekte Byte-Werte.

3. **Netzwerk-Latenz**: Test läuft in lokalem Docker-Netzwerk. Für realistische Netzwerk-Latenz:
   - Verwende `tc` (traffic control) für künstliche Latenz
   - Oder: Deploye in Cloud-Umgebung

## 🚧 Roadmap / TODOs

- [ ] Server-seitiges CPU/Memory Monitoring (Prometheus + cAdvisor)
- [ ] Netzwerk-Latenz-Simulation
- [ ] Automatisierte Test-Runs mit verschiedenen Payload-Größen
- [ ] Streaming-Tests (gRPC Server Streaming vs. REST)
- [ ] TLS/SSL Performance-Vergleich
- [ ] Load Balancing Szenarien (mehrere API-Instanzen)

## 📝 Lizenz

Dieses Projekt wurde für wissenschaftliche Zwecke erstellt (Master-Arbeit).

## 🙋 Support

Bei Fragen oder Problemen:
1. Prüfe die Logs: `docker-compose logs -f`
2. Checke die [METRICS_README.md](METRICS_README.md) für Metrik-Erklärungen
3. Validiere Docker-Setup: `docker-compose config`

