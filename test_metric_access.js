const fs = require('fs');

// Lade full_metrics.json
const data = JSON.parse(fs.readFileSync('results/full_metrics.json', 'utf8'));

console.log('=== TEST: Metrik-Zugriff ===\n');

// Test 1: Direkter Zugriff
const metricName1 = 'grpc_req_duration{api_type:grpc,operation:update}';
const metric1 = data.metrics[metricName1];
console.log(`1. Metrik "${metricName1}":`);
console.log(`   Gefunden: ${!!metric1}`);
if (metric1) {
  console.log(`   Avg: ${metric1.values.avg}`);
  console.log(`   Count: ${metric1.values.count}`);
}

console.log();

// Test 2: DELETE
const metricName2 = 'grpc_req_duration{api_type:grpc,operation:delete}';
const metric2 = data.metrics[metricName2];
console.log(`2. Metrik "${metricName2}":`);
console.log(`   Gefunden: ${!!metric2}`);
if (metric2) {
  console.log(`   Avg: ${metric2.values.avg}`);
  console.log(`   Count: ${metric2.values.count}`);
}

console.log();

// Test 3: Alle Keys ausgeben die "update" oder "delete" enthalten
console.log('3. Alle Metrik-Keys mit "update" oder "delete":');
Object.keys(data.metrics)
  .filter(k => k.includes('update') || k.includes('delete'))
  .forEach(k => console.log(`   "${k}"`));
