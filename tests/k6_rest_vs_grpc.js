import http from 'k6/http';
import { check, sleep } from 'k6';
import { Trend, Counter, Rate, Gauge } from 'k6/metrics';
import grpc from 'k6/net/grpc';
import { textSummary } from 'https://jslib.k6.io/k6-summary/0.0.1/index.js';

export let options = {
  scenarios: {
    // ═══════════════════════════════════════════════════════════════════════════
    // SEQUENZIELLER TEST: ERST REST KOMPLETT (0-120s), DANN gRPC (120-240s)
    // ═══════════════════════════════════════════════════════════════════════════
    // Jede Phase macht ~1000 Requests (250 GET + 500 CREATE + 125 UPDATE + 125 DELETE)
    
    // ───────────────────────────────────────────────────────────────────────────
    // PHASE 1: REST (0-120s)
    // ───────────────────────────────────────────────────────────────────────────
    rest_get: { 
      executor: 'constant-arrival-rate', 
      exec: 'restGet', 
      rate: 2,  // 2 req/s × 120s = 240 Requests
      timeUnit: '1s',
      duration: '120s',
      startTime: '0s',  // Start sofort
      preAllocatedVUs: 10,
      maxVUs: 50,
      tags: { api_type: 'rest', operation: 'get' }
    },
    rest_create: { 
      executor: 'constant-arrival-rate', 
      exec: 'restCreate', 
      rate: 4,  // 4 req/s × 120s = 480 Requests
      timeUnit: '1s',
      duration: '120s',
      startTime: '0s',
      preAllocatedVUs: 10,
      maxVUs: 50,
      tags: { api_type: 'rest', operation: 'create' }
    },
    rest_update: { 
      executor: 'constant-arrival-rate', 
      exec: 'restUpdate', 
      rate: 2,  // 2 req/s × 120s = 240 Requests (angepasst von 1.1)
      timeUnit: '1s',
      duration: '120s',
      startTime: '0s',
      preAllocatedVUs: 10,
      maxVUs: 100,
      tags: { api_type: 'rest', operation: 'update' }
    },
    rest_delete: { 
      executor: 'constant-arrival-rate', 
      exec: 'restDelete', 
      rate: 2,  // 2 req/s × 120s = 240 Requests (angepasst von 1.2)
      timeUnit: '1s',
      duration: '120s',
      startTime: '0s',
      preAllocatedVUs: 10,
      maxVUs: 100,
      tags: { api_type: 'rest', operation: 'delete' }
    },
    
    // ───────────────────────────────────────────────────────────────────────────
    // PHASE 2: gRPC (120-240s) - NACH REST!
    // ───────────────────────────────────────────────────────────────────────────
    grpc_get: { 
      executor: 'constant-arrival-rate', 
      exec: 'grpcGet', 
      rate: 2,  // IDENTISCH zu REST: 2 req/s × 120s = 240 Requests
      timeUnit: '1s',
      duration: '120s',
      startTime: '120s',  // Start NACH REST
      preAllocatedVUs: 10,
      maxVUs: 50,
      tags: { api_type: 'grpc', operation: 'get' }
    },
    grpc_create: { 
      executor: 'constant-arrival-rate', 
      exec: 'grpcCreate', 
      rate: 4,  // IDENTISCH zu REST: 4 req/s × 120s = 480 Requests
      timeUnit: '1s',
      duration: '120s',
      startTime: '120s',
      preAllocatedVUs: 10,
      maxVUs: 50,
      tags: { api_type: 'grpc', operation: 'create' }
    },
    grpc_update: { 
      executor: 'constant-arrival-rate', 
      exec: 'grpcUpdate', 
      rate: 2,  // IDENTISCH zu REST: 2 req/s × 120s = 240 Requests (angepasst von 1.1)
      timeUnit: '1s',
      duration: '120s',
      startTime: '120s',
      preAllocatedVUs: 10,
      maxVUs: 100,
      tags: { api_type: 'grpc', operation: 'update' }
    },
    grpc_delete: { 
      executor: 'constant-arrival-rate', 
      exec: 'grpcDelete', 
      rate: 2,  // IDENTISCH zu REST: 2 req/s × 120s = 240 Requests (angepasst von 1.2)
      timeUnit: '1s',
      duration: '120s',
      startTime: '120s',
      preAllocatedVUs: 10,
      maxVUs: 100,
      tags: { api_type: 'grpc', operation: 'delete' }
    }
  },
  thresholds: {
    // Thresholds für 100k Datensätze - angepasst für sequenziellen Test
    'http_req_duration{api_type:rest,operation:get}': ['p(95)<60000'],      // 60s für GET
    'http_req_duration{api_type:rest,operation:create}': ['p(95)<10000'],   // 10s für CREATE
    'http_req_duration{api_type:rest,operation:update}': ['p(95)<60000'],   // 60s für UPDATE
    'http_req_duration{api_type:rest,operation:delete}': ['p(95)<60000'],   // 60s für DELETE
    'http_req_failed{api_type:rest}': ['rate<0.10'],  // 10% Fehlerrate
    
    'grpc_req_duration{api_type:grpc,operation:get}': ['p(95)<60000'],      // 60s für GET
    'grpc_req_duration{api_type:grpc,operation:create}': ['p(95)<10000'],   // 10s für CREATE
    'grpc_req_duration{api_type:grpc,operation:update}': ['p(95)<30000'],   // 30s für UPDATE
    'grpc_req_duration{api_type:grpc,operation:delete}': ['p(95)<30000'],   // 30s für DELETE
    'grpc_error_rate{api_type:grpc}': ['rate<0.10'],  // 10% Fehlerrate
    
    'rest_requests_per_second': ['value>0.5'],   // Mindestens 0.5 req/s
    'grpc_requests_per_second': ['value>0.5']    // Mindestens 0.5 req/s
  },
  summaryTrendStats: ['min', 'avg', 'med', 'max', 'p(90)', 'p(95)', 'p(99)', 'p(99.9)', 'count']
};

const REST_BASE = __ENV.REST_BASE || 'http://host.docker.internal:3000';
const GRPC_ADDR = __ENV.GRPC_ADDR || 'host.docker.internal:50051';
// ensure PROTO_PATH has a safe default and is defined in the init/module context
const PROTO_PATH = __ENV.PROTO_PATH || '/scripts/protos/items.proto';

// ==================== CUSTOM METRICS ====================
// Latenz-Metriken (in Millisekunden)
const restGetLatency = new Trend('rest_get_latency_ms', true);
const restCreateLatency = new Trend('rest_create_latency_ms', true);
const restUpdateLatency = new Trend('rest_update_latency_ms', true);
const restDeleteLatency = new Trend('rest_delete_latency_ms', true);
const grpcGetLatency = new Trend('grpc_get_latency_ms', true);
const grpcCreateLatency = new Trend('grpc_create_latency_ms', true);
const grpcUpdateLatency = new Trend('grpc_update_latency_ms', true);
const grpcDeleteLatency = new Trend('grpc_delete_latency_ms', true);

// Verbindungsaufbau-Metriken
const restConnectTime = new Trend('rest_connect_time_ms', true);
const restTlsHandshakeTime = new Trend('rest_tls_handshake_time_ms', true);
const restWaitingTime = new Trend('rest_waiting_time_ms', true);
const restReceivingTime = new Trend('rest_receiving_time_ms', true);

// Datendurchsatz-Metriken (Bytes)
const restDataSent = new Counter('rest_data_sent_bytes');
const restDataReceived = new Counter('rest_data_received_bytes');
const grpcDataSent = new Counter('grpc_data_sent_bytes');
const grpcDataReceived = new Counter('grpc_data_received_bytes');

// Request-Zähler und Raten
const restRequestCount = new Counter('rest_request_count');
const grpcRequestCount = new Counter('grpc_request_count');
const restSuccessRate = new Rate('rest_success_rate');
const grpcSuccessRate = new Rate('grpc_success_rate');
const grpcErrorRate = new Rate('grpc_error_rate');

// Durchsatz pro Sekunde (wird am Ende berechnet)
const restRequestsPerSecond = new Gauge('rest_requests_per_second');
const grpcRequestsPerSecond = new Gauge('grpc_requests_per_second');

// Payload-Größen
const restGetPayloadSize = new Trend('rest_get_payload_size_bytes', true);
const restCreatePayloadSize = new Trend('rest_create_payload_size_bytes', true);
const restUpdatePayloadSize = new Trend('rest_update_payload_size_bytes', true);
const restDeletePayloadSize = new Trend('rest_delete_payload_size_bytes', true);
const grpcGetPayloadSize = new Trend('grpc_get_payload_size_bytes', true);
const grpcCreatePayloadSize = new Trend('grpc_create_payload_size_bytes', true);
const grpcUpdatePayloadSize = new Trend('grpc_update_payload_size_bytes', true);
const grpcDeletePayloadSize = new Trend('grpc_delete_payload_size_bytes', true);

// Fehler-Zähler
const restErrors = new Counter('rest_errors');
const grpcErrors = new Counter('grpc_errors');

// create and fully-initialize the gRPC client in the init context so VUs can reuse it
const protoClient = new grpc.Client();
let grpcReady = false;
// track whether we've successfully connected (execution context)
let clientConnected = false;
try {
  // Load proto files - k6 expects the import path for google.protobuf to be available
  // We load items.proto which imports google/protobuf/empty.proto
  // The import path is resolved relative to the proto file location
  protoClient.load(['/scripts/protos'], 'items.proto');
  // DO NOT connect in init context — k6 disallows connecting to external
  // servers during init. We'll connect lazily in the execution context
  // (inside the VU functions) to avoid the "connecting in init context"
  // error.
  grpcReady = true; // proto loaded successfully
  console.log('gRPC client ready, proto loaded from /scripts/protos/items.proto, connecting to', GRPC_ADDR);
} catch (e) {
  // If proto loading or connect fails, log and leave grpcReady=false so gRPC scenarios skip
  console.error('failed to load proto:', e);
}

// custom metrics to capture gRPC latencies so they appear in the k6 summary
const grpcListTrend = new Trend('grpc_list_duration_ms');
const grpcCreateTrend = new Trend('grpc_create_duration_ms');
const grpcUpdateTrend = new Trend('grpc_update_duration_ms');
const grpcDeleteTrend = new Trend('grpc_delete_duration_ms');

export function restGet() {
  const res = http.get(`${REST_BASE}/items`, {
    tags: { name: 'rest_get' }
  });
  
  // Latenz-Metrik
  restGetLatency.add(res.timings.duration);
  
  // Verbindungs-Metriken
  restConnectTime.add(res.timings.connecting);
  restTlsHandshakeTime.add(res.timings.tls_handshaking);
  restWaitingTime.add(res.timings.waiting);
  restReceivingTime.add(res.timings.receiving);
  
  // Datendurchsatz
  const sentBytes = res.request ? (res.request.body ? res.request.body.length : 0) : 0;
  const receivedBytes = res.body ? res.body.length : 0;
  restDataSent.add(sentBytes);
  restDataReceived.add(receivedBytes);
  restGetPayloadSize.add(receivedBytes);
  
  // Request-Zähler und Erfolgsrate
  restRequestCount.add(1);
  const success = res.status === 200;
  restSuccessRate.add(success ? 1 : 0);
  
  if (!success) {
    restErrors.add(1);
  }
  
  check(res, { 'rest list status 200': (r) => r.status === 200 });
  sleep(0.3);
}

export function restCreate() {
  const payload = JSON.stringify({ name: `k6-rest-${__VU}-${__ITER}`, description: 'created by k6', tags: ['k6','rest'] });
  const headers = { 'Content-Type': 'application/json' };
  const res = http.post(`${REST_BASE}/items`, payload, { headers });
  
  // Latenz-Metrik
  restCreateLatency.add(res.timings.duration);
  
  // Verbindungs-Metriken
  restConnectTime.add(res.timings.connecting);
  restTlsHandshakeTime.add(res.timings.tls_handshaking);
  restWaitingTime.add(res.timings.waiting);
  restReceivingTime.add(res.timings.receiving);
  
  // Datendurchsatz
  const sentBytes = payload.length;
  const receivedBytes = res.body ? res.body.length : 0;
  restDataSent.add(sentBytes);
  restDataReceived.add(receivedBytes);
  restCreatePayloadSize.add(sentBytes);
  
  // Request-Zähler und Erfolgsrate
  restRequestCount.add(1);
  const success = res.status === 201;
  restSuccessRate.add(success ? 1 : 0);
  
  if (!success) {
    restErrors.add(1);
  }
  
  check(res, { 'rest create status 201': (r) => r.status === 201 });
  sleep(1);
}

export function restUpdate() {
  // Erst ein Item aus der Liste holen
  const listRes = http.get(`${REST_BASE}/items`);
  if (listRes.status !== 200) {
    return; // Request fehlgeschlagen
  }
  
  const items = listRes.json(); // API returned direkt ein Array
  if (!items || !Array.isArray(items) || items.length === 0) {
    return; // Keine Items vorhanden
  }
  
  // Zufälliges Item auswählen
  const randomItem = items[Math.floor(Math.random() * items.length)];
  const itemId = randomItem._id;
  
  const payload = JSON.stringify({
    name: `Updated_${Date.now()}`,
    description: `Updated by k6 at ${new Date().toISOString()}`,
    tags: ['k6', 'rest', 'updated']
  });
  
  const res = http.put(`${REST_BASE}/items/${itemId}`, payload, {
    headers: { 'Content-Type': 'application/json' },
    tags: { api_type: 'rest', operation: 'update' }
  });
  
  console.log(`[REST UPDATE] PUT response status: ${res.status}, duration: ${res.timings.duration}ms`);
  
  // Latenz-Metrik
  restUpdateLatency.add(res.timings.duration);
  
  // Verbindungs-Metriken
  restConnectTime.add(res.timings.connecting);
  restTlsHandshakeTime.add(res.timings.tls_handshaking);
  restWaitingTime.add(res.timings.waiting);
  restReceivingTime.add(res.timings.receiving);
  
  // Datendurchsatz
  const sentBytes = payload.length;
  const receivedBytes = res.body ? res.body.length : 0;
  restDataSent.add(sentBytes);
  restDataReceived.add(receivedBytes);
  restUpdatePayloadSize.add(sentBytes);
  
  // Request-Zähler und Erfolgsrate
  restRequestCount.add(1);
  const success = res.status === 200;
  restSuccessRate.add(success ? 1 : 0);
  
  if (!success) {
    restErrors.add(1);
  }
  
  check(res, { 'rest update status 200': (r) => r.status === 200 });
  sleep(0.8);
}

export function restDelete() {
  // Erst ein Item aus der Liste holen
  const listRes = http.get(`${REST_BASE}/items`);
  if (listRes.status !== 200) {
    return; // Request fehlgeschlagen
  }
  
  const items = listRes.json(); // API returned direkt ein Array
  if (!items || !Array.isArray(items) || items.length === 0) {
    return; // Keine Items vorhanden
  }
  
  // Zufälliges Item auswählen (aber nicht alle löschen!)
  const randomItem = items[Math.floor(Math.random() * items.length)];
  const itemId = randomItem._id;
  
  const res = http.del(`${REST_BASE}/items/${itemId}`, null, {
    tags: { api_type: 'rest', operation: 'delete' }
  });
  
  // Latenz-Metrik
  restDeleteLatency.add(res.timings.duration);
  
  // Verbindungs-Metriken
  restConnectTime.add(res.timings.connecting);
  restTlsHandshakeTime.add(res.timings.tls_handshaking);
  restWaitingTime.add(res.timings.waiting);
  restReceivingTime.add(res.timings.receiving);
  
  // Datendurchsatz
  const sentBytes = 0; // DELETE hat keinen Body
  const receivedBytes = res.body ? res.body.length : 0;
  restDataSent.add(sentBytes);
  restDataReceived.add(receivedBytes);
  restDeletePayloadSize.add(receivedBytes);
  
  // Request-Zähler und Erfolgsrate
  restRequestCount.add(1);
  const success = res.status === 200 || res.status === 204;
  restSuccessRate.add(success ? 1 : 0);
  
  if (!success) {
    restErrors.add(1);
  }
  
  check(res, { 'rest delete status 200/204': (r) => r.status === 200 || r.status === 204 });
  sleep(1.2);
}

export function grpcGet() {
  try {
    if (!grpcReady) {
      throw new Error('grpc client not ready');
    }
    // ensure connected in execution context (connecting in init is not allowed)
    if (!clientConnected) {
      let tries = 0;
      while (!clientConnected && tries < 10) {
        try {
          protoClient.connect(GRPC_ADDR, { plaintext: true });
          clientConnected = true;
          console.log('gRPC client connected to', GRPC_ADDR);
        } catch (e) {
          tries++;
          // brief backoff before retrying
          sleep(0.5);
        }
      }
      if (!clientConnected) {
        throw new Error('failed to connect gRPC client after retries');
      }
    }
    
    const t0 = Date.now();
    const r = protoClient.invoke('items.ItemService/ListItems', {});
    const dur = Date.now() - t0;
    
    // Latenz-Metriken
    grpcListTrend.add(dur);
    grpcGetLatency.add(dur);
    
    // Payload-Größe (geschätzt aus response)
    const payloadSize = r && r.message ? JSON.stringify(r.message).length : 0;
    grpcDataReceived.add(payloadSize);
    grpcGetPayloadSize.add(payloadSize);
    
    // Request-Zähler und Erfolgsrate
    grpcRequestCount.add(1);
    const success = r && r.status === grpc.StatusOK;
    grpcSuccessRate.add(success ? 1 : 0);
    
    if (!success) {
      grpcErrors.add(1);
      grpcErrorRate.add(1);
    } else {
      grpcErrorRate.add(0);
    }
    
    check(r, { 'grpc list status ok': (res) => res && res.status === grpc.StatusOK });
  } catch (err) {
    console.error('grpcGet error', err);
    grpcErrors.add(1);
    grpcErrorRate.add(1);
    grpcRequestCount.add(1);
    grpcSuccessRate.add(0);
  } finally {
  }
  sleep(1);
}

export function grpcCreate() {
  try {
    if (!grpcReady) {
      throw new Error('grpc client not ready');
    }
    // ensure connected in execution context (connecting in init is not allowed)
    if (!clientConnected) {
      let tries = 0;
      while (!clientConnected && tries < 10) {
        try {
          protoClient.connect(GRPC_ADDR, { plaintext: true });
          clientConnected = true;
          console.log('gRPC client connected to', GRPC_ADDR);
        } catch (e) {
          tries++;
          sleep(0.5);
        }
      }
      if (!clientConnected) {
        throw new Error('failed to connect gRPC client after retries');
      }
    }
    
    const payload = { name: `k6-grpc-${__VU}-${__ITER}`, description: 'created by k6', tags: ['k6','grpc'] };
    const payloadSize = JSON.stringify(payload).length;
    
    const t0 = Date.now();
    const r = protoClient.invoke('items.ItemService/CreateItem', payload);
    const dur = Date.now() - t0;
    
    // Latenz-Metriken
    grpcCreateTrend.add(dur);
    grpcCreateLatency.add(dur);
    
    // Payload-Größen
    grpcDataSent.add(payloadSize);
    grpcCreatePayloadSize.add(payloadSize);
    const responseSize = r && r.message ? JSON.stringify(r.message).length : 0;
    grpcDataReceived.add(responseSize);
    
    // Request-Zähler und Erfolgsrate
    grpcRequestCount.add(1);
    const success = r && r.status === grpc.StatusOK;
    grpcSuccessRate.add(success ? 1 : 0);
    
    if (!success) {
      grpcErrors.add(1);
      grpcErrorRate.add(1);
    } else {
      grpcErrorRate.add(0);
    }
    
    check(r, { 'grpc create status ok': (res) => res && res.status === grpc.StatusOK });
  } catch (err) {
    console.error('grpcCreate error', err);
    grpcErrors.add(1);
    grpcErrorRate.add(1);
    grpcRequestCount.add(1);
    grpcSuccessRate.add(0);
  } finally {
  }
  sleep(1);
}

export function grpcUpdate() {
  try {
    if (!grpcReady) {
      throw new Error('grpc client not ready');
    }
    // ensure connected in execution context
    if (!clientConnected) {
      let tries = 0;
      while (!clientConnected && tries < 10) {
        try {
          protoClient.connect(GRPC_ADDR, { plaintext: true });
          clientConnected = true;
          console.log('gRPC client connected to', GRPC_ADDR);
        } catch (e) {
          tries++;
          sleep(0.5);
        }
      }
      if (!clientConnected) {
        throw new Error('failed to connect gRPC client after retries');
      }
    }
    
    // Erstelle zuerst ein Item zum Updaten
    const createPayload = {
      name: `grpcUpdate_item_${__VU}_${__ITER}`,
      description: 'item for update',
      tags: ['k6', 'grpc', 'toupdate']
    };
    const createResult = protoClient.invoke('items.ItemService/CreateItem', createPayload);
    if (!createResult || createResult.status !== grpc.StatusOK || !createResult.message || !createResult.message.id) {
      console.error(`grpcUpdate: CreateItem failed - status=${createResult?.status}, hasMessage=${!!createResult?.message}, hasId=${!!createResult?.message?.id}`);
      return; // Konnte kein Item erstellen
    }
    
    const itemId = createResult.message.id;
    console.log(`grpcUpdate: Successfully created item ${itemId}, now updating...`);
    
    const payload = {
      id: itemId,
      name: `Updated_gRPC_${__VU}_${__ITER}`,
      description: 'updated by k6 gRPC',
      tags: ['k6', 'grpc', 'updated']
    };
    const payloadSize = JSON.stringify(payload).length;
    
    const t0 = Date.now();
    const r = protoClient.invoke('items.ItemService/UpdateItem', payload);
    const dur = Date.now() - t0;
    
    // Latenz-Metriken
    grpcUpdateTrend.add(dur);
    grpcUpdateLatency.add(dur);
    
    // Payload-Größen
    grpcDataSent.add(payloadSize);
    grpcUpdatePayloadSize.add(payloadSize);
    const responseSize = r && r.message ? JSON.stringify(r.message).length : 0;
    grpcDataReceived.add(responseSize);
    
    // Request-Zähler und Erfolgsrate
    grpcRequestCount.add(1);
    const success = r && r.status === grpc.StatusOK;
    grpcSuccessRate.add(success ? 1 : 0);
    
    if (!success) {
      grpcErrors.add(1);
      grpcErrorRate.add(1);
    } else {
      grpcErrorRate.add(0);
    }
    
    check(r, { 'grpc update status ok': (res) => res && res.status === grpc.StatusOK });
  } catch (err) {
    console.error('grpcUpdate error', err);
    grpcErrors.add(1);
    grpcErrorRate.add(1);
    grpcRequestCount.add(1);
    grpcSuccessRate.add(0);
  } finally {
  }
  sleep(0.8);
}

export function grpcDelete() {
  try {
    if (!grpcReady) {
      throw new Error('grpc client not ready');
    }
    // ensure connected in execution context
    if (!clientConnected) {
      let tries = 0;
      while (!clientConnected && tries < 10) {
        try {
          protoClient.connect(GRPC_ADDR, { plaintext: true });
          clientConnected = true;
          console.log('gRPC client connected to', GRPC_ADDR);
        } catch (e) {
          tries++;
          sleep(0.5);
        }
      }
      if (!clientConnected) {
        throw new Error('failed to connect gRPC client after retries');
      }
    }
    
    // Erstelle zuerst ein Item zum Löschen
    const createPayload = {
      name: `grpcDelete_item_${__VU}_${__ITER}`,
      description: 'item for delete',
      tags: ['k6', 'grpc', 'todelete']
    };
    const createResult = protoClient.invoke('items.ItemService/CreateItem', createPayload);
    if (!createResult || createResult.status !== grpc.StatusOK || !createResult.message || !createResult.message.id) {
      console.error(`grpcDelete: CreateItem failed - status=${createResult?.status}, hasMessage=${!!createResult?.message}, hasId=${!!createResult?.message?.id}`);
      return; // Konnte kein Item erstellen
    }
    
    const itemId = createResult.message.id;
    console.log(`grpcDelete: Successfully created item ${itemId}, now deleting...`);
    
    const payload = { id: itemId };
    const payloadSize = JSON.stringify(payload).length;
    
    const t0 = Date.now();
    const r = protoClient.invoke('items.ItemService/DeleteItem', payload);
    const dur = Date.now() - t0;
    
    // Latenz-Metriken
    grpcDeleteTrend.add(dur);
    grpcDeleteLatency.add(dur);
    
    // Payload-Größen
    grpcDataSent.add(payloadSize);
    grpcDeletePayloadSize.add(payloadSize);
    const responseSize = 0; // Delete gibt Empty zurück
    grpcDataReceived.add(responseSize);
    
    // Request-Zähler und Erfolgsrate
    grpcRequestCount.add(1);
    const success = r && r.status === grpc.StatusOK;
    grpcSuccessRate.add(success ? 1 : 0);
    
    if (!success) {
      grpcErrors.add(1);
      grpcErrorRate.add(1);
    } else {
      grpcErrorRate.add(0);
    }
    
    check(r, { 'grpc delete status ok': (res) => res && res.status === grpc.StatusOK });
  } catch (err) {
    console.error('grpcDelete error', err);
    grpcErrors.add(1);
    grpcErrorRate.add(1);
    grpcRequestCount.add(1);
    grpcSuccessRate.add(0);
  } finally {
  }
  sleep(1.2);
}

// ==================== CUSTOM SUMMARY HANDLER ====================
export function handleSummary(data) {
  // Calculate test duration
  const testDuration = (data.state.testRunDurationMs || 0) / 1000;
  
  // Extract metric values safely
  const getMetricValue = (metricName, stat = 'avg') => {
    const metric = data.metrics[metricName];
    if (!metric || !metric.values) {
      // Debug: Log missing metrics
      if (metricName.includes('update') || metricName.includes('delete')) {
        console.log(`⚠️  Metric not found: ${metricName}`);
      }
      return 0;
    }
    return metric.values[stat] || 0;
  };
  
  const getMetricCount = (metricName) => {
    const metric = data.metrics[metricName];
    if (!metric || !metric.values) return 0;
    return metric.values.count || 0;
  };
  
  // Build comprehensive comparison object
  const comparison = {
    test_info: {
      duration_seconds: testDuration,
      timestamp: new Date().toISOString(),
      scenarios: Object.keys(data.root_group.groups || {})
    },
    
    // REST Metriken
    rest: {
      latency: {
        get: {
          min_ms: getMetricValue('rest_get_latency_ms', 'min'),
          avg_ms: getMetricValue('rest_get_latency_ms', 'avg'),
          median_ms: getMetricValue('rest_get_latency_ms', 'med'),
          max_ms: getMetricValue('rest_get_latency_ms', 'max'),
          p90_ms: getMetricValue('rest_get_latency_ms', 'p(90)'),
          p95_ms: getMetricValue('rest_get_latency_ms', 'p(95)'),
          p99_ms: getMetricValue('rest_get_latency_ms', 'p(99)'),
          p99_9_ms: getMetricValue('rest_get_latency_ms', 'p(99.9)')
        },
        create: {
          min_ms: getMetricValue('rest_create_latency_ms', 'min'),
          avg_ms: getMetricValue('rest_create_latency_ms', 'avg'),
          median_ms: getMetricValue('rest_create_latency_ms', 'med'),
          max_ms: getMetricValue('rest_create_latency_ms', 'max'),
          p90_ms: getMetricValue('rest_create_latency_ms', 'p(90)'),
          p95_ms: getMetricValue('rest_create_latency_ms', 'p(95)'),
          p99_ms: getMetricValue('rest_create_latency_ms', 'p(99)'),
          p99_9_ms: getMetricValue('rest_create_latency_ms', 'p(99.9)')
        },
        update: {
          min_ms: getMetricValue('rest_update_latency_ms', 'min'),
          avg_ms: getMetricValue('rest_update_latency_ms', 'avg'),
          median_ms: getMetricValue('rest_update_latency_ms', 'med'),
          max_ms: getMetricValue('rest_update_latency_ms', 'max'),
          p90_ms: getMetricValue('rest_update_latency_ms', 'p(90)'),
          p95_ms: getMetricValue('rest_update_latency_ms', 'p(95)'),
          p99_ms: getMetricValue('rest_update_latency_ms', 'p(99)'),
          p99_9_ms: getMetricValue('rest_update_latency_ms', 'p(99.9)')
        },
        delete: {
          min_ms: getMetricValue('rest_delete_latency_ms', 'min'),
          avg_ms: getMetricValue('rest_delete_latency_ms', 'avg'),
          median_ms: getMetricValue('rest_delete_latency_ms', 'med'),
          max_ms: getMetricValue('rest_delete_latency_ms', 'max'),
          p90_ms: getMetricValue('rest_delete_latency_ms', 'p(90)'),
          p95_ms: getMetricValue('rest_delete_latency_ms', 'p(95)'),
          p99_ms: getMetricValue('rest_delete_latency_ms', 'p(99)'),
          p99_9_ms: getMetricValue('rest_delete_latency_ms', 'p(99.9)')
        }
      },
      connection: {
        connect_time_avg_ms: getMetricValue('rest_connect_time_ms', 'avg'),
        tls_handshake_avg_ms: getMetricValue('rest_tls_handshake_time_ms', 'avg'),
        waiting_time_avg_ms: getMetricValue('rest_waiting_time_ms', 'avg'),
        receiving_time_avg_ms: getMetricValue('rest_receiving_time_ms', 'avg')
      },
      throughput: {
        total_requests: getMetricCount('rest_request_count'),
        requests_per_second: testDuration > 0 ? getMetricCount('rest_request_count') / testDuration : 0,
        data_sent_bytes: getMetricCount('rest_data_sent_bytes'),
        data_received_bytes: getMetricCount('rest_data_received_bytes'),
        data_sent_mb: getMetricCount('rest_data_sent_bytes') / (1024 * 1024),
        data_received_mb: getMetricCount('rest_data_received_bytes') / (1024 * 1024),
        throughput_sent_mbps: testDuration > 0 ? (getMetricCount('rest_data_sent_bytes') / (1024 * 1024)) / testDuration : 0,
        throughput_received_mbps: testDuration > 0 ? (getMetricCount('rest_data_received_bytes') / (1024 * 1024)) / testDuration : 0
      },
      payload: {
        get_avg_bytes: getMetricValue('rest_get_payload_size_bytes', 'avg'),
        create_avg_bytes: getMetricValue('rest_create_payload_size_bytes', 'avg'),
        update_avg_bytes: getMetricValue('rest_update_payload_size_bytes', 'avg'),
        delete_avg_bytes: getMetricValue('rest_delete_payload_size_bytes', 'avg')
      },
      reliability: {
        success_rate_percent: getMetricValue('rest_success_rate', 'rate') * 100,
        total_errors: getMetricCount('rest_errors')
      }
    },
    
    // gRPC Metriken
    grpc: {
      latency: {
        get: {
          min_ms: getMetricValue('grpc_get_latency_ms', 'min'),
          avg_ms: getMetricValue('grpc_get_latency_ms', 'avg'),
          median_ms: getMetricValue('grpc_get_latency_ms', 'med'),
          max_ms: getMetricValue('grpc_get_latency_ms', 'max'),
          p90_ms: getMetricValue('grpc_get_latency_ms', 'p(90)'),
          p95_ms: getMetricValue('grpc_get_latency_ms', 'p(95)'),
          p99_ms: getMetricValue('grpc_get_latency_ms', 'p(99)'),
          p99_9_ms: getMetricValue('grpc_get_latency_ms', 'p(99.9)')
        },
        create: {
          min_ms: getMetricValue('grpc_create_latency_ms', 'min'),
          avg_ms: getMetricValue('grpc_create_latency_ms', 'avg'),
          median_ms: getMetricValue('grpc_create_latency_ms', 'med'),
          max_ms: getMetricValue('grpc_create_latency_ms', 'max'),
          p90_ms: getMetricValue('grpc_create_latency_ms', 'p(90)'),
          p95_ms: getMetricValue('grpc_create_latency_ms', 'p(95)'),
          p99_ms: getMetricValue('grpc_create_latency_ms', 'p(99)'),
          p99_9_ms: getMetricValue('grpc_create_latency_ms', 'p(99.9)')
        },
        update: {
          min_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:update}', 'min'),
          avg_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:update}', 'avg'),
          median_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:update}', 'med'),
          max_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:update}', 'max'),
          p90_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:update}', 'p(90)'),
          p95_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:update}', 'p(95)'),
          p99_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:update}', 'p(99)'),
          p99_9_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:update}', 'p(99.9)')
        },
        delete: {
          min_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:delete}', 'min'),
          avg_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:delete}', 'avg'),
          median_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:delete}', 'med'),
          max_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:delete}', 'max'),
          p90_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:delete}', 'p(90)'),
          p95_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:delete}', 'p(95)'),
          p99_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:delete}', 'p(99)'),
          p99_9_ms: getMetricValue('grpc_req_duration{api_type:grpc,operation:delete}', 'p(99.9)')
        }
      },
      throughput: {
        total_requests: getMetricCount('grpc_request_count'),
        requests_per_second: testDuration > 0 ? getMetricCount('grpc_request_count') / testDuration : 0,
        data_sent_bytes: getMetricCount('grpc_data_sent_bytes'),
        data_received_bytes: getMetricCount('grpc_data_received_bytes'),
        data_sent_mb: getMetricCount('grpc_data_sent_bytes') / (1024 * 1024),
        data_received_mb: getMetricCount('grpc_data_received_bytes') / (1024 * 1024),
        throughput_sent_mbps: testDuration > 0 ? (getMetricCount('grpc_data_sent_bytes') / (1024 * 1024)) / testDuration : 0,
        throughput_received_mbps: testDuration > 0 ? (getMetricCount('grpc_data_received_bytes') / (1024 * 1024)) / testDuration : 0
      },
      payload: {
        get_avg_bytes: getMetricValue('grpc_get_payload_size_bytes', 'avg'),
        create_avg_bytes: getMetricValue('grpc_create_payload_size_bytes', 'avg'),
        update_avg_bytes: getMetricValue('grpc_update_payload_size_bytes', 'avg'),
        delete_avg_bytes: getMetricValue('grpc_delete_payload_size_bytes', 'avg')
      },
      reliability: {
        success_rate_percent: getMetricValue('grpc_success_rate', 'rate') * 100,
        error_rate_percent: getMetricValue('grpc_error_rate', 'rate') * 100,
        total_errors: getMetricCount('grpc_errors')
      }
    }
  };
  
  // Calculate performance differences
  comparison.performance_delta = {
    latency_get_avg_improvement_percent: comparison.rest.latency.get.avg_ms > 0 
      ? ((comparison.rest.latency.get.avg_ms - comparison.grpc.latency.get.avg_ms) / comparison.rest.latency.get.avg_ms * 100).toFixed(2)
      : 0,
    latency_create_avg_improvement_percent: comparison.rest.latency.create.avg_ms > 0
      ? ((comparison.rest.latency.create.avg_ms - comparison.grpc.latency.create.avg_ms) / comparison.rest.latency.create.avg_ms * 100).toFixed(2)
      : 0,
    latency_update_avg_improvement_percent: comparison.rest.latency.update.avg_ms > 0
      ? ((comparison.rest.latency.update.avg_ms - comparison.grpc.latency.update.avg_ms) / comparison.rest.latency.update.avg_ms * 100).toFixed(2)
      : 0,
    latency_delete_avg_improvement_percent: comparison.rest.latency.delete.avg_ms > 0
      ? ((comparison.rest.latency.delete.avg_ms - comparison.grpc.latency.delete.avg_ms) / comparison.rest.latency.delete.avg_ms * 100).toFixed(2)
      : 0,
    throughput_improvement_percent: comparison.rest.throughput.requests_per_second > 0
      ? ((comparison.grpc.throughput.requests_per_second - comparison.rest.throughput.requests_per_second) / comparison.rest.throughput.requests_per_second * 100).toFixed(2)
      : 0
  };
  
  // Generate text summary
  const textReport = `
================================================================================
  REST vs gRPC Performance Comparison - CRUD Operations
  Test Duration: ${testDuration.toFixed(2)}s
  Timestamp: ${comparison.test_info.timestamp}
================================================================================

LATENCY COMPARISON (GET Operation)
----------------------------------
                    REST          gRPC          Delta
Average:            ${comparison.rest.latency.get.avg_ms.toFixed(2)}ms        ${comparison.grpc.latency.get.avg_ms.toFixed(2)}ms        ${comparison.performance_delta.latency_get_avg_improvement_percent}%
Median:             ${comparison.rest.latency.get.median_ms.toFixed(2)}ms        ${comparison.grpc.latency.get.median_ms.toFixed(2)}ms
p(95):              ${comparison.rest.latency.get.p95_ms.toFixed(2)}ms        ${comparison.grpc.latency.get.p95_ms.toFixed(2)}ms

LATENCY COMPARISON (CREATE Operation)
--------------------------------------
                    REST          gRPC          Delta
Average:            ${comparison.rest.latency.create.avg_ms.toFixed(2)}ms        ${comparison.grpc.latency.create.avg_ms.toFixed(2)}ms        ${comparison.performance_delta.latency_create_avg_improvement_percent}%
Median:             ${comparison.rest.latency.create.median_ms.toFixed(2)}ms        ${comparison.grpc.latency.create.median_ms.toFixed(2)}ms
p(95):              ${comparison.rest.latency.create.p95_ms.toFixed(2)}ms        ${comparison.grpc.latency.create.p95_ms.toFixed(2)}ms

LATENCY COMPARISON (UPDATE Operation)
--------------------------------------
                    REST          gRPC          Delta
Average:            ${comparison.rest.latency.update.avg_ms.toFixed(2)}ms        ${comparison.grpc.latency.update.avg_ms.toFixed(2)}ms        ${comparison.performance_delta.latency_update_avg_improvement_percent}%
Median:             ${comparison.rest.latency.update.median_ms.toFixed(2)}ms        ${comparison.grpc.latency.update.median_ms.toFixed(2)}ms
p(95):              ${comparison.rest.latency.update.p95_ms.toFixed(2)}ms        ${comparison.grpc.latency.update.p95_ms.toFixed(2)}ms

LATENCY COMPARISON (DELETE Operation)
--------------------------------------
                    REST          gRPC          Delta
Average:            ${comparison.rest.latency.delete.avg_ms.toFixed(2)}ms        ${comparison.grpc.latency.delete.avg_ms.toFixed(2)}ms        ${comparison.performance_delta.latency_delete_avg_improvement_percent}%
Median:             ${comparison.rest.latency.delete.median_ms.toFixed(2)}ms        ${comparison.grpc.latency.delete.median_ms.toFixed(2)}ms
p(95):              ${comparison.rest.latency.delete.p95_ms.toFixed(2)}ms        ${comparison.grpc.latency.delete.p95_ms.toFixed(2)}ms

THROUGHPUT COMPARISON
---------------------
                          REST              gRPC              Delta
Total Requests:           ${comparison.rest.throughput.total_requests}             ${comparison.grpc.throughput.total_requests}
Requests/sec:             ${comparison.rest.throughput.requests_per_second.toFixed(2)}          ${comparison.grpc.throughput.requests_per_second.toFixed(2)}          ${comparison.performance_delta.throughput_improvement_percent}%
Data Sent:                ${comparison.rest.throughput.data_sent_mb.toFixed(4)} MB       ${comparison.grpc.throughput.data_sent_mb.toFixed(4)} MB
Data Received:            ${comparison.rest.throughput.data_received_mb.toFixed(4)} MB       ${comparison.grpc.throughput.data_received_mb.toFixed(4)} MB
Throughput (sent):        ${comparison.rest.throughput.throughput_sent_mbps.toFixed(4)} MB/s    ${comparison.grpc.throughput.throughput_sent_mbps.toFixed(4)} MB/s
Throughput (received):    ${comparison.rest.throughput.throughput_received_mbps.toFixed(4)} MB/s    ${comparison.grpc.throughput.throughput_received_mbps.toFixed(4)} MB/s

RELIABILITY
-----------
                    REST              gRPC
Success Rate:       ${comparison.rest.reliability.success_rate_percent.toFixed(2)}%           ${comparison.grpc.reliability.success_rate_percent.toFixed(2)}%
Total Errors:       ${comparison.rest.reliability.total_errors}                 ${comparison.grpc.reliability.total_errors}

================================================================================
`;

  // CSV Export für Excel/Grafiken vorbereiten
  const csvData = generateCSV(comparison, data);

  // Return multiple output formats
  return {
    'stdout': textSummary(data, { indent: '  ', enableColors: true }) + '\n' + textReport,
    '/results/summary.json': JSON.stringify(comparison, null, 2),
    '/results/full_metrics.json': JSON.stringify(data, null, 2),
    '/results/performance_data.csv': csvData
  };
}

// CSV Generator für Excel-Export mit Chart-Metadaten
function generateCSV(comparison, rawData) {
  const lines = [];
  
  // === CHART CONFIGURATION SECTION ===
  lines.push('=== EXCEL CHART CONFIGURATION ===');
  lines.push('Chart 1: Latency Comparison (Average) - Clustered Column Chart');
  lines.push('  X-Axis: Operations (GET, CREATE, UPDATE, DELETE)');
  lines.push('  Y-Axis: Latency (ms)');
  lines.push('  Series: REST (blue), gRPC (green)');
  lines.push('  Data Range: See LATENCY AVERAGE section below');
  lines.push('');
  lines.push('Chart 2: Latency Distribution (p50, p95, p99) - Line Chart with Markers');
  lines.push('  X-Axis: Percentiles (p50, p90, p95, p99)');
  lines.push('  Y-Axis: Latency (ms)');
  lines.push('  Series: REST GET, REST CREATE, gRPC GET, gRPC CREATE, etc.');
  lines.push('  Data Range: See LATENCY PERCENTILES section below');
  lines.push('');
  lines.push('Chart 3: Throughput Comparison - Clustered Bar Chart');
  lines.push('  Categories: Requests/sec, Data Sent, Data Received');
  lines.push('  Series: REST, gRPC');
  lines.push('  Data Range: See THROUGHPUT section below');
  lines.push('');
  lines.push('Chart 4: Performance Delta - Horizontal Bar Chart');
  lines.push('  Categories: GET, CREATE, UPDATE, DELETE');
  lines.push('  Series: Performance Improvement %');
  lines.push('  Data Range: See PERFORMANCE DELTA section below');
  lines.push('');
  lines.push('========================================');
  lines.push('');
  
  // === LATENCY AVERAGE - Optimiert für Chart 1 ===
  lines.push('=== LATENCY AVERAGE (Chart 1 Data) ===');
  lines.push('Operation,REST (ms),gRPC (ms),Improvement (%)');
  const operations = ['get', 'create', 'update', 'delete'];
  operations.forEach(op => {
    const restAvg = comparison.rest.latency[op].avg_ms;
    const grpcAvg = comparison.grpc.latency[op].avg_ms;
    const delta = restAvg > 0 ? (((restAvg - grpcAvg) / restAvg) * 100).toFixed(2) : 0;
    lines.push(`${op.toUpperCase()},${restAvg.toFixed(2)},${grpcAvg.toFixed(2)},${delta}`);
  });
  
  // === LATENCY PERCENTILES - Optimiert für Chart 2 ===
  lines.push('');
  lines.push('=== LATENCY PERCENTILES (Chart 2 Data) ===');
  lines.push('Operation,API,p50 (ms),p90 (ms),p95 (ms),p99 (ms)');
  operations.forEach(op => {
    const restData = comparison.rest.latency[op];
    const grpcData = comparison.grpc.latency[op];
    lines.push(`${op.toUpperCase()},REST,${restData.median_ms.toFixed(2)},${restData.p90_ms.toFixed(2)},${restData.p95_ms.toFixed(2)},${restData.p99_ms.toFixed(2)}`);
    lines.push(`${op.toUpperCase()},gRPC,${grpcData.median_ms.toFixed(2)},${grpcData.p90_ms.toFixed(2)},${grpcData.p95_ms.toFixed(2)},${grpcData.p99_ms.toFixed(2)}`);
  });
  
  // === PERFORMANCE DELTA - Optimiert für Chart 4 ===
  lines.push('');
  lines.push('=== PERFORMANCE DELTA (Chart 4 Data) ===');
  lines.push('Operation,gRPC Improvement (%)');
  operations.forEach(op => {
    const restAvg = comparison.rest.latency[op].avg_ms;
    const grpcAvg = comparison.grpc.latency[op].avg_ms;
    const delta = restAvg > 0 ? (((restAvg - grpcAvg) / restAvg) * 100).toFixed(2) : 0;
    lines.push(`${op.toUpperCase()},${delta}`);
  });
  
  // === DETAILED LATENCY METRICS ===
  lines.push('');
  lines.push('=== DETAILED LATENCY METRICS (All Operations) ===');
  lines.push('Operation,Metric,REST (ms),gRPC (ms),Delta (%),Improvement');
  
  const metrics = ['min_ms', 'avg_ms', 'median_ms', 'max_ms', 'p90_ms', 'p95_ms', 'p99_ms'];
  
  operations.forEach(op => {
    metrics.forEach(metric => {
      const restVal = comparison.rest.latency[op][metric];
      const grpcVal = comparison.grpc.latency[op][metric];
      const delta = restVal > 0 ? (((restVal - grpcVal) / restVal) * 100).toFixed(2) : 0;
      const improvement = restVal > grpcVal ? 'gRPC faster' : 'REST faster';
      
      lines.push(`${op.toUpperCase()},${metric},${restVal.toFixed(2)},${grpcVal.toFixed(2)},${delta},${improvement}`);
    });
  });
  
  // Throughput Vergleich - Optimiert für Chart 3
  lines.push('');
  lines.push('=== THROUGHPUT COMPARISON (Chart 3 Data) ===');
  lines.push('Metric,REST,gRPC,Unit');
  lines.push(`Requests/sec,${comparison.rest.throughput.requests_per_second.toFixed(2)},${comparison.grpc.throughput.requests_per_second.toFixed(2)},req/s`);
  lines.push(`Data Sent,${comparison.rest.throughput.data_sent_mb.toFixed(4)},${comparison.grpc.throughput.data_sent_mb.toFixed(4)},MB`);
  lines.push(`Data Received,${comparison.rest.throughput.data_received_mb.toFixed(4)},${comparison.grpc.throughput.data_received_mb.toFixed(4)},MB`);
  lines.push(`Throughput Sent,${comparison.rest.throughput.throughput_sent_mbps.toFixed(4)},${comparison.grpc.throughput.throughput_sent_mbps.toFixed(4)},MB/s`);
  lines.push(`Throughput Received,${comparison.rest.throughput.throughput_received_mbps.toFixed(4)},${comparison.grpc.throughput.throughput_received_mbps.toFixed(4)},MB/s`);
  
  // Detaillierter Throughput
  lines.push('');
  lines.push('=== DETAILED THROUGHPUT ===');
  lines.push('Metric,REST,gRPC,Delta (%)');
  lines.push(`Total Requests,${comparison.rest.throughput.total_requests},${comparison.grpc.throughput.total_requests},${comparison.performance_delta.throughput_improvement_percent}`);
  lines.push(`Requests/sec,${comparison.rest.throughput.requests_per_second.toFixed(2)},${comparison.grpc.throughput.requests_per_second.toFixed(2)},${comparison.performance_delta.throughput_improvement_percent}`);
  lines.push(`Data Sent (MB),${comparison.rest.throughput.data_sent_mb.toFixed(4)},${comparison.grpc.throughput.data_sent_mb.toFixed(4)},`);
  lines.push(`Data Received (MB),${comparison.rest.throughput.data_received_mb.toFixed(4)},${comparison.grpc.throughput.data_received_mb.toFixed(4)},`);
  lines.push(`Throughput Sent (MB/s),${comparison.rest.throughput.throughput_sent_mbps.toFixed(4)},${comparison.grpc.throughput.throughput_sent_mbps.toFixed(4)},`);
  lines.push(`Throughput Received (MB/s),${comparison.rest.throughput.throughput_received_mbps.toFixed(4)},${comparison.grpc.throughput.throughput_received_mbps.toFixed(4)},`);
  
  // Payload Size Vergleich
  lines.push('');
  lines.push('=== PAYLOAD SIZE COMPARISON ===');
  lines.push('Operation,REST (bytes),gRPC (bytes),Delta (%)');
  const payloadOps = ['get', 'create', 'update', 'delete'];
  payloadOps.forEach(op => {
    const restPayload = comparison.rest.payload[`${op}_avg_bytes`];
    const grpcPayload = comparison.grpc.payload[`${op}_avg_bytes`];
    const delta = restPayload > 0 ? (((restPayload - grpcPayload) / restPayload) * 100).toFixed(2) : 0;
    lines.push(`${op.toUpperCase()},${restPayload.toFixed(2)},${grpcPayload.toFixed(2)},${delta}`);
  });
  
  // Connection Metrics (REST only)
  lines.push('');
  lines.push('=== CONNECTION METRICS (REST) ===');
  lines.push('Metric,Value (ms)');
  lines.push(`Connect Time,${comparison.rest.connection.connect_time_avg_ms.toFixed(2)}`);
  lines.push(`TLS Handshake,${comparison.rest.connection.tls_handshake_avg_ms.toFixed(2)}`);
  lines.push(`Waiting Time,${comparison.rest.connection.waiting_time_avg_ms.toFixed(2)}`);
  lines.push(`Receiving Time,${comparison.rest.connection.receiving_time_avg_ms.toFixed(2)}`);
  
  // Reliability
  lines.push('');
  lines.push('=== RELIABILITY ===');
  lines.push('Metric,REST,gRPC');
  lines.push(`Success Rate (%),${comparison.rest.reliability.success_rate_percent.toFixed(2)},${comparison.grpc.reliability.success_rate_percent.toFixed(2)}`);
  lines.push(`Total Errors,${comparison.rest.reliability.total_errors},${comparison.grpc.reliability.total_errors}`);
  
  // Chart-Anleitung am Ende
  lines.push('');
  lines.push('=== CHART CREATION GUIDE ===');
  lines.push('1. Open this file in Excel');
  lines.push('2. For Chart 1 (Latency Average): Select data from "LATENCY AVERAGE" section → Insert → Clustered Column');
  lines.push('3. For Chart 2 (Percentiles): Select data from "LATENCY PERCENTILES" section → Insert → Line with Markers');
  lines.push('4. For Chart 3 (Throughput): Select data from "THROUGHPUT COMPARISON" section → Insert → Clustered Bar');
  lines.push('5. For Chart 4 (Performance Delta): Select data from "PERFORMANCE DELTA" section → Insert → Bar Chart');
  lines.push('');
  lines.push('Note: Full detailed data available in summary.json for custom analysis');
  
  return lines.join('\n');
}
