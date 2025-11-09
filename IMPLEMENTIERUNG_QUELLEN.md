# Implementierung: REST vs gRPC – Quellen und Architektur

## Übersicht
Dieses Dokument beschreibt die Implementierung der REST- und gRPC-APIs für das Performance-Experiment, inklusive Code-Referenzen und Architektur-Entscheidungen.

---

## 1. Architektur

### 1.1 Systemübersicht
```
┌─────────────┐         ┌─────────────┐         ┌─────────────┐
│   K6 Load   │────────▶│  REST API   │────────▶│             │
│   Testing   │         │  (Port 3000)│         │  MongoDB    │
│             │         └─────────────┘         │ (Port 27017)│
│             │         ┌─────────────┐         │             │
│             │────────▶│  gRPC API   │────────▶│             │
└─────────────┘         │ (Port 50051)│         └─────────────┘
                        └─────────────┘
```

### 1.2 Technologie-Stack
- **Runtime**: Node.js 18+
- **REST Framework**: Express.js 4.18.2
- **gRPC Framework**: @grpc/grpc-js 1.9.4 + @grpc/proto-loader 0.7.7
- **Datenbank**: MongoDB 6.0 mit Mongoose 7.0.5
- **Load Testing**: K6 (Grafana)
- **Containerisierung**: Docker + Docker Compose

**Quelle**: `package.json` (Zeile 1-28)

---

## 2. REST API Implementierung

### 2.1 Express Server (`src/index.js`)

**Middleware**:
```javascript
const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');

app.use(cors());
app.use(express.json());
```

**Mongoose Schema**:
```javascript
const itemSchema = new mongoose.Schema({
  name: { type: String, required: true },
  description: String,
  tags: [String],
  createdAt: { type: Date, default: Date.now }
});
const Item = mongoose.model('Item', itemSchema);
```

**Quelle**: `src/index.js` (Zeile 1-21)

### 2.2 REST Endpoints

| Endpoint | Methode | Beschreibung |
|----------|---------|--------------|
| `/items` | GET | Liste aller Items |
| `/items/:id` | GET | Einzelnes Item abrufen |
| `/items` | POST | Neues Item erstellen |
| `/items/:id` | PUT | Item aktualisieren |
| `/items/:id` | DELETE | Item löschen |

**Implementierung CREATE**:
```javascript
app.post('/items', async (req, res) => {
  try {
    const newItem = new Item(req.body);
    const saved = await newItem.save();
    res.status(201).json(saved);
  } catch (err) {
    res.status(400).json({ error: err.message });
  }
});
```

**Implementierung UPDATE**:
```javascript
app.put('/items/:id', async (req, res) => {
  try {
    const updated = await Item.findByIdAndUpdate(
      req.params.id, 
      req.body, 
      { new: true, runValidators: true }
    );
    if (!updated) return res.status(404).json({ error: 'Not found' });
    res.json(updated);
  } catch (err) {
    res.status(400).json({ error: err.message });
  }
});
```

**Implementierung DELETE**:
```javascript
app.delete('/items/:id', async (req, res) => {
  try {
    const del = await Item.findByIdAndDelete(req.params.id);
    if (!del) return res.status(404).json({ error: 'Not found' });
    res.json({ success: true });
  } catch (err) {
    res.status(400).json({ error: err.message });
  }
});
```

**Quelle**: `src/index.js` (Zeile 24-72)

### 2.3 Fehlerbehandlung
- **404**: Item nicht gefunden
- **400**: Ungültige ID oder Validierungsfehler
- **500**: Allgemeine Server-Fehler

---

## 3. gRPC API Implementierung

### 3.1 Protocol Buffers Definition (`protos/items.proto`)

**Service Definition**:
```protobuf
syntax = "proto3";
package items;

import "google/protobuf/empty.proto";

service ItemService {
  rpc ListItems(google.protobuf.Empty) returns (ItemList);
  rpc GetItem(ItemId) returns (Item);
  rpc CreateItem(CreateItemRequest) returns (Item);
  rpc UpdateItem(UpdateItemRequest) returns (Item);
  rpc DeleteItem(ItemId) returns (google.protobuf.Empty);
}
```

**Message Types**:
```protobuf
message Item {
  string id = 1;
  string name = 2;
  string description = 3;
  repeated string tags = 4;
  string createdAt = 5;
}

message CreateItemRequest {
  string name = 1;
  string description = 2;
  repeated string tags = 3;
}

message UpdateItemRequest {
  string id = 1;
  string name = 2;
  string description = 3;
  repeated string tags = 4;
}

message ItemId {
  string id = 1;
}

message ItemList {
  repeated Item items = 1;
}
```

**Quelle**: `protos/items.proto` (Zeile 1-43)

### 3.2 gRPC Server (`src/grpc_server.js`)

**Server Setup**:
```javascript
const grpc = require('@grpc/grpc-js');
const protoLoader = require('@grpc/proto-loader');

const PROTO_PATH = path.join(__dirname, '..', 'protos', 'items.proto');
const packageDef = protoLoader.loadSync(PROTO_PATH, { 
  keepCase: true, 
  longs: String, 
  enums: String, 
  defaults: true, 
  oneofs: true 
});
const proto = grpc.loadPackageDefinition(packageDef).items;
```

**Service Registrierung**:
```javascript
const server = new grpc.Server();
server.addService(proto.ItemService.service, {
  ListItems: listItems,
  GetItem: getItem,
  CreateItem: createItem,
  UpdateItem: updateItem,
  DeleteItem: deleteItem
});

server.bindAsync('0.0.0.0:50051', grpc.ServerCredentials.createInsecure(), 
  (err, port) => {
    if (err) throw err;
    server.start();
    console.log(`gRPC server running at 0.0.0.0:50051`);
  }
);
```

**Quelle**: `src/grpc_server.js` (Zeile 1-15, 83-96)

### 3.3 gRPC Handler Implementierung

**CREATE Handler**:
```javascript
async function createItem(call, callback) {
  try {
    const { name, description, tags } = call.request;
    const newItem = new Item({ name, description, tags });
    const saved = await newItem.save();
    callback(null, { 
      id: saved._id.toString(), 
      name: saved.name, 
      description: saved.description || '', 
      tags: saved.tags || [], 
      createdAt: saved.createdAt.toISOString() 
    });
  } catch (err) {
    callback({ code: grpc.status.INVALID_ARGUMENT, message: err.message });
  }
}
```

**UPDATE Handler**:
```javascript
async function updateItem(call, callback) {
  try {
    const { id, name, description, tags } = call.request;
    const updated = await Item.findByIdAndUpdate(
      id, 
      { name, description, tags }, 
      { new: true, runValidators: true }
    );
    if (!updated) {
      return callback({ 
        code: grpc.status.NOT_FOUND, 
        message: 'Not found' 
      });
    }
    callback(null, { 
      id: updated._id.toString(), 
      name: updated.name, 
      description: updated.description || '', 
      tags: updated.tags || [], 
      createdAt: updated.createdAt.toISOString() 
    });
  } catch (err) {
    callback({ code: grpc.status.INVALID_ARGUMENT, message: err.message });
  }
}
```

**DELETE Handler**:
```javascript
async function deleteItem(call, callback) {
  try {
    const { id } = call.request;
    const del = await Item.findByIdAndDelete(id);
    if (!del) {
      return callback({ 
        code: grpc.status.NOT_FOUND, 
        message: 'Not found' 
      });
    }
    callback(null, {});  // Empty response
  } catch (err) {
    callback({ code: grpc.status.INVALID_ARGUMENT, message: err.message });
  }
}
```

**Quelle**: `src/grpc_server.js` (Zeile 47-81)

### 3.4 gRPC Status Codes
- `grpc.status.NOT_FOUND`: Item existiert nicht
- `grpc.status.INVALID_ARGUMENT`: Ungültige Daten oder ID
- `grpc.status.OK`: Implizit bei erfolgreicher Callback-Ausführung

---

## 4. Datenbank

### 4.1 MongoDB Schema
Identisches Schema für REST und gRPC:
```javascript
{
  _id: ObjectId,            // MongoDB-generierte ID
  name: String (required),  // Item-Name
  description: String,      // Optionale Beschreibung
  tags: [String],          // Array von Tags
  createdAt: Date          // Automatisch gesetzt
}
```

### 4.2 Seeding
- **Datenmenge**: 100.000 Dokumente
- **Struktur**: Zufällige Namen, Beschreibungen, Tags
- **Script**: `src/seeder.js`
- **Command**: `npm run seed`

**Quelle**: `src/seeder.js`

---

## 5. Load Testing (K6)

### 5.1 Test-Architektur: Sequenzieller Ansatz

**Kritische Design-Entscheidung**:
- ❌ **NICHT parallel** (hätte Resource-Competition verursacht)
- ✅ **SEQUENZIELL**: Erst REST komplett (0-120s), dann gRPC (120-240s)

**Phase 1 (0-120s): REST**
```javascript
rest_create: { 
  rate: 4,  // 4 req/s × 120s = 480 Requests
  startTime: '0s'
},
rest_get: { 
  rate: 2,  // 240 Requests
  startTime: '0s'
},
rest_update: { 
  rate: 2,  // 240 Requests
  startTime: '0s'
},
rest_delete: { 
  rate: 2,  // 240 Requests
  startTime: '0s'
}
// → Total REST: 1200 Requests
```

**Phase 2 (120-240s): gRPC**
```javascript
grpc_create: { 
  rate: 4,  // IDENTISCH zu REST
  startTime: '120s'  // NACH REST!
},
grpc_get: { 
  rate: 2, 
  startTime: '120s'
},
grpc_update: { 
  rate: 2, 
  startTime: '120s'
},
grpc_delete: { 
  rate: 2, 
  startTime: '120s'
}
// → Total gRPC: 1200 Requests (identische Last)
```

**Quelle**: `tests/k6_rest_vs_grpc.js` (Zeile 7-100)

### 5.2 Executor-Konfiguration
- **Executor**: `constant-arrival-rate` (garantiert exakte Rate)
- **Timing**: Präzise Kontrolle über Request-Rate
- **VUs**: Dynamisch allokiert (preAllocatedVUs + maxVUs)
- **Tags**: Für separate Metrik-Analyse (api_type, operation)

### 5.3 K6 Custom Metrics
```javascript
const restLatency = new Trend('rest_latency');
const grpcLatency = new Trend('grpc_latency');
const restErrors = new Counter('rest_errors');
const grpcErrors = new Counter('grpc_errors');
const restSuccessRate = new Rate('rest_success_rate');
const grpcSuccessRate = new Rate('grpc_success_rate');
```

**Gemessene Metriken**:
- Latenz (avg, min, max, P95, P99)
- Throughput (requests/s)
- Fehlerrate und Success Rate
- Datenübertragung (sent/received bytes)

---

## 6. Monitoring

### 6.1 CPU und Memory Monitoring
**Script**: `scripts/monitor_cpu.sh`

**Datensammlung**:
```bash
docker stats --no-stream --format \
  "{{.Container}},{{.CPUPerc}},{{.MemUsage}},{{.MemPerc}}"
```

**Gesammelte Metriken**:
- CPU Auslastung (%)
- Memory Usage (MB)
- Memory Limit (MB)
- Memory Percentage (%)

**Output**: `results/cpu_metrics.csv` (876 Zeilen über 15.8 Minuten)

### 6.2 K6 Summary Export
```bash
k6 run --summary-export=/results/summary.json tests/k6_rest_vs_grpc.js
```

**Output**: `results/summary.json` (19 KB mit allen Metriken)

---

## 7. Visualisierung und Analyse

### 7.1 Excel Charts (`scripts/generate_excel_charts.py`)
**Generierte Charts**:
1. Latency Comparison (REST vs gRPC)
2. Throughput Comparison
3. Performance Improvement (%)
4. Percentile Distribution (P95/P99)
5. CPU Usage Over Time
6. Memory Usage Over Time
7. **Data Transfer per Request** (NEU)

**Technologie**: Python 3 mit `openpyxl`

### 7.2 PowerPoint Präsentation (`scripts/generate_presentation.py`)
**Struktur**: 19 Slides
- Methodology, Setup, Results
- Alle 7 Charts embedded
- Implications und Conclusions

**Technologie**: Python 3 mit `python-pptx`

---

## 8. Wichtige Implementierungs-Entscheidungen

### 8.1 Warum Node.js für gRPC?
- ✅ Einheitlicher Stack (REST + gRPC)
- ✅ Identische MongoDB-Anbindung
- ✅ Vergleichbare Runtime-Umgebung
- ✅ Eliminiert Language-Performance-Bias

### 8.2 Warum Mongoose für beide APIs?
- Identisches Schema und Validierung
- Gleiche Query-Performance
- Faire Vergleichsbasis

### 8.3 Warum sequenzielle Tests?
- ❌ Parallele Tests: REST hatte 14-42% Fehlerrate (Timeouts)
- ✅ Sequenzielle Tests: **100% Success Rate** für beide
- Eliminiert Resource-Competition
- Wissenschaftlich fundierter Vergleich

### 8.4 Warum constant-arrival-rate?
- Garantiert präzise Request-Rate
- Unabhängig von Response-Zeit
- Verhindert Throughput-Bias

---

## 9. Docker Setup

### 9.1 Services
```yaml
services:
  mongo:
    image: mongo:6.0
    ports: ["27017:27017"]
  
  api:
    build: .
    command: npm start
    ports: ["3000:3000"]
    depends_on: [mongo]
  
  grpc:
    build: .
    command: npm run grpc-server
    ports: ["50051:50051"]
    depends_on: [mongo]
  
  k6:
    image: grafana/k6:latest
    volumes: [./tests:/tests, ./results:/results]
    command: run --summary-export=/results/summary.json /tests/k6_rest_vs_grpc.js
```

**Quelle**: `docker-compose.yml`

---

## 10. Zusammenfassung der Code-Quellen

| Komponente | Datei | Zeilen | Beschreibung |
|------------|-------|--------|--------------|
| REST API | `src/index.js` | 1-87 | Express Server mit 5 Endpoints |
| gRPC Server | `src/grpc_server.js` | 1-104 | gRPC Server mit 5 RPCs |
| Proto Definition | `protos/items.proto` | 1-43 | Protocol Buffers Schema |
| K6 Test | `tests/k6_rest_vs_grpc.js` | 1-300+ | Sequenzieller Load Test |
| Seeder | `src/seeder.js` | 1-50+ | 100k Dokumente Generator |
| Dependencies | `package.json` | 1-28 | NPM Dependencies |
| CPU Monitor | `scripts/monitor_cpu.sh` | 1-30+ | Docker Stats Collection |
| Excel Charts | `scripts/generate_excel_charts.py` | 1-400+ | Chart Generation |
| PowerPoint | `scripts/generate_presentation.py` | 1-200+ | Presentation Generation |

---

## 11. Reproduzierbarkeit

### Kompletter Test-Ablauf:
```bash
# 1. Datenbank seeden
npm run seed

# 2. Test mit Monitoring
npm run test:monitor

# 3. Charts generieren
npm run generate:charts

# 4. Präsentation generieren
npm run generate:presentation
```

### Erwartete Outputs:
- `results/summary.json` (K6 Metriken)
- `results/cpu_metrics.csv` (System Metriken)
- `results/performance_analysis.xlsx` (7 Charts)
- `results/REST_vs_gRPC_Presentation.pptx` (19 Slides)

---

## 12. Literatur und Technologie-Referenzen

### Verwendete Technologien:
1. **Express.js**: https://expressjs.com/
2. **gRPC Node.js**: https://grpc.io/docs/languages/node/
3. **Protocol Buffers**: https://protobuf.dev/
4. **Mongoose**: https://mongoosejs.com/
5. **K6**: https://k6.io/docs/
6. **Docker**: https://docs.docker.com/

### Best Practices befolgt:
- gRPC: Unary RPCs für CRUD Operations
- REST: RESTful Design Principles
- MongoDB: Schema Validation
- K6: Constant Arrival Rate Pattern
- Docker: Multi-Container Orchestration

---

**Erstellt**: 9. November 2025  
**Version**: 1.0  
**Experiment**: REST vs gRPC Performance Comparison
