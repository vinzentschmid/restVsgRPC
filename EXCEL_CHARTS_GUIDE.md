# Excel Charts Anleitung für Performance-Daten

Diese Anleitung hilft dir, die CSV-Exports in Excel mit ansprechenden Charts zu visualisieren.

## 📁 Benötigte Dateien

Nach dem Test findest du im `results/` Verzeichnis:
- `performance_data.csv` - Performance-Metriken mit Chart-Metadaten
- `cpu_metrics.csv` - CPU & Memory Monitoring Daten
- `summary.json` - Detaillierte JSON-Daten für weitere Analysen

## 📊 Chart 1: Latency Comparison (Durchschnitt)

**Datenbereich:** `LATENCY AVERAGE` Sektion in `performance_data.csv`

### Schritte:
1. Öffne `performance_data.csv` in Excel
2. Finde die Sektion `=== LATENCY AVERAGE (Chart 1 Data) ===`
3. Markiere die Tabelle:
   ```
   Operation | REST (ms) | gRPC (ms) | Improvement (%)
   GET       | 653.34    | 403.17    | 38.29
   CREATE    | 335.65    | 134.33    | 59.98
   UPDATE    | 293.19    | 112.48    | 61.64
   DELETE    | 259.01    | 98.72     | 61.89
   ```
4. **Einfügen → Empfohlene Diagramme → Säulen → Gruppierte Säulen**
5. **Chart-Design anpassen:**
   - Titel: "Latency Comparison: REST vs gRPC (Average)"
   - Y-Achse: "Latency (ms)"
   - X-Achse: "CRUD Operations"
   - Farben: REST (blau), gRPC (grün)

### Interpretation:
- Niedrigere Werte = bessere Performance
- gRPC ist bei allen Operationen 38-62% schneller

---

## 📈 Chart 2: Latency Distribution (Percentiles)

**Datenbereich:** `LATENCY PERCENTILES` Sektion

### Schritte:
1. Finde Sektion `=== LATENCY PERCENTILES (Chart 2 Data) ===`
2. Markiere die vollständige Tabelle (alle Operationen, REST + gRPC)
3. **Einfügen → Liniendiagramm → Linien mit Datenpunkten**
4. **Chart-Design:**
   - Titel: "Latency Distribution by Percentile"
   - X-Achse: "Percentile (p50, p90, p95, p99)"
   - Y-Achse: "Latency (ms)"
   - Erstelle 8 Linien: GET/CREATE/UPDATE/DELETE × REST/gRPC

### Interpretation:
- p50 (Median): Typische Performance
- p95/p99: Worst-case Szenarien
- Flachere Kurven = konsistentere Performance

---

## 📊 Chart 3: Throughput Comparison

**Datenbereich:** `THROUGHPUT COMPARISON` Sektion

### Schritte:
1. Finde Sektion `=== THROUGHPUT COMPARISON (Chart 3 Data) ===`
2. Markiere Zeilen:
   ```
   Metric            | REST    | gRPC    | Unit
   Requests/sec      | 18.06   | 17.21   | req/s
   Data Sent         | 0.0230  | 0.0347  | MB
   Data Received     | 247.71  | 158.88  | MB
   Throughput Sent   | 0.0005  | 0.0008  | MB/s
   Throughput Recv   | 5.87    | 3.77    | MB/s
   ```
3. **Einfügen → Balkendiagramm → Gruppierte Balken (horizontal)**
4. **Chart-Design:**
   - Titel: "Throughput Metrics: REST vs gRPC"
   - X-Achse: "Value" (automatisch skaliert)
   - Y-Achse: "Metric Type"

### Interpretation:
- Requests/sec fast identisch (beide schnell)
- REST sendet mehr Daten (größere Payloads)
- gRPC effizienter bei Datentransfer

---

## 📊 Chart 4: Performance Delta (Improvement %)

**Datenbereich:** `PERFORMANCE DELTA` Sektion

### Schritte:
1. Finde Sektion `=== PERFORMANCE DELTA (Chart 4 Data) ===`
2. Markiere:
   ```
   Operation | gRPC Improvement (%)
   GET       | 38.29
   CREATE    | 59.98
   UPDATE    | 61.64
   DELETE    | 61.89
   ```
3. **Einfügen → Balkendiagramm → Einfaches Balkendiagramm**
4. **Chart-Design:**
   - Titel: "gRPC Performance Improvement over REST"
   - X-Achse: "Improvement (%)"
   - Y-Achse: "CRUD Operations"
   - Farbe: Grüner Gradient
   - Daten-Labels einblenden

### Interpretation:
- Zeigt direkt den Prozentsatz der Verbesserung
- Höhere Werte = größerer Performancegewinn durch gRPC

---

## 💻 Chart 5: CPU Usage Over Time (aus cpu_metrics.csv)

**Datenbereich:** Komplette `cpu_metrics.csv` Datei

### Schritte:
1. Öffne `cpu_metrics.csv` in Excel
2. Die Datei enthält:
   ```
   timestamp          | container         | cpu_percent | memory_usage_mb
   2025-11-07 12:00:01| experiment-api-1  | 2.45        | 156.2
   2025-11-07 12:00:02| experiment-grpc-1 | 1.87        | 142.8
   ...
   ```
3. **Pivot-Tabelle erstellen:**
   - Zeilen: timestamp
   - Spalten: container
   - Werte: Durchschnitt von cpu_percent
4. **Chart aus Pivot:**
   - **Einfügen → Liniendiagramm → Gestapelte Fläche**
5. **Chart-Design:**
   - Titel: "CPU Usage During Load Test"
   - X-Achse: "Time" (timestamp)
   - Y-Achse: "CPU %"
   - Separate Linien für: api, grpc, k6, mongo

### Interpretation:
- Zeigt CPU-Auslastung während low-load (0-20s) und high-load (20-40s) Phasen
- Peaks indizieren Lastspitzen
- Vergleich zwischen REST API und gRPC Service

---

## 💾 Chart 6: Memory Usage Trend

**Datenbereich:** `cpu_metrics.csv` - memory_usage_mb Spalte

### Schritte:
1. Nutze dieselben Daten wie Chart 5
2. **Pivot-Tabelle:**
   - Werte: Durchschnitt von memory_usage_mb
3. **Chart:** Liniendiagramm
4. **Chart-Design:**
   - Titel: "Memory Usage During Load Test"
   - Y-Achse: "Memory (MB)"

### Interpretation:
- Memory Leaks würden sich durch kontinuierlichen Anstieg zeigen
- Stabile Linien = gutes Memory Management

---

## 🎨 Formatierungs-Tipps

### Professionelles Layout:
- **Schriftart:** Calibri oder Arial, 11pt
- **Farb-Schema:**
  - REST: `#2E86C1` (Blau)
  - gRPC: `#28B463` (Grün)
  - Improvement: `#F39C12` (Orange)
- **Gitternetzlinien:** Dezent grau, horizontal
- **Legende:** Rechts oben oder unten
- **Daten-Labels:** Bei kleinen Charts einblenden

### Chart-Größe:
- Standard: 15cm × 10cm
- Für Präsentationen: 20cm × 12cm

---

## 📋 Quick-Checkliste

✅ **Vor dem Charting:**
- [ ] Test erfolgreich ausgeführt (`npm run test:monitor`)
- [ ] `performance_data.csv` und `cpu_metrics.csv` vorhanden
- [ ] Excel geöffnet

✅ **Während dem Charting:**
- [ ] Chart 1: Latency Average erstellt
- [ ] Chart 2: Percentiles erstellt
- [ ] Chart 3: Throughput erstellt
- [ ] Chart 4: Performance Delta erstellt
- [ ] Chart 5: CPU Usage erstellt
- [ ] Chart 6: Memory Usage erstellt

✅ **Finalisierung:**
- [ ] Alle Achsentitel gesetzt
- [ ] Farben konsistent
- [ ] Legenden korrekt platziert
- [ ] Titel aussagekräftig

---

## 🔧 Troubleshooting

### Problem: CSV zeigt Sonderzeichen
**Lösung:** Datei → Importieren → Text Import Wizard → UTF-8 Encoding

### Problem: Zahlen werden als Text erkannt
**Lösung:** Spalte markieren → Daten → Text in Spalten → Fertig

### Problem: Timestamps nicht sortiert
**Lösung:** Daten markieren → Sortieren nach Timestamp (aufsteigend)

---

## 💡 Weiterführende Analysen

Die `summary.json` Datei enthält noch detailliertere Metriken für:
- Alle Perzentile (p(1) bis p(99.99))
- Einzelne VU (Virtual User) Statistiken
- Connection Timings
- Fehlerquoten

Diese können für tiefergehende Analysen in Python/R verwendet werden.

---

## 📧 Support

Bei Fragen zur Interpretation der Ergebnisse:
1. Prüfe `summary.json` für Rohdaten
2. Vergleiche mit vorherigen Test-Runs
3. Dokumentiere Anomalien

**Happy Charting! 📊✨**
